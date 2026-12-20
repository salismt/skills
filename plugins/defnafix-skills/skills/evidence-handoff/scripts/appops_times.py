"""Convert relative appops times ("+4h41m57s601ms ago") in an evidence file to absolute local time.

usage: python3 -I appops_times.py <evidence.txt> [utc_offset_hours, default 7 = WIB]
The evidence header must contain "collected YYYY-MM-DDTHH:MM:SSZ" (collect_evidence.sh writes it).
"""
import datetime as dt
import re
import sys

text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
offset = float(sys.argv[2]) if len(sys.argv) > 2 else 7.0
m = re.search(r"collected (\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})Z", text)
if not m:
    raise SystemExit("no 'collected <UTC>Z' header found")
collected = dt.datetime.fromisoformat(m.group(1)).replace(tzinfo=dt.timezone.utc)
tz = dt.timezone(dt.timedelta(hours=offset))
print(f"collected {collected.isoformat()}  -> local UTC{offset:+g}: {collected.astimezone(tz):%Y-%m-%d %H:%M:%S}\n")

dur = re.compile(r"\+((?:\d+d)?(?:\d+h)?(?:\d+m(?!s))?(?:\d+s)?(?:\d+ms)?) ago")


def parse(s):
    parts = {unit: num for num, unit in re.findall(r"(\d+)(ms|d|h|m|s)", s)}
    return dt.timedelta(days=int(parts.get("d", 0)), hours=int(parts.get("h", 0)), minutes=int(parts.get("m", 0)),
                        seconds=int(parts.get("s", 0)), milliseconds=int(parts.get("ms", 0)))


for line in text.splitlines():
    if " ago" not in line or ":" not in line:
        continue
    op = line.strip().split(":")[0]
    out = []
    for kind in ("time", "rejectTime"):
        mm = re.search(kind + r"=" + dur.pattern, line)
        if mm:
            when = (collected - parse(mm.group(1))).astimezone(tz)
            out.append(f"{kind}={when:%H:%M:%S}")
    if out:
        print(f"{op:35} {'  '.join(out)}")
