---
name: factory-techniques
description: |
  Push agent judgment down into deterministic checks the codebase owns: types, lint rules, import-boundary checks, codemods, tests (property, golden, mutation, contract), formal models (TLA+, Z3), runtime invariants, CI gates. Three modes. ENCODE: when someone wants an agent to "never do X again", proposes a new CLAUDE.md / AGENTS.md / cursor rule or skill, or sees the same mistake twice in review, pick the most deterministic mechanism that makes X fail the build, and keep prose rules as a last resort with an eval. AUDIT: inspect a repo and report which verification layers exist, which are missing, and a short ranked upgrade plan. TEACH: explain one technique (mutation testing, property-based testing, deterministic simulation testing, TLA+, refinement types, codemods, architecture checks...) with a runnable example in the user's own stack.
---

# Factory techniques

The goal: the codebase governs itself. Every property that a tool can decide
is decided by a tool, on every change, for free. Agent judgment (rules,
skills, prompts, review) covers only what no tool can decide.

Why this matters:
- A check runs the same way every time. A prose rule is followed most of the
  time, and costs tokens on every session whether or not it applies.
- A check fails loudly at the exact line. A rule fails silently.
- A check is plain code the team owns, diffs, and reviews. No vendor lock-in.

## The ladder

Ordered by how early and how cheaply each layer gives feedback. Lower number
= prefer it, when it can decide the property.

| # | Layer | Decides | Typical artifact |
|---|---|---|---|
| 1 | Codebase shape | Wrong code cannot be written, or there is no wrong example to copy | Type that makes the illegal state unrepresentable; deep module with one entry point; codemod; deleted legacy API |
| 2 | Static analysis | Wrong code is rejected before it runs | Custom lint rule, import-boundary rule, formatter, dead-code check |
| 3 | Tests | Behavior is right on examples or generated inputs | Integration/E2E, golden, property-based, fuzz, contract, differential, model-based; mutation testing to check the tests |
| 4 | Formal methods | Behavior is right on all inputs or all interleavings | TLA+ spec checked by TLC, Z3 query, Lean/Dafny proof, design-by-contract |
| 5 | Runtime | Production behaves as specified | Assertions/invariants, deterministic simulation, record-replay, tracing, feature flags, canaries |
| 6 | Feedback loop | Layers 1-5 run on every change, fast | CI gate, pre-commit or harness hook, hermetic build, sandbox, fast test target, eval suite |
| 7 | Agent judgment | Only what layers 1-6 cannot decide | Rule, skill, prompt, review checklist, each with an eval |

Layer 6 is not optional. A check that does not run on every change in the
agent's loop does not exist. When you add a layer 1-5 check, wire it into
layer 6 in the same change.

Agent-behavior rules (not code rules) follow the same ladder. "Never run
`git init` in the home folder" is a harness hook (layer 6), not a sentence in
CLAUDE.md. "Never install an unscanned skill" is a hook that blocks the
install command.

`references/techniques.md` has, per technique: what it decides, when it pays
off, and the tool per ecosystem (Go, Ruby, TypeScript, Python, Java/Kotlin,
Rust). Read the section you need; do not load it all.

## Pick the mode

- The user wants to stop a mistake, add a rule, or fix a repeated review
  comment → **Encode**.
- The user wants to know how well a repo governs itself, or where to invest →
  **Audit**.
- The user wants to understand or adopt one technique → **Teach**.

Mixed requests are fine. An audit often ends in one Encode; a Teach often
ends in "here is the first check for your repo".

## Encode

Input: a mistake, a rule, or a review comment. Output: a check that fails on
the mistake, wired into CI.

1. **State the property** in one testable sentence. "Handlers must not import
   the DB package directly." "Amounts are never floats." "A payout in state
   SETTLED never moves to PENDING." If you cannot state it testably, it may
   truly be judgment (go to step 6).
2. **Climb from layer 1.** For each layer, ask: can this layer decide the
   property? Stop at the first yes. Typical mappings:
   - Illegal value or state → layer 1 type (newtype, enum, sealed state
     machine, branded type, `Money` type with integer minor units).
   - Forbidden call, import, or pattern → layer 2 lint/arch rule (custom
     lint rule, Semgrep/ast-grep rule, import-linter, depguard, ArchUnit,
     dependency-cruiser, packwerk).
   - "Everyone keeps copying the old way" → layer 1 codemod plus deletion of
     the old API, then a layer 2 rule that bans it from coming back.
   - Behavior over many inputs (round-trip, idempotency, ledger balance) →
     layer 3 property test.
   - Concurrency, retry, or distributed protocol → layer 4 model (TLA+) for
     the design, layer 5 invariant or simulation for the code.
   - Can only be seen in production → layer 5 assertion, metric, or canary.
3. **Prove the check bites.** Write the bad example (or revert to it), run
   the check, show it fails with a clear message. Then show the good code
   passes. A check that has never failed is unverified. Keep the bad example
   as a test fixture where the tool supports it (most lint frameworks do).
4. **Wire it into layer 6.** Add it to the CI job and to the fast local
   command the agent already runs (`make check`, pre-commit, harness hook).
   Make the failure message say what to do instead: the message is the new
   "rule", delivered only when it applies.
5. **Replace the prose with a pointer.** If a CLAUDE.md/AGENTS.md line,
   review checklist item, or skill paragraph says the same thing, cut it down
   to one line that names the check ("Money is int64 minor units; enforced by
   `internal/lint/nofloat_test.go`"). Two full sources of truth drift. If the
   user asked for the prose line, add it in this pointer form: do what they
   asked, and explain why the check carries the weight.
6. **Only if no layer decides it**, write the rule or skill, and say why each
   lower layer cannot decide it. Then build an eval: 3-5 realistic prompts,
   run with and without the rule, grade on objective assertions (the
   `skill-creator` skill or `claude plugin eval` does this). Keep the rule
   only if it measurably helps. Recheck later: a new tool may make it
   decidable.

Report an Encode as:

```
Property: <one sentence>
Layer: <n - name>. Lower layers rejected: <one line each, why not>
Artifact: <file:line of the check>
Proof it bites: <command> -> <failure output, 1-3 lines>
Wired into: <CI job / hook / make target>
Prose removed: <file:line, or "none existed">
```

## Audit

Input: a repo path. Output: a layer-by-layer table and at most five ranked
upgrades. The value is the ranking, not the inventory.

1. Run `scripts/ladder_scan.sh <repo>` for a fast, deterministic first pass.
   It reports which config files and tool markers exist per layer. Treat it as
   leads, not verdicts: confirm each hit by reading the config (a linter with
   every rule disabled is not a linter).
2. Read the evidence the scan cannot see: CI config (what actually gates a
   merge vs. runs advisory), test layout (unit-heavy vs. integration), type
   strictness flags, and the agent instruction files (CLAUDE.md, AGENTS.md,
   `.cursor/rules`). Every prose rule there is a candidate for Encode.
3. Find the hotspots. Where do mistakes actually happen?
   `git log --grep='fix\|revert\|hotfix' --name-only` over the last few
   months, the most-churned files, and repeated review comments if available.
   Upgrades that hit hotspots outrank upgrades that hit quiet code.
4. Rank by leverage: (mistakes it prevents x how often) / effort. Prefer
   cheap high layers first (a lint rule beats a TLA+ spec for most teams),
   but name a formal or simulation upgrade when the repo has a real
   concurrency or money-movement protocol with past incidents.

Report an Audit as:

```
## Layer status: <repo>
| Layer | Status (present / partial / missing) | Evidence (file:line) | Gap |
...
## Prose rules that could be checks
- <file:line> "<rule>" -> <layer + tool>
## Top upgrades (max 5)
1. <upgrade> - layer <n> - prevents <what, with evidence> - effort <S/M/L> - first step: <one command or file>
## Not recommended now
- <technique>: <why not, e.g. no concurrency hotspot>
```

The "Not recommended now" list matters. The aim is not to use every
technique; it is to pick the few that pay off in this repo.

## Teach

Input: a technique name, or a problem ("how do I know my tests are any
good?"). Output: an explanation an engineer can act on today.

Structure:
1. **The question it answers**, in one sentence, and which layer it lives on.
2. **The smallest worked example** in the user's stack (detect from the repo
   or ask), runnable as given, ideally using a real file from their codebase.
   Show the output, including a failure, so the reader sees the payoff.
3. **When it pays off and when it does not.** Name the cost honestly
   (mutation testing is slow on big suites; TLA+ needs a person who owns the
   spec; property tests need a good property).
4. **Adoption path**: the first hour, the first week, how it joins CI.
5. **How it moves judgment out of the agent**: which prose rule or review
   habit it replaces.

For depth, hand off: `property-based-testing` for PBT, the
`testing-handbook-skills:*` family for fuzzing and sanitizers,
`semgrep-rule-creator` for custom Semgrep rules. Check tool names and status
with a quick web search when unsure: tools in this space change fast, and a
wrong tool name wastes the reader's first hour.

## Pitfalls

- **Rule in prose when a check exists.** The most common failure. Climb the
  ladder before writing a sentence.
- **Check that never ran red.** Unproven. Make it fail once on purpose.
- **Advisory checks.** A lint job with `allow_failure: true` teaches agents
  to ignore it. Gate the merge or delete the job.
- **Slow loops.** If the check takes minutes, the agent stops running it
  locally. Split a fast target (changed files, one package) from the full CI
  run.
- **Boiling the ocean.** One check that hits a hotspot beats ten new tools.
  Ship one, prove it bites, then the next.
- **Unit tests as the default.** Prefer integration and E2E tests that check
  behavior through public boundaries; unit tests on internals freeze the
  design and break on every refactor.
