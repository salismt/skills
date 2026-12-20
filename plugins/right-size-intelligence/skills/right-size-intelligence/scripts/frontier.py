#!/usr/bin/env python3
"""Cost per good result for each configuration you tested.

Input: a CSV with one row per run of one test case on one configuration.

    config,case_id,run,passed,cost_usd,review_min
    top-high,inv-001,1,1,0.231,0
    small+checks,inv-001,1,1,0.019,0

Required columns: config, case_id, passed (1/0, true/false, yes/no), cost_usd.
Optional columns: run (default 1), review_min (human minutes spent on that run).

Output: a Markdown table, cheapest cost per good result first.

Cost per good result = (model spend + review time + cost of failures) / runs that passed.
A configuration that is cheap per call but fails often is expensive per good result,
which is the point of measuring it this way.

Standard library only. Python 3.9+.
"""
import argparse
import csv
import math
import sys
from collections import defaultdict

TRUE = {"1", "true", "yes", "y", "pass", "passed"}
FALSE = {"0", "false", "no", "n", "fail", "failed", ""}


def wilson_half_width(p, n, z=1.96):
    """Half-width of the 95% Wilson interval: how far the true pass rate may sit from the measured one.

    n is the number of distinct cases, not runs. Repeat runs of one case are not independent
    evidence about new cases, so counting them would make the result look more certain than it is.
    """
    if n == 0:
        return 0.0
    return (z / (1 + z * z / n)) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))


def load(path):
    rows = defaultdict(list)
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        missing = {"config", "case_id", "passed", "cost_usd"} - set(reader.fieldnames or [])
        if missing:
            sys.exit(f"{path}: missing column(s): {', '.join(sorted(missing))}")
        for line, row in enumerate(reader, start=2):
            flag = row["passed"].strip().lower()
            if flag not in TRUE | FALSE:
                sys.exit(f"{path}:{line}: passed must be 1/0, true/false or yes/no, got {row['passed']!r}")
            try:
                cost = float(row["cost_usd"])
                review = float(row.get("review_min") or 0)
            except ValueError:
                sys.exit(f"{path}:{line}: cost_usd and review_min must be numbers")
            rows[row["config"].strip()].append((row["case_id"].strip(), flag in TRUE, cost, review))
    if not rows:
        sys.exit(f"{path}: no rows")
    return rows


def summarise(rows, error_cost, review_rate):
    out = {}
    for config, runs in rows.items():
        by_case = defaultdict(list)
        for case_id, passed, _, _ in runs:
            by_case[case_id].append(passed)
        n = len(runs)
        passes = sum(1 for _, passed, _, _ in runs if passed)
        spend = sum(cost for _, _, cost, _ in runs)
        review = sum(minutes for _, _, _, minutes in runs) / 60 * review_rate
        total = spend + review + error_cost * (n - passes)
        out[config] = {
            "cases": len(by_case),
            "runs": n,
            "min_repeats": min(len(v) for v in by_case.values()),
            "pass_rate": passes / n,
            "half_width": wilson_half_width(passes / n, len(by_case)),
            "every_run": sum(1 for v in by_case.values() if all(v)) / len(by_case),
            "per_attempt": spend / n,
            "per_good": total / passes if passes else math.inf,
        }
    return out


def on_frontier(name, stats):
    """True when no other configuration is at least as good on both pass rate and cost per good result."""
    me = stats[name]
    for other_name, other in stats.items():
        if other_name == name:
            continue
        no_worse = other["pass_rate"] >= me["pass_rate"] and other["per_good"] <= me["per_good"]
        better = other["pass_rate"] > me["pass_rate"] or other["per_good"] < me["per_good"]
        if no_worse and better:
            return False
    return True


def money(x):
    if math.isinf(x):
        return "no passes"
    return f"${x:,.4f}" if x < 1 else f"${x:,.2f}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv_path", help="results CSV, one row per run")
    ap.add_argument("--error-cost", type=float, default=0.0,
                    help="USD one failed outcome costs you on average (rework, refund, a wrong payment). Default 0.")
    ap.add_argument("--review-rate", type=float, default=0.0,
                    help="USD per hour of human review time, applied to review_min. Default 0.")
    ap.add_argument("--baseline", help="configuration you run today; adds change and payback columns")
    ap.add_argument("--monthly-volume", type=float, help="outcomes needed per month, to project monthly cost")
    ap.add_argument("--build-cost", action="append", default=[], metavar="CONFIG=USD",
                    help="one-off cost of moving to a configuration (engineering time, labelling). Repeatable.")
    args = ap.parse_args()

    build = {}
    for item in args.build_cost:
        name, sep, value = item.rpartition("=")
        if not sep:
            sys.exit(f"--build-cost wants CONFIG=USD, got {item!r}")
        build[name] = float(value)

    stats = summarise(load(args.csv_path), args.error_cost, args.review_rate)
    if args.baseline and args.baseline not in stats:
        sys.exit(f"--baseline {args.baseline!r} is not in the CSV (found: {', '.join(stats)})")
    for name in build:
        if name not in stats:
            sys.exit(f"--build-cost names {name!r}, which is not in the CSV (found: {', '.join(stats)})")

    head = ["Configuration", "Cases", "Runs", "Pass rate", "Passes every run", "Cost per attempt",
            "Cost per good result", "Best trade-off"]
    if args.baseline:
        head.append("Against today")
    if args.monthly_volume:
        head.append("Cost per month")
    if args.baseline and args.monthly_volume and build:
        head.append("Months to pay back")

    base = stats.get(args.baseline) if args.baseline else None
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for name in sorted(stats, key=lambda k: stats[k]["per_good"]):
        s = stats[name]
        row = [name, str(s["cases"]), str(s["runs"]),
               f"{s['pass_rate']:.0%} (±{s['half_width']:.0%})",
               f"{s['every_run']:.0%}" if s["min_repeats"] > 1 else "needs repeats",
               money(s["per_attempt"]), money(s["per_good"]),
               "yes" if on_frontier(name, stats) else "no"]
        if base:
            if name == args.baseline:
                row.append("today")
            elif math.isinf(base["per_good"]) or math.isinf(s["per_good"]):
                row.append("n/a")
            else:
                row.append(f"{(s['per_good'] - base['per_good']) / base['per_good']:+.0%}")
        monthly = s["per_good"] * args.monthly_volume if args.monthly_volume else None
        if monthly is not None:
            row.append(money(monthly))
        if base and monthly is not None and build:
            saving = base["per_good"] * args.monthly_volume - monthly
            if name not in build:
                row.append("")
            elif math.isinf(saving) or math.isnan(saving):
                row.append("n/a")
            elif saving <= 0:
                row.append("never")
            else:
                row.append(f"{build[name] / saving:.1f}")
        lines.append("| " + " | ".join(row) + " |")
    print("\n".join(lines))

    notes = []
    widest = max(s["half_width"] for s in stats.values())
    notes.append(f"Pass rates carry up to ±{widest:.0%} of sampling noise at this number of cases; "
                 "a gap smaller than that is not a real difference yet. More cases narrow it, more repeats do not.")
    if any(s["min_repeats"] < 2 for s in stats.values()):
        notes.append("Some cases ran once. Run each case at least 3 times to see whether a pass is repeatable.")
    if args.error_cost == 0:
        notes.append("--error-cost is 0, so failures look free. Set it to what a wrong outcome costs you.")
    notes.append("'Best trade-off: yes' means no other configuration is both more accurate and cheaper per good result.")
    print("\n" + "\n".join(f"- {n}" for n in notes))


if __name__ == "__main__":
    main()
