#!/bin/sh
# Validate this repository: the same checks the required PR check
# "Pipelines as Code CI / cluster-validate" runs (.tekton/pull-request.yaml).
#
#   scripts/validate.sh            all stages (needs kustomize, kubeconform, gitleaks)
#   scripts/validate.sh render     kustomize build every directory, check layer wiring
#   scripts/validate.sh schemas    kubeconform the rendered output (run render first)
#   scripts/validate.sh secrets    no plaintext Secret, every *.sops.yaml encrypted, gitleaks
#
# Rendered output goes to $OUT (default: .out/, ignored by git).
set -eu
cd "$(dirname "$0")/.."
OUT=${OUT:-.out}
stage=${1:-all}
fail=0
err() { echo "FAIL: $*" >&2; fail=1; }

layers() {
  find clusters infrastructure apps personal -name kustomization.yaml -exec dirname {} \; | sort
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
    grep -q 'components/adopt-safe' "$d/kustomization.yaml" ||
      err "$d/kustomization.yaml does not include components/adopt-safe"
  done
  # Every Flux Kustomization's path must exist and use SOPS decryption.
  for f in clusters/home/*.yaml; do
    [ "$(basename "$f")" = kustomization.yaml ] && continue
    for p in $(awk '/^  path: /{print $2}' "$f"); do
      [ -f "$p/kustomization.yaml" ] || err "$f: path $p has no kustomization.yaml"
    done
    n=$(grep -c '^kind: Kustomization' "$f" || true)
    s=$(grep -c '^      name: sops-age' "$f" || true)
    [ "$n" = "$s" ] || err "$f: every Kustomization needs decryption with secretRef sops-age"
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

case $stage in
  render) render ;;
  schemas) schemas ;;
  secrets) secrets ;;
  all) render; schemas; secrets ;;
  *) echo "usage: $0 [render|schemas|secrets|all]" >&2; exit 2 ;;
esac
[ "$fail" = 0 ] && echo "validate $stage: ok"
exit "$fail"
