#!/bin/bash
# Runs the cache-pruner script from infrastructure/pac-tuna-os/cache-pruner.yaml
# on a temporary tree with a fake kubectl.
set -u
here=$(cd "$(dirname "$0")/.." && pwd)
yaml=$here/infrastructure/pac-tuna-os/cache-pruner.yaml
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }

# Extract the embedded script and point it at the temp tree.
awk '/^                  set -eu$/{on=1} /^          volumes:$/{on=0} on' "$yaml" |
  sed -e 's/^                  //' -e "s#/config#$T/config#g" -e "s#/caches#$T/caches#g" -e "s#/tmp/files#$T/files#g" > "$T/prune.sh"
[ -s "$T/prune.sh" ] || { echo "FAIL could not extract script"; exit 1; }

mkdir -p "$T/bin" "$T/config"
echo 7 > "$T/config/max-age-days"
echo "vol 1" > "$T/config/caps"
cat > "$T/bin/kubectl" <<'K'
#!/bin/sh
[ -n "${FAKE_FAIL:-}" ] && { echo "error: forbidden" >&2; exit 1; }
printf '%s' "${FAKE_PODS:-}"
K
chmod +x "$T/bin/kubectl"

setup() {
  rm -rf "$T/caches"; r=$T/caches/vol
  mkdir -p "$r/target/debug" "$r/mirror/x/target" "$r/.cargo/registry/target"
  for f in target/debug/old target/debug/Cargo.lock target/debug/new mirror/x/target/m .cargo/registry/target/r; do echo data > "$r/$f"; done
  touch -d '30 days ago' "$r/target/debug/old" "$r/target/debug/Cargo.lock" "$r/mirror/x/target/m" "$r/.cargo/registry/target/r"
}
run() { env PATH="$T/bin:$PATH" HOSTNAME=me "$@" sh "$T/prune.sh" >"$T/out" 2>&1; rc=$?; }
r=$T/caches/vol

setup; run FAKE_PODS=
check "old target file pruned" '[ ! -e $r/target/debug/old ]'
check "new file kept" '[ -e $r/target/debug/new ]'
check "lock file kept" '[ -e $r/target/debug/Cargo.lock ]'
check "mirror kept" '[ -e $r/mirror/x/target/m ]'
check "registry kept" '[ -e $r/.cargo/registry/target/r ]'

setup; run FAKE_PODS="Running p1 vol
"
check "busy pod: skipped" '[ -e $r/target/debug/old ] && grep -q "in use by p1" $T/out'

setup; run FAKE_PODS="Unknown p1 vol
"
check "Unknown pod counts as busy" '[ -e $r/target/debug/old ]'

setup; run FAKE_FAIL=1
check "kubectl failure: nothing deleted, job fails" '[ -e $r/target/debug/old ] && [ $rc -ne 0 ]'

setup; echo "vol 0" > "$T/config/caps"; run FAKE_PODS=
check "cap prune removes recent target files" '[ ! -e $r/target/debug/new ]'

exit $fail
