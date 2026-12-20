# Techniques reference

One section per technique: what it decides, when it pays off, tools per
ecosystem. Tool names were current as of late 2026; confirm with a quick
search before recommending a tool you have not seen in the user's repo.

## Contents
1. Codebase shape: types, illegal states, refinement types, deep modules, codemods, deletion
2. Static analysis: type checking, custom lint, formatters, architecture checks, dead code
3. Tests: integration/E2E, golden/snapshot, property-based, fuzzing, model-based, differential, contract, mutation
4. Formal methods: TLA+, proof assistants, SMT, design by contract
5. Runtime: assertions/invariants, deterministic simulation, record-replay, observability, flags, canaries
6. Feedback loop: CI gates, hermetic builds, sandboxes, fast loops, evals
7. Agent judgment: rules, skills, prompts, review

---

## 1. Codebase shape

### Make illegal states unrepresentable
**Decides:** a value or state that should never exist cannot be constructed.
**Pays off:** domain types with rules (money, IDs, status machines, validated
input). Every caller gets the guarantee for free.
**Patterns:** newtype/branded types (`MerchantID` not `string`); sum types /
sealed classes / discriminated unions for states; parse-don't-validate
(constructor returns the typed value or an error, never a half-valid one);
money as integer minor units or a decimal type, never float; state machine
where only legal transitions are methods.

| Ecosystem | How |
|---|---|
| Go | named types (`type MerchantID string`), unexported fields + constructor, interface-sealed state types |
| TypeScript | branded types, discriminated unions, `never` exhaustiveness checks, `strict: true` |
| Python | `NewType`, `@dataclass(frozen=True)`, `Literal`/`Enum`, pydantic models at boundaries |
| Ruby | Sorbet `T::Struct`/`T::Enum`, value objects, dry-types |
| Java/Kotlin | records, sealed interfaces, Kotlin value classes |
| Rust | newtypes, enums, typestate pattern |

### Refinement types
**Decides:** values satisfy a predicate (`amount > 0`, `len <= 64`) at the type level.
**Tools:** Liquid Haskell, F*, Dafny subset types; lighter: TypeScript branded
types + smart constructors, Rust `nutype`, Scala `iron`/`refined`. Most teams
get 90% via smart constructors.

### Deep modules and clear boundaries
**Decides:** callers can only use the intended entry point; internals cannot be reached.
**Pays off:** agents copy what they see. A small public surface means fewer
wrong patterns to copy. Pair with an import-boundary check (section 2) so the
boundary is enforced, not just intended.
Go `internal/` packages; Java modules / package-private; TS `exports` map in
`package.json`; Ruby packwerk packages; Python `_private` + import-linter.

### Codemods (syntax-tree edits)
**Decides:** a repo-wide change is applied everywhere, the same way, with no misses.
**Pays off:** API migrations, renames, deprecations. Far more reliable and
cheaper than an agent editing 300 files by hand.

| Ecosystem | Tool |
|---|---|
| Any language | ast-grep (`sg`), Comby, Semgrep `--autofix` |
| Go | `gopls rename`, `gofmt -r`, `eg`, go/analysis with SuggestedFixes |
| TypeScript/JS | jscodeshift, ts-morph |
| Python | LibCST codemods |
| Ruby | RuboCop autocorrect cops, Synvert |
| Java/Kotlin | OpenRewrite recipes |
| Rust | `cargo fix`, clippy `--fix` |

### Delete dead code and legacy APIs
**Decides:** there is no wrong example left to copy.
**Pays off:** always, after a migration. Follow with a lint rule that bans
the old API so it does not return.

---

## 2. Static analysis

### Type checking at full strictness
**Decides:** type errors, null misuse, missing cases.
Go: compiler + `go vet`. TS: `tsc --noEmit` with `strict`, `noUncheckedIndexedAccess`.
Python: pyright or mypy `--strict`. Ruby: Sorbet `typed: strict` or RBS + Steep.
Kotlin/Java: compiler + NullAway/Error Prone.

### Custom lint rules
**Decides:** a forbidden call or pattern does not appear. The message tells
the author what to do instead, at the line, only when it applies. This is
the main replacement for prose rules.

| Ecosystem | Tool for custom rules |
|---|---|
| Any | Semgrep rules (YAML), ast-grep rules |
| Go | golangci-lint + ruleguard, or a go/analysis analyzer |
| TypeScript | ESLint custom rule or `no-restricted-syntax` / `no-restricted-imports` |
| Python | Ruff (built-in rules + `banned-api`), flake8 plugin, Semgrep |
| Ruby | RuboCop custom cop |
| Java/Kotlin | Error Prone plugin, detekt rule, ArchUnit for structural rules |
| Rust | clippy config, dylint |

### Formatters
**Decides:** style is not a review topic. gofmt/gofumpt, Prettier, Ruff format/Black, RuboCop layout, ktfmt, rustfmt.

### Architecture and import-boundary checks
**Decides:** layer A never imports layer B; no dependency cycles; domain does not depend on infra.

| Ecosystem | Tool |
|---|---|
| Go | depguard (golangci-lint), go-arch-lint |
| TypeScript | dependency-cruiser, eslint-plugin-boundaries, Nx module boundaries |
| Python | import-linter |
| Ruby | packwerk |
| Java/Kotlin | ArchUnit, Konsist (Kotlin), JPMS |
| Rust | crate boundaries, cargo-deny for dependency rules |

### Dead code and unused exports
**Decides:** nothing unused stays around to be copied.
Go: `deadcode` (golang.org/x/tools), staticcheck U1000. TS: knip. Python:
vulture. Ruby: debride, Coverband (runtime). Java: IntelliJ inspections,
Error Prone unused checks. Rust: compiler warnings + `cargo-udeps`.

---

## 3. Testing

### Integration and end-to-end tests (prefer over unit)
**Decides:** behavior through public boundaries with real dependencies.
**Why prefer:** they survive refactors and check what users see. Unit tests
on internals freeze the design.
Testcontainers (Go/Java/Python/Node/Ruby) for real DBs and brokers;
Playwright for web E2E; httptest/rack-test/supertest for HTTP.

### Golden / snapshot / expect tests
**Decides:** output did not change unexpectedly; diffs are reviewable.
**Pays off:** serializers, renderers, API responses, codegen, reports.
Go: `testdata/*.golden` + `-update` flag, goldie. TS: Vitest/Jest snapshots.
Python: syrupy, inline-snapshot. Ruby: rspec-snapshot. Rust: insta, expect-test.
Java: ApprovalTests.

### Property-based testing
**Decides:** a property holds over many generated inputs, with shrinking to
a minimal failing case.
**Good properties:** round-trip (`decode(encode(x)) == x`), idempotency
(`f(f(x)) == f(x)`), invariants (ledger debits == credits), oracle
(fast impl == slow obvious impl), commutativity of independent operations.

| Ecosystem | Tool |
|---|---|
| Go | rapid (pgregory.net/rapid), `testing/quick` |
| TypeScript | fast-check |
| Python | Hypothesis |
| Ruby | prop_check, rantly |
| Java/Kotlin | jqwik, Kotest property |
| Rust | proptest, quickcheck |
| Erlang/Elixir | PropEr, StreamData |

For depth, use the `property-based-testing` skill.

### Fuzzing
**Decides:** parsers and decoders do not crash or misbehave on hostile input.
Go native fuzzing (`go test -fuzz`); libFuzzer/AFL++; cargo-fuzz; Atheris
(Python); Jazzer (JVM, JS). For depth, use the `testing-handbook-skills:*` skills.

### Model-based / stateful testing
**Decides:** a system behaves like a simple model across random operation sequences.
**Pays off:** caches, queues, state machines, anything with an API of many operations.
Hypothesis `RuleBasedStateMachine`, fast-check `commands`, rapid state
machines, jqwik actions, proptest-state-machine.

### Differential testing
**Decides:** two implementations agree (old vs new, fast vs reference,
service vs shadow).
**Pays off:** rewrites and migrations. Run both on the same generated or
replayed inputs and diff the outputs. Shadow traffic is the production form.

### Contract tests
**Decides:** consumer and provider agree on an API without full E2E.
Pact; OpenAPI schema validation (Schemathesis generates tests from a spec);
Spring Cloud Contract; buf breaking-change checks for protobuf.

### Mutation testing
**Decides:** the tests would actually catch a bug. The tool injects small
bugs (flip `<` to `<=`, drop a call) and checks a test fails.
**Pays off:** on critical modules (money, auth, ledger). Slow on big suites:
run on changed files or one package, not the whole repo.

| Ecosystem | Tool |
|---|---|
| Go | gremlins, go-mutesting |
| TypeScript/JS | Stryker |
| Python | mutmut, cosmic-ray |
| Ruby | mutant |
| Java/Kotlin | PIT (pitest) |
| Rust | cargo-mutants |

---

## 4. Formal methods

### Model checking with TLA+
**Decides:** a design is correct over all interleavings and failures within
a bounded model (retries, timeouts, duplicate messages, crashes).
**Pays off:** distributed protocols, idempotency and retry schemes,
settlement/reconciliation flows, leader election, cache invalidation. Write
the spec before or beside the code; check with TLC or Apalache. Alternatives:
Alloy (structural models), P language, Quint (TLA+ semantics, friendlier syntax).
**Cost:** someone must own the spec and keep it in step with the code.

### Proof assistants
**Decides:** a property holds for all inputs, by machine-checked proof.
Lean 4, Rocq (Coq), Isabelle; Dafny and Verus (Rust) prove properties of real
code. Pays off for small critical kernels (crypto, parsers, core algorithms).
High cost; rarely the first pick.

### SMT solvers
**Decides:** constraints are satisfiable or always hold (config validity,
rule-set conflicts, access policies, scheduling).
Z3, cvc5. Practical entry points: CrossHair (Python, checks contracts via
SMT), Kani (Rust, bounded model checking), AWS Zelkova-style policy checks.

### Design by contract
**Decides:** pre/postconditions and invariants are stated and checked.
Python icontract/deal; Kotlin `require`/`check`; Java assertions or
Jakarta Bean Validation; Dafny/Eiffel natively. Contracts double as runtime
assertions (section 5) and as inputs to SMT tools.

---

## 5. Runtime

### Assertions and invariants
**Decides:** an impossible state is detected at the point it happens, not
downstream. Example: after posting a journal entry, assert debits == credits;
on state change, assert the transition is legal. Crash or alert, do not continue.

### Deterministic simulation testing (DST)
**Decides:** the real code survives faults (network partitions, disk errors,
clock skew, crashes) across millions of seeded, replayable runs.
**How:** all I/O, time, and randomness go through interfaces the simulator
controls; one seed reproduces one run exactly. FoundationDB pioneered it;
TigerBeetle (VOPR) uses it; Antithesis offers it as a platform. Libraries:
madsim and turmoil (Rust), Temporal's workflow replay (deterministic by design).
**Cost:** high retrofit cost; cheapest when designed in from the start.

### Record and replay
**Decides:** a production failure can be reproduced exactly.
rr (native debugging), Temporal workflow replay, traffic capture/replay
(GoReplay), event-sourced systems replaying the log.

### Observability and tracing
**Decides:** you can see what actually happened. OpenTelemetry traces,
metrics, structured logs with correlation IDs. Turn invariants into alerts.

### Feature flags and canary releases
**Decides:** a bad change reaches few users and rolls back fast.
OpenFeature-compatible flag SDKs; Argo Rollouts or Flagger for metric-gated
canaries.

---

## 6. Feedback loop

### CI gates
**Decides:** no merge without passing checks. Gate, do not advise:
`allow_failure` jobs teach everyone to ignore red.

### Hermetic and reproducible builds
**Decides:** same input, same output, on any machine, including the agent's sandbox.
Bazel, Nix, Pants; pinned toolchains (`go.mod` toolchain, `.tool-versions`,
lockfiles); containerized dev environments.

### Sandboxed environments
**Decides:** an agent can run the full loop (build, test, migrate, start
services) without touching shared systems. Devcontainers, ephemeral
preview environments, Testcontainers.

### Fast test loops
**Decides:** the agent actually runs the checks. Provide one fast command
(changed packages only, under ~30 s) and one full command. Put both in the
repo's agent instructions.

### Harness hooks
**Decides:** an agent action is blocked or checked before it happens
(pre-tool-use hook blocking a command, post-edit hook running the linter).
This is how agent-behavior rules become deterministic.

### Evals
**Decides:** a rule, skill, or prompt measurably improves outcomes.
3-5 realistic prompts, with and without the change, objective assertions,
compare pass rates. `skill-creator` skill, `claude plugin eval`, promptfoo.

---

## 7. Agent judgment

Rules, skills, prompts, and code review: only for what layers 1-6 cannot
decide. Examples that truly need judgment: naming quality, whether an
abstraction is warranted, whether a design fits the product direction,
tone of user-facing copy.

Each one needs:
- a written reason why no lower layer can decide it;
- an eval that shows it helps;
- a review date: tools improve, and a judgment rule today may be a lint
  rule next quarter.
