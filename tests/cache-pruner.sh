#!/bin/sh
# Runs the cache-pruner script from infrastructure/pac-tuna-os/cache-pruner.yaml
# on a temporary tree with a fake kubectl. Needs sh, awk, sed, find, stat, flock.
set -u
here=$(cd "$(dirname "$0")/.." && pwd)
yaml=$here/infrastructure/pac-tuna-os/cache-pruner.yaml
T=$(mktemp -d); trap 'kill $(jobs -p) 2>/dev/null; rm -rf "$T"' EXIT
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }

# Extract the embedded script and point it at the temp tree.
awk '/^                  set -eu$/{on=1} /^          volumes:$/{on=0} on' "$yaml" |
  sed -e 's/^                  //' -e "s#/config#$T/config#g" -e "s#/caches#$T/caches#g" -e "s#/tmp/files#$T/files#g" -e "s#/tmp/slots#$T/slots#g" > "$T/prune.sh"
[ -s "$T/prune.sh" ] || { echo "FAIL could not extract script"; exit 1; }

mkdir -p "$T/bin" "$T/config"
echo 7 > "$T/config/max-age-days"
echo "vol 1" > "$T/config/caps"
cat > "$T/bin/kubectl" <<'K'
#!/bin/sh
[ -n "${FAKE_FAIL:-}" ] && { echo "error: forbidden" >&2; exit 1; }
n=$(cat "$FAKE_DIR/calls" 2>/dev/null || echo 0); n=$((n + 1)); echo "$n" > "$FAKE_DIR/calls"
if [ -n "${FAKE_BUSY_AFTER:-}" ] && [ "$n" -gt "$FAKE_BUSY_AFTER" ]; then printf 'Running late vol\n'; exit 0; fi
printf '%s' "${FAKE_PODS:-}"
K
chmod +x "$T/bin/kubectl"

old() { touch -t "$(date -u -d "@$(( $(date +%s) - 2592000 ))" +%Y%m%d%H%M.%S)" "$@"; }
# A cargo target directory: cargo writes CACHEDIR.TAG at its top.
mk_target() { mkdir -p "$1/debug"; echo sig > "$1/CACHEDIR.TAG"; }

setup() {
  rm -rf "$T/caches" "$T/calls"; r=$T/caches/vol
  mk_target "$r/ws/target"
  mkdir -p "$r/mirror/x/target" "$r/.cargo/registry/target" \
    "$r/cargo/git/checkouts/foo-abc/1234/crates/target-spec/src" \
    "$r/cargo/git/checkouts/foo-abc/1234/crates/real/target/debug" \
    "$r/src/targets" "$r/src/target-spec"
  echo sig > "$r/cargo/git/checkouts/foo-abc/1234/crates/real/target/CACHEDIR.TAG"
  for f in ws/target/debug/old ws/target/debug/Cargo.lock ws/target/debug/new mirror/x/target/m .cargo/registry/target/r \
    cargo/git/checkouts/foo-abc/1234/crates/target-spec/src/lib.rs \
    cargo/git/checkouts/foo-abc/1234/crates/real/target/debug/c src/targets/a.rs src/target-spec/b.rs; do echo data > "$r/$f"; done
  old "$r/ws/target/debug/old" "$r/ws/target/debug/Cargo.lock" "$r/mirror/x/target/m" "$r/.cargo/registry/target/r" \
    "$r/cargo/git/checkouts/foo-abc/1234/crates/target-spec/src/lib.rs" \
    "$r/cargo/git/checkouts/foo-abc/1234/crates/real/target/debug/c" "$r/src/targets/a.rs" "$r/src/target-spec/b.rs"
}
# shellcheck disable=SC2034
run() { env PATH="$T/bin:$PATH" HOSTNAME=me FAKE_DIR="$T" "$@" sh "$T/prune.sh" >"$T/out" 2>&1; rc=$?; }
r=$T/caches/vol

setup; run FAKE_PODS=
check "old target file pruned" '[ ! -e $r/ws/target/debug/old ]'
check "new file kept" '[ -e $r/ws/target/debug/new ]'
check "lock file kept" '[ -e $r/ws/target/debug/Cargo.lock ]'
check "mirror kept" '[ -e $r/mirror/x/target/m ]'
check "registry kept" '[ -e $r/.cargo/registry/target/r ]'
check "target-spec/ in git checkouts kept" '[ -e $r/cargo/git/checkouts/foo-abc/1234/crates/target-spec/src/lib.rs ]'
check "real target under git checkouts kept" '[ -e $r/cargo/git/checkouts/foo-abc/1234/crates/real/target/debug/c ]'
check "targets/ without CACHEDIR.TAG kept" '[ -e $r/src/targets/a.rs ] && [ -e $r/src/target-spec/b.rs ]'

setup; run FAKE_PODS="Running p1 vol
"
check "busy pod: skipped" '[ -e $r/ws/target/debug/old ] && grep -q "in use by p1" $T/out'

setup; run FAKE_PODS="Unknown p1 vol
"
check "Unknown pod counts as busy" '[ -e $r/ws/target/debug/old ]'

setup; run FAKE_FAIL=1
check "kubectl failure: nothing deleted, job fails" '[ -e $r/ws/target/debug/old ] && [ $rc -ne 0 ]'

setup; echo "vol 0" > "$T/config/caps"; run FAKE_PODS=
check "cap prune removes recent target files" '[ ! -e $r/ws/target/debug/new ]'
echo "vol 1" > "$T/config/caps"

# The CI's flock on the slot: held lock skips the slot, a free one is pruned.
setup; echo > "$r/ws/target.lock"
flock -n "$r/ws/target.lock" sleep 3 & holder=$!
sleep 1
run FAKE_PODS=
check "held lock: slot skipped" '[ -e $r/ws/target/debug/old ] && grep -q "locked by a run" $T/out && [ $rc -eq 0 ]'
wait "$holder"
run FAKE_PODS=
check "free lock: slot pruned" '[ ! -e $r/ws/target/debug/old ] && [ -e $r/ws/target.lock ]'

# No lock file: the pod check is repeated; busy before the slot stops the volume.
setup; run FAKE_PODS= FAKE_BUSY_AFTER=1
check "turns busy mid-run: stopped, nothing deleted" '[ -e $r/ws/target/debug/old ] && grep -q "stopped" $T/out'

# A file touched after the scan is not removed.
setup; touch "$r/ws/target/debug/old"; run FAKE_PODS=
check "recently modified file kept" '[ -e $r/ws/target/debug/old ]'

exit $fail
