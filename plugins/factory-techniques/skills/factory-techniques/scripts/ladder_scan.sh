#!/usr/bin/env bash
# First-pass scan: which verification layers a repo has markers for.
# Leads, not verdicts: a config file can exist with every rule off.
# Usage: ladder_scan.sh <repo-path>
set -u
repo="${1:-.}"
cd "$repo" || { echo "no such dir: $repo" >&2; exit 2; }

# ponytail: filename/grep heuristics only; add per-tool config parsing when a false lead costs real time.
prune=( -path ./node_modules -o -path ./vendor -o -path ./.git -o -path ./dist -o -path ./build -o -path ./target -o -path ./.venv )
files() { find . \( "${prune[@]}" \) -prune -o -type f \( "$@" \) -print 2>/dev/null | head -5; }
# Docs mention tools without using them, so content matches skip prose files and this script.
grepf() { grep -rlIE --exclude-dir={node_modules,vendor,.git,dist,build,target,.venv} \
  --exclude={'*.md','*.mdx','*.rst','*.txt','*.adoc','*.html','ladder_scan.sh'} "$1" . 2>/dev/null | head -5; }

found=0
hit() { # layer, label, evidence...
  local layer="$1" label="$2"; shift 2
  [ $# -gt 0 ] && [ -n "$1" ] || return 0
  found=1
  printf '%s\t%s\t%s\n' "$layer" "$label" "$(echo "$@" | tr '\n' ' ')"
}

echo -e "layer\tmarker\tevidence"

# Stack
hit 0-stack go          $(files -name go.mod)
hit 0-stack typescript  $(files -name tsconfig.json)
hit 0-stack python      $(files -name pyproject.toml -o -name setup.py -o -name requirements.txt)
hit 0-stack ruby        $(files -name Gemfile)
hit 0-stack jvm         $(files -name build.gradle -o -name build.gradle.kts -o -name pom.xml)
hit 0-stack rust        $(files -name Cargo.toml)

# 1 Codebase shape
hit 1-shape ts-strict           $(grepf '"strict"[[:space:]]*:[[:space:]]*true')
hit 1-shape sorbet-strict       $(grepf '# typed: (strict|strong)')
hit 1-shape go-internal-pkgs    $(find . -type d -name internal -not -path '*/vendor/*' -not -path '*/node_modules/*' 2>/dev/null | head -5)
hit 1-shape codemod-tooling     $(files -name 'sgconfig.yml' -o -name '*.comby' -o -name 'rewrite.yml' -o -path '*codemods/*')

# 2 Static analysis
hit 2-static golangci            $(files -name '.golangci.yml' -o -name '.golangci.yaml' -o -name '.golangci.toml')
hit 2-static eslint              $(files -name 'eslint.config.*' -o -name '.eslintrc*')
hit 2-static ruff-or-flake8      $(grepf '^\[tool\.ruff|^\[flake8\]')
hit 2-static mypy-or-pyright     $(files -name 'mypy.ini' -o -name 'pyrightconfig.json'; grepf '^\[tool\.(mypy|pyright)\]')
hit 2-static rubocop             $(files -name '.rubocop.yml')
hit 2-static detekt-errorprone   $(grepf 'detekt|errorprone|error_prone')
hit 2-static semgrep-astgrep     $(files -name '.semgrep.yml' -o -path '*.semgrep/*' -o -name 'sgconfig.yml')
hit 2-static custom-lint-rules   $(find . \( "${prune[@]}" \) -prune -o -type d \( -name 'eslint-rules' -o -name 'cops' -o -name 'ruleguard' -o -name 'analyzers' \) -print 2>/dev/null | head -5)
hit 2-static import-boundaries   $(files -name '.dependency-cruiser*' -o -name '.importlinter' -o -name 'package.yml' -o -name '.go-arch-lint.yml'; grepf 'depguard|ArchUnit|import-linter|eslint-plugin-boundaries|konsist')
hit 2-static dead-code           $(files -name 'knip.json' -o -name '.knip.json' -o -name 'knip.config.*'; grepf 'vulture|deadcode|debride|cargo-udeps')
hit 2-static formatter           $(files -name '.prettierrc*' -o -name 'rustfmt.toml' -o -name '.editorconfig'; grepf 'gofumpt|gofmt|ruff format|black')

# 3 Tests
hit 3-tests integration-e2e      $(grepf 'testcontainers|playwright|cypress' )
hit 3-tests golden-snapshot      $(find . \( "${prune[@]}" \) -prune -o -type f \( -name '*.golden' -o -name '*.snap' -o -path '*__snapshots__*' \) -print 2>/dev/null | head -5)
hit 3-tests property-based       $(grepf 'pgregory.net/rapid|fast-check|from hypothesis|hypothesis import|jqwik|proptest|prop_check|rantly')
hit 3-tests fuzzing              $(grepf 'func Fuzz[A-Z]|cargo-fuzz|atheris|jazzer|LLVMFuzzerTestOneInput')
hit 3-tests contract             $(grepf 'pact-foundation|pact_broker|schemathesis|buf breaking')
hit 3-tests mutation             $(grepf 'gremlins|go-mutesting|stryker|mutmut|cosmic-ray|mutant|pitest|cargo-mutants')

# 4 Formal methods
hit 4-formal tla-alloy-quint     $(files -name '*.tla' -o -name '*.als' -o -name '*.qnt')
hit 4-formal proofs              $(files -name '*.lean' -o -name '*.v' -o -name '*.dfy')
hit 4-formal smt-contracts       $(grepf 'z3-solver|import z3|crosshair|icontract|kani::')

# 5 Runtime
hit 5-runtime opentelemetry      $(grepf 'opentelemetry|otel')
hit 5-runtime feature-flags      $(grepf 'openfeature|launchdarkly|unleash|flagsmith|growthbook')
hit 5-runtime canary-rollouts    $(grepf 'argoproj.io/v1alpha1|kind: Rollout|flagger')
hit 5-runtime simulation-replay  $(grepf 'madsim|turmoil|antithesis|WorkflowReplayer|replayer')

# 6 Feedback loop
hit 6-loop ci-config             $(files -name '.gitlab-ci.yml' -o -path './.github/workflows/*' -o -name 'Jenkinsfile' -o -path './.circleci/*' -o -path './.buildkite/*')
hit 6-loop ci-allow-failure      $(grepf 'allow_failure:[[:space:]]*true|continue-on-error:[[:space:]]*true')
hit 6-loop hermetic-build        $(files -name 'WORKSPACE' -o -name 'MODULE.bazel' -o -name 'flake.nix' -o -name 'pants.toml' -o -name '.tool-versions' -o -name 'mise.toml')
hit 6-loop sandbox-devcontainer  $(files -path '*.devcontainer*' -o -name 'docker-compose*.yml' -o -name 'compose.yaml')
hit 6-loop local-check-command   $(files -name Makefile -o -name Justfile -o -name Taskfile.yml -o -name '.pre-commit-config.yaml' -o -name lefthook.yml)
hit 6-loop agent-hooks           $(files -path '*.claude/settings*.json'; grepf '"PreToolUse"|"PostToolUse"')

# 7 Agent judgment (each prose rule is an Encode candidate)
hit 7-judgment agent-instructions $(files -name 'CLAUDE.md' -o -name 'AGENTS.md' -o -path '*.cursor/rules/*' -o -name '.cursorrules' -o -name 'copilot-instructions.md')
hit 7-judgment skills            $(files -name 'SKILL.md')
hit 7-judgment evals             $(find . \( "${prune[@]}" \) -prune -o -type d -name evals -print 2>/dev/null | head -5)

[ "$found" = 1 ] || echo "no markers found" >&2
