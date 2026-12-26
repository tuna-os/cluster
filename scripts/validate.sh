#!/bin/sh
# Validate this repository: the same checks the required PR check
# "Pipelines as Code CI / cluster-validate" runs (.tekton/pull-request.yaml).
#
#   scripts/validate.sh            all stages (needs kustomize, kubeconform, gitleaks, python3;
#                                  lint is skipped when ruff is not installed)
#   scripts/validate.sh lint       ruff check the Python code (rules: ruff.toml)
#   scripts/validate.sh render     kustomize build every directory, check layer wiring
#   scripts/validate.sh schemas    kubeconform the rendered output (run render first)
#   scripts/validate.sh secrets    no plaintext Secret, every *.sops.yaml encrypted, gitleaks
#   scripts/validate.sh cache-pruner  tests/cache-pruner.sh (needs sh, awk, sed, find, stat, flock)
#   scripts/validate.sh tests      the Python unit tests (standard library only)
#
# SOURCE names the Flux GitRepository of this repository (default flux-system).
#
# Rendered output goes to $OUT (default: .out/, ignored by git).
set -eu
cd "$(dirname "$0")/.."
OUT=${OUT:-.out}
stage=${1:-all}
fail=0
err() { echo "FAIL: $*" >&2; fail=1; }

lint() {
  command -v ruff > /dev/null || { err "ruff is not installed"; return 0; }
  ruff check --no-cache infrastructure scripts || err "ruff check"
}

layers() {
  find . -name kustomization.yaml ! -path './.git/*' ! -path './components/*' ! -path "./$OUT/*" \
    -exec dirname {} \; | sed 's#^\./##' | sort
}

render() {
  rm -rf "$OUT" && mkdir -p "$OUT"
  for d in $(layers); do
    f="$OUT/$(echo "$d" | tr / _).yaml"
    if kustomize build "$d" > "$f" 2> "$f.err"; then
      echo "built $d"
    else
      cat "$f.err" >&2; err "kustomize build $d"
    fi
    rm -f "$f.err"
  done
  # Every layer (not Flux's own directory) must include the adopt-safe
  # component: without it Flux would take over kubectl's fields on first
  # apply and could roll workloads or prune state.
  for d in $(layers); do
    case $d in clusters/*) continue ;; esac
    # A directory holding only Flux objects (sources, HelmReleases) still
    # gets the component: it is harmless there and keeps the rule simple.
    grep -q 'components/adopt-safe' "$d/kustomization.yaml" ||
      err "$d/kustomization.yaml does not include components/adopt-safe"
  done
  # Every Flux Kustomization sourced from this repository ($SOURCE) must
  # point at a directory with a kustomization.yaml, and every Kustomization
  # must decrypt with sops-age.
  for f in clusters/home/*.yaml; do
    [ "$(basename "$f")" = kustomization.yaml ] && continue
    awk -v src="${SOURCE:-flux-system}" -v f="$f" '
      function check() {
        if (kind == "Kustomization") {
          if (srcname == src) print "PATH " path
          if (!sops) print "NOSOPS " f
        }
        kind=""; path=""; srcname=""; sops=0; insrc=0
      }
      /^---/ { check(); next }
      /^kind: / { kind=$2 }
      /^  path: / { path=$2 }
      /^  sourceRef:/ { insrc=1; next }
      insrc && /^    name: / { srcname=$2; insrc=0 }
      /^  [a-zA-Z]/ { insrc=0 }
      /^      name: sops-age/ { sops=1 }
      END { check() }
    ' "$f" > "$OUT/.wiring"
    while read -r what arg; do
      case $what in
        PATH) [ -f "$arg/kustomization.yaml" ] || err "$f: path $arg has no kustomization.yaml" ;;
        NOSOPS) err "$arg: every Kustomization needs decryption with secretRef sops-age" ;;
      esac
    done < "$OUT/.wiring"
    rm -f "$OUT/.wiring"
  done
}

schemas() {
  [ -d "$OUT" ] || err "run the render stage first"
  for f in "$OUT"/*.yaml; do
    "${KUBECONFORM:-kubeconform}" -strict -summary \
      -skip CustomResourceDefinition,Secret \
      -schema-location 'schemas/kubernetes/{{ .ResourceKind }}{{ .KindSuffix }}.json' \
      -schema-location 'schemas/crds/{{ .ResourceKind }}_{{ .ResourceAPIVersion }}.json' \
      "$f" || err "kubeconform $f"
  done
}

# Prints the documents of a multi-document YAML stream that are a Secret
# without a top-level sops: block.
plaintext_secrets() {
  awk -v file="$1" '
    function check() { if (secret && !sops) print file ": plaintext Secret " name; secret=0; sops=0; name="" }
    /^---/ { check(); next }
    /^kind: Secret[ \t]*$/ { secret=1 }
    /^sops:/ { sops=1 }
    /^  name: / && name == "" { name=$2 }
    END { check() }
  ' "$1"
}

secrets() {
  found=$(
    find . -path ./.git -prune -o -path ./schemas -prune -o -path "./$OUT" -prune -o \
      \( -name '*.yaml' -o -name '*.yml' \) -type f -print | sort |
      while read -r f; do plaintext_secrets "$f"; done
    if [ -d "$OUT" ]; then for f in "$OUT"/*.yaml; do plaintext_secrets "$f"; done; fi
  )
  [ -z "$found" ] || { echo "$found" >&2; err "plaintext Secret (encrypt it: sops --encrypt --in-place <file>.sops.yaml)"; }
  for f in $(find . -path ./.git -prune -o -name '*.sops.yaml' ! -name .sops.yaml -type f -print); do
    grep -q '^sops:' "$f" || err "$f is not SOPS-encrypted"
    grep -q 'ENC\[' "$f" || err "$f has no encrypted values"
  done
  gitleaks dir . --config .gitleaks.toml --redact --no-banner --exit-code 1 || err "gitleaks found a secret"
}

cache_pruner() {
  sh tests/cache-pruner.sh || err "tests/cache-pruner.sh"
}

tests() {
  for d in infrastructure/cluster-observer/src infrastructure/cluster-observer/host infrastructure/pac-tuna-os infrastructure/arc-runners scripts; do
    echo "unit tests in $d"
    python3 -B -m unittest discover -s "$d" -p 'test_*.py' || err "unit tests in $d"
  done
}

case $stage in
  lint) lint ;;
  render) render ;;
  schemas) schemas ;;
  secrets) secrets ;;
  cache-pruner) cache_pruner ;;
  tests) tests ;;
  all)
    if command -v ruff > /dev/null; then lint; else echo "SKIP: ruff not installed" >&2; fi
    render; schemas; secrets; tests; cache_pruner ;;
  *) echo "usage: $0 [lint|render|schemas|secrets|tests|cache-pruner|all]" >&2; exit 2 ;;
esac
[ "$fail" = 0 ] && echo "validate $stage: ok"
exit "$fail"
