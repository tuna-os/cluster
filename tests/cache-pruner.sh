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
awk '/^  prune.sh: \|$/{on=1; next} on' "$yaml" |
  sed -e 's/^      //' -e "s#/config#$T/config#g" -e "s#/caches#$T/caches#g" \
    -e "s#/tmp/files#$T/files#g" -e "s#/tmp/slots#$T/slots#g" \
    -e "s#/tmp/delete-failures#$T/delete-failures#g" > "$T/prune.sh"
[ -s "$T/prune.sh" ] || { echo "FAIL could not extract script"; exit 1; }
sed 's/cap \* 1024 \* 1024/cap * 8/' "$T/prune.sh" > "$T/prune-smallcap.sh"
prune_script=$T/prune.sh

mkdir -p "$T/bin" "$T/config"
echo 7 > "$T/config/max-age-days"
echo "vol 1" > "$T/config/caps"
REAL_RM=$(command -v rm)
cat > "$T/bin/kubectl" <<'K'
#!/bin/sh
[ -n "${FAKE_FAIL:-}" ] && { echo "error: forbidden" >&2; exit 1; }
n=$(cat "$FAKE_DIR/calls" 2>/dev/null || echo 0); n=$((n + 1)); echo "$n" > "$FAKE_DIR/calls"
[ "${FAKE_FAIL_AT:-0}" -ne "$n" ] || { echo "error: forbidden" >&2; exit 1; }
if [ -n "${FAKE_BUSY_AFTER:-}" ] && [ "$n" -gt "$FAKE_BUSY_AFTER" ]; then printf 'Running\tlate\tnode1\tvol\t\n'; exit 0; fi
printf '%s' "${FAKE_PODS:-}"
K
cat > "$T/bin/rm" <<'R'
#!/bin/sh
last=
for arg do last=$arg; done
[ "$last" != "${FAKE_RM_FAIL_PATH:-}" ] || exit 1
exec "$REAL_RM" "$@"
R
cat > "$T/bin/du" <<'D'
#!/bin/sh
for arg do last=$arg; done
[ "$last" != "${FAKE_DU_FAIL_PATH:-}" ] || { echo "du: $last: No such file or directory" >&2; exit 1; }
exec "$REAL_DU" "$@"
D
chmod +x "$T/bin/kubectl"
chmod +x "$T/bin/rm"
chmod +x "$T/bin/du"
REAL_DU=$(command -v du)

old() { touch -t "$(date -u -d "@$(( $(date +%s) - 2592000 ))" +%Y%m%d%H%M.%S)" "$@"; }
two_days_old() { touch -t "$(date -u -d "@$(( $(date +%s) - 172800 ))" +%Y%m%d%H%M.%S)" "$@"; }
# A cargo target directory: cargo writes CACHEDIR.TAG at its top.
mk_target() { mkdir -p "$1/debug"; echo sig > "$1/CACHEDIR.TAG"; }

setup() {
  rm -rf "$T/caches" "$T/calls"; r=$T/caches/vol
  mk_target "$r/ws/target"
  mkdir -p "$r/mirror/x/target" "$r/.cargo/registry/target" \
    "$r/toolchains/stable/target/debug" "$r/rustup/target/debug" \
    "$r/cargo/git/checkouts/foo-abc/1234/crates/target-spec/src" \
    "$r/cargo/git/checkouts/foo-abc/1234/crates/real/target/debug" \
    "$r/src/targets" "$r/src/target-spec" "$r/ws/sccache"
  # Markers under the deny-listed paths: find descends into mirror/,
  # toolchains/ and rustup/, so removing protected() must fail the test.
  # .cargo/ and git/checkouts are never descended into; the markers pin that.
  echo sig > "$r/mirror/x/target/CACHEDIR.TAG"
  echo sig > "$r/toolchains/stable/target/CACHEDIR.TAG"
  echo sig > "$r/rustup/target/CACHEDIR.TAG"
  echo sig > "$r/.cargo/registry/target/CACHEDIR.TAG"
  echo sig > "$r/cargo/git/checkouts/foo-abc/1234/crates/real/target/CACHEDIR.TAG"
  # A cachedir that is not a target directory: the *target* name rule keeps it.
  echo sig > "$r/ws/sccache/CACHEDIR.TAG"
  for f in ws/target/debug/old ws/target/debug/Cargo.lock ws/target/debug/new mirror/x/target/m .cargo/registry/target/r \
    toolchains/stable/target/debug/t rustup/target/debug/u \
    cargo/git/checkouts/foo-abc/1234/crates/target-spec/src/lib.rs \
    cargo/git/checkouts/foo-abc/1234/crates/real/target/debug/c src/targets/a.rs src/target-spec/b.rs ws/sccache/blob; do echo data > "$r/$f"; done
  old "$r/ws/target/debug/old" "$r/ws/target/debug/Cargo.lock" "$r/mirror/x/target/m" "$r/.cargo/registry/target/r" \
    "$r/toolchains/stable/target/debug/t" "$r/rustup/target/debug/u" \
    "$r/cargo/git/checkouts/foo-abc/1234/crates/target-spec/src/lib.rs" \
    "$r/cargo/git/checkouts/foo-abc/1234/crates/real/target/debug/c" "$r/src/targets/a.rs" "$r/src/target-spec/b.rs" "$r/ws/sccache/blob"
}
# shellcheck disable=SC2034
run() { env PATH="$T/bin:$PATH" POD_NAME=me NODE_NAME=node1 FAKE_DIR="$T" REAL_RM="$REAL_RM" REAL_DU="$REAL_DU" "$@" timeout 120 sh "$prune_script" >"$T/out" 2>&1; rc=$?; }
r=$T/caches/vol
# Hold a lock across run calls until release, however slow the machine is. A
# holder with a fixed sleep can expire before the pruner reaches the lock.
hold_lock() { exec 7< "$1"; flock -n 7 || { echo "FAIL cannot lock $1"; fail=1; }; }
release_lock() { exec 7<&-; }

if grep -Eq '^[[:space:]]+runAsUser: 0$' "$yaml"; then
  echo "ok   manifest runs pruner as root"
else
  echo "FAIL manifest runs pruner as root"; fail=1
fi
if grep -Fq 'capabilities: {drop: [ALL], add: [DAC_OVERRIDE, FOWNER]}' "$yaml"; then
  echo "ok   manifest keeps minimal capabilities"
else
  echo "FAIL manifest keeps minimal capabilities"; fail=1
fi

setup; run FAKE_PODS=
check "old target file pruned" '[ ! -e $r/ws/target/debug/old ]'
check "new file kept" '[ -e $r/ws/target/debug/new ]'
check "lock file kept" '[ -e $r/ws/target/debug/Cargo.lock ]'
check "marker under mirror kept" '[ -e $r/mirror/x/target/m ]'
check "marker under toolchains kept" '[ -e $r/toolchains/stable/target/debug/t ]'
check "marker under rustup kept" '[ -e $r/rustup/target/debug/u ]'
check "marker under registry kept" '[ -e $r/.cargo/registry/target/r ]'
check "target-spec/ in git checkouts kept" '[ -e $r/cargo/git/checkouts/foo-abc/1234/crates/target-spec/src/lib.rs ]'
check "real target under git checkouts kept" '[ -e $r/cargo/git/checkouts/foo-abc/1234/crates/real/target/debug/c ]'
check "targets/ without CACHEDIR.TAG kept" '[ -e $r/src/targets/a.rs ] && [ -e $r/src/target-spec/b.rs ]'
check "cachedir without target in path kept" '[ -e $r/ws/sccache/blob ]'

setup; run FAKE_PODS="$(printf 'Running\tp1\tnode1\tvol\t\n')"
check "busy pod: skipped" '[ -e $r/ws/target/debug/old ] && grep -q "in use by p1" $T/out'
# The observer reads each volume's size from this log, busy or not.
check "busy pod: size still reported, nothing deleted" \
  'grep -Eqx "vol: [0-9]+ KiB used, cap 1 GiB, max age 7 d" $T/out && [ -e $r/ws/target/debug/old ] && ! grep -q "after .* prune" $T/out'

# A du that fails on a busy volume gives no size and stops nothing else.
printf 'vol 1\nvol2 1\n' > "$T/config/caps"
setup; mk_target "$T/caches/vol2/target"; echo data > "$T/caches/vol2/target/debug/old"; old "$T/caches/vol2/target/debug/old"
run FAKE_PODS="$(printf 'Running\tp1\tnode1\tvol\t\n')" FAKE_DU_FAIL_PATH="$r"
check "failed du on a busy volume: nothing deleted, next volume pruned" \
  '[ "$rc" -eq 0 ] && [ -e $r/ws/target/debug/old ] && ! grep -Eq "^vol: [0-9]+ KiB" $T/out && [ ! -e $T/caches/vol2/target/debug/old ]'
echo "vol 1" > "$T/config/caps"

setup; run FAKE_PODS="$(printf 'Unknown\tp1\tnode1\tvol\t\n')"
check "Unknown pod counts as busy" '[ -e $r/ws/target/debug/old ]'

# Pods on another node do not hold this node's copy; a pod this pruner would
# race with on this node does, whether it mounts the claim or the hostPath.
setup; run FAKE_PODS="$(printf 'Running\tp1\tnode2\tvol\t\n')"
check "pod on another node ignored" '[ ! -e $r/ws/target/debug/old ]'
setup; run FAKE_PODS="$(printf 'Pending\tp1\t\tvol\t\n')"
check "unscheduled pod counts as busy" '[ -e $r/ws/target/debug/old ] && grep -q "in use by p1" $T/out'
setup; run FAKE_PODS="$(printf 'Running\tme\tnode1\tvol\t\n')"
check "own pod is not busy" '[ ! -e $r/ws/target/debug/old ]'
setup; run FAKE_PODS="$(printf 'Failed\tp1\tnode1\tvol\t\n')"
check "failed pod is not busy" '[ ! -e $r/ws/target/debug/old ]'

echo "vol 1 /var/lib/tuna-ci-cache/tuna-desktop /var/lib/k3s-fast/pac-tuna-desktop-cache" > "$T/config/caps"
setup; run FAKE_PODS="$(printf 'Running\tp1\tnode1\tother\t/var/lib/tuna-ci-cache/tuna-desktop\n')"
check "hostPath pod on this node: skipped" '[ -e $r/ws/target/debug/old ] && grep -q "in use by p1" $T/out'
setup; run FAKE_PODS="$(printf 'Running\tp1\tnode1\tother\t/tmp/x /var/lib/tuna-ci-cache/tuna-desktop/\n')"
check "hostPath with trailing slash among others: skipped" '[ -e $r/ws/target/debug/old ]'
setup; run FAKE_PODS="$(printf 'Running\tp1\tnode1\tother\t/var/lib/k3s-fast/pac-tuna-desktop-cache/x\n')"
check "hostPath below the real directory: skipped" '[ -e $r/ws/target/debug/old ]'
setup; run FAKE_PODS="$(printf 'Running\tp1\tnode1\tother\t/var/lib\n')"
check "hostPath on a parent directory: skipped" '[ -e $r/ws/target/debug/old ]'
setup; run FAKE_PODS="$(printf 'Running\tp1\tnode2\tother\t/var/lib/tuna-ci-cache/tuna-desktop\n')"
check "hostPath pod on another node ignored" '[ ! -e $r/ws/target/debug/old ]'
setup; run FAKE_PODS="$(printf 'Running\tp1\tnode1\tother\t/var/lib/tuna-ci-cache/tuna-desktop-other\n')"
check "sibling hostPath with the same prefix ignored" '[ ! -e $r/ws/target/debug/old ]'
echo "vol 1" > "$T/config/caps"
setup; run FAKE_PODS="$(printf 'Running\tp1\tnode1\tother\t/var/lib/tuna-ci-cache/tuna-desktop\n')"
check "hostPath pod ignored for a volume without hostPath" '[ ! -e $r/ws/target/debug/old ]'

# gtk-office-suite's PaC jobs write /var/lib/tuna-ci-cache/gtk-office-suite on
# every node; a pod with that hostPath on this node blocks the gtk volume.
echo "vol 1 /var/lib/tuna-ci-cache/gtk-office-suite" > "$T/config/caps"
setup; run FAKE_PODS="$(printf 'Running\tp1\tnode1\tother\t/var/lib/tuna-ci-cache/gtk-office-suite\n')"
check "gtk hostPath pod on this node: skipped" '[ -e $r/ws/target/debug/old ] && grep -q "in use by p1" $T/out'
setup; run FAKE_PODS="$(printf 'Running\tp1\tnode2\tother\t/var/lib/tuna-ci-cache/gtk-office-suite\n')"
check "gtk hostPath pod on another node ignored" '[ ! -e $r/ws/target/debug/old ]'
setup; run FAKE_PODS="$(printf 'Running\tp1\tnode1\tother\t/var/lib/tuna-ci-cache/gtk-office-suite/target-root-1\n')"
check "gtk hostPath below the cache directory: skipped" '[ -e $r/ws/target/debug/old ]'
setup; run FAKE_PODS="$(printf 'Running\tp1\tnode1\tgtk-office-suite-cache\t\n')"
check "legacy gtk PVC pod does not block the hostPath volume" '[ ! -e $r/ws/target/debug/old ]'
echo "vol 1" > "$T/config/caps"

setup; run FAKE_PODS= NODE_NAME=
check "empty NODE_NAME: refuses to run" '[ "$rc" -ne 0 ] && [ -e $r/ws/target/debug/old ]'
setup; run FAKE_PODS= POD_NAME=
check "empty POD_NAME: refuses to run" '[ "$rc" -ne 0 ] && [ -e $r/ws/target/debug/old ]'

# Each volume goes to the CronJob of the node that holds it.
check "karnataka job mounts tuna-desktop by hostPath" \
  'grep -Fq "hostPath: {path: /var/lib/tuna-ci-cache/tuna-desktop, type: Directory}" "$yaml"'
check "bihar job pinned and tolerates slow-link" \
  'grep -Fq "nodeSelector: {kubernetes.io/hostname: bihar}" "$yaml" && grep -Fq "tolerations: [{key: tuna-os/slow-link" "$yaml"'
check "karnataka job pinned" 'grep -Fq "nodeSelector: {kubernetes.io/hostname: karnataka}" "$yaml"'
# shellcheck disable=SC2034 # used in the eval'd check below
gtk_hp="hostPath: {path: /var/lib/tuna-ci-cache/gtk-office-suite, type: Directory}"
check "both jobs mount the gtk hostPath" '[ "$(grep -Fc "$gtk_hp" "$yaml")" -eq 2 ]'
check "no job mounts the legacy gtk PVC" '! grep -Fq "claimName: gtk-office-suite-cache" "$yaml"'
check "both caps lists cap gtk by its hostPath" \
  '[ "$(grep -Ec "^    gtk-office-suite-cache [0-9]+ /var/lib/tuna-ci-cache/gtk-office-suite\$" "$yaml")" -eq 2 ]'
check "tuna-desktop PVC not mounted by the pruner" '! grep -Fq "claimName: tuna-desktop-cache" "$yaml"'

# The slot markers are how find_slots discovers a slot: pruning them would drop
# an idle slot out of the cap for good. Run 1 sees both markers and one file
# old; run 2 must still find the slot and prune a file that aged since.
setup
echo '{}' > "$r/ws/target/.rustc_info.json"
old "$r/ws/target/CACHEDIR.TAG" "$r/ws/target/.rustc_info.json"
run FAKE_PODS=
check "age pass: old file pruned, markers kept" \
  '[ ! -e $r/ws/target/debug/old ] && [ -e $r/ws/target/CACHEDIR.TAG ] && [ -e $r/ws/target/.rustc_info.json ]'
echo data > "$r/ws/target/debug/aged-later"; old "$r/ws/target/debug/aged-later"
run FAKE_PODS=
check "second run still finds the slot and prunes the file aged since" \
  '[ ! -e $r/ws/target/debug/aged-later ] && [ -e $r/ws/target/CACHEDIR.TAG ] && [ -e $r/ws/target/.rustc_info.json ]'
setup
echo '{}' > "$r/ws/target/.rustc_info.json"
old "$r/ws/target/CACHEDIR.TAG" "$r/ws/target/.rustc_info.json"
echo "vol 0" > "$T/config/caps"; run FAKE_PODS=
check "cap pass (cap 0): files pruned, markers kept" \
  '[ ! -e $r/ws/target/debug/new ] && [ -e $r/ws/target/CACHEDIR.TAG ] && [ -e $r/ws/target/.rustc_info.json ]'
echo "vol 1" > "$T/config/caps"

# Lock files are matched on the file name, not on the path: crates such as
# lock_api and block-buffer put "lock" in directory and artifact names, and a
# workspace called blocked-ws is an ordinary slot.
lock_tree() {
  setup
  mk_target "$r/blocked-ws/target"
  mkdir -p "$r/ws/target/debug/build/lock_api-1" "$r/ws/target/debug/.fingerprint/block-buffer-1" \
    "$r/ws/target/debug/deps" "$r/blocked-ws/target/debug"
  for f in ws/target/debug/build/lock_api-1/out ws/target/debug/.fingerprint/block-buffer-1/lib \
    ws/target/debug/deps/libblock_buffer-1.rlib blocked-ws/target/debug/x; do
    echo data > "$r/$f"; old "$r/$f"
  done
}
lock_tree; run FAKE_PODS=
check "age pass: files under lock_api/block-buffer paths pruned" \
  '[ ! -e $r/ws/target/debug/build/lock_api-1/out ] && [ ! -e $r/ws/target/debug/.fingerprint/block-buffer-1/lib ] && [ ! -e $r/ws/target/debug/deps/libblock_buffer-1.rlib ]'
check "age pass: slot under blocked-ws/target found and pruned" '[ ! -e $r/blocked-ws/target/debug/x ]'
check "age pass: Cargo.lock still kept" '[ -e $r/ws/target/debug/Cargo.lock ]'
lock_tree; echo "vol 0" > "$T/config/caps"; run FAKE_PODS=
check "cap pass (cap 0): files under lock_api/block-buffer paths pruned" \
  '[ ! -e $r/ws/target/debug/build/lock_api-1/out ] && [ ! -e $r/ws/target/debug/.fingerprint/block-buffer-1/lib ] && [ ! -e $r/ws/target/debug/deps/libblock_buffer-1.rlib ] && [ ! -e $r/blocked-ws/target/debug/x ]'
check "cap pass: Cargo.lock kept" '[ -e $r/ws/target/debug/Cargo.lock ]'
echo "vol 1" > "$T/config/caps"

setup; run FAKE_FAIL=1
check "kubectl failure: nothing deleted, job fails" '[ -e $r/ws/target/debug/old ] && [ $rc -ne 0 ]'

setup; echo "vol 0" > "$T/config/caps"; run FAKE_PODS=
check "cap prune removes recent target files" '[ ! -e $r/ws/target/debug/new ]'
echo "vol 1" > "$T/config/caps"

# When eligible files can bring the volume under its cap, the final usage
# must actually satisfy the configured limit.
setup
rm -rf "$r"; mkdir -p "$r/ws/target/debug"
echo sig > "$r/ws/target/CACHEDIR.TAG"
dd if=/dev/zero of="$r/ws/target/debug/recent" bs=1024 count=1024 2>/dev/null
# 32 KiB: on ext4 the four directories and CACHEDIR.TAG that stay take 20 KiB.
echo "vol 4" > "$T/config/caps"; prune_script=$T/prune-smallcap.sh; run FAKE_PODS=; prune_script=$T/prune.sh
check "cap prune meets cap when deletable files suffice" \
  '[ "$rc" -eq 0 ] && [ "$(du -sk "$r" | cut -f1)" -le 32 ] && ! grep -q "remains over cap" "$T/out"'

# The cap pass orders candidates across the whole volume, not slot by slot.
setup
rm -rf "$r"; a_file=$r/a/target/debug/recent; b_file=$r/b/target/debug/recent
mk_target "$r/a/target"; mk_target "$r/b/target"
dd if=/dev/zero of="$a_file" bs=1024 count=1024 2>/dev/null
dd if=/dev/zero of="$b_file" bs=1024 count=1024 2>/dev/null
two_days_old "$b_file"
used=$(du -sk "$r" | cut -f1)
echo "vol $(((used - 512) / 8))" > "$T/config/caps"
prune_script=$T/prune-smallcap.sh; run FAKE_PODS=; prune_script=$T/prune.sh
echo "vol 1" > "$T/config/caps"
check "cap prunes the globally oldest file across slots" \
  '[ "$rc" -eq 0 ] && [ ! -e "$b_file" ] && [ -e "$a_file" ] && ! grep -q "remains over cap" "$T/out"'

# Cargo hard-links deps/* into debug/*. Deleting one link frees nothing, so the
# cap pass must keep going until the last link is gone, not stop when its
# running estimate (full size per link) falls under the cap.
setup
rm -rf "$r"; mk_target "$r/ws/target"; mkdir -p "$r/ws/target/debug/deps"
dd if=/dev/zero of="$r/ws/target/debug/deps/lib.rlib" bs=1024 count=1024 2>/dev/null
for l in a b c d; do ln "$r/ws/target/debug/deps/lib.rlib" "$r/ws/target/debug/$l.rlib"; done
echo "vol 8" > "$T/config/caps"
prune_script=$T/prune-smallcap.sh; run FAKE_PODS=; prune_script=$T/prune.sh
echo "vol 1" > "$T/config/caps"
check "cap prune counts a hard-linked inode once, when its last link goes" \
  '[ "$rc" -eq 0 ] && [ "$(du -sk "$r" | cut -f1)" -le 64 ] && [ ! -e "$r/ws/target/debug/deps/lib.rlib" ] && [ ! -e "$r/ws/target/debug/d.rlib" ] && ! grep -q "remains over cap" "$T/out"'

# If no discovered target slot can reduce usage, the job reports an unmet cap
# and fails rather than silently claiming success.
setup
rm -rf "$r"; mkdir -p "$r/unmanaged"; echo data > "$r/unmanaged/keep"
echo "vol 0" > "$T/config/caps"; run FAKE_PODS=
check "unmet cap without eligible files fails visibly" \
  '[ "$rc" -ne 0 ] && grep -q "vol: remains over cap" "$T/out"'
echo "vol 1" > "$T/config/caps"

# A locked slot is an intentional skip: surface why the cap remains unmet,
# but keep the job successful so it can retry after the CI run.
setup
echo > "$r/ws/target.lock"
echo "vol 0" > "$T/config/caps"
hold_lock "$r/ws/target.lock"
run FAKE_PODS=
check "locked over-cap slot is reported as successful skip" \
  '[ "$rc" -eq 0 ] && grep -q "remains over cap.*locked" "$T/out"'
release_lock
echo "vol 1" > "$T/config/caps"

# The CI's flock on the slot: held lock skips the slot, a free one is pruned.
setup; echo > "$r/ws/target.lock"
hold_lock "$r/ws/target.lock"
run FAKE_PODS=
check "held lock: slot skipped" '[ -e $r/ws/target/debug/old ] && grep -q "locked by a run" $T/out && [ $rc -eq 0 ]'
release_lock
run FAKE_PODS=
check "free lock: slot pruned" '[ ! -e $r/ws/target/debug/old ] && [ -e $r/ws/target.lock ]'

# tuna-desktop's target lives below target/<key>/slotN while the CI lock is
# target/<key>/slotN.lock, not beside the target directory.
setup
rm -rf "$r/ws/target"
slot=$r/ws/target/cache-key/slot1
mkdir -p "$slot/workspace/target/debug"
echo sig > "$slot/workspace/target/CACHEDIR.TAG"
echo data > "$slot/workspace/target/debug/old"
old "$slot/workspace/target/debug/old"
echo > "$r/ws/target/cache-key/slot1.lock"
hold_lock "$r/ws/target/cache-key/slot1.lock"
run FAKE_PODS=
check "nested CI slot lock: slot skipped" \
  '[ -e "$slot/workspace/target/debug/old" ] && grep -q "locked by a run" "$T/out" && [ "$rc" -eq 0 ]'
release_lock
run FAKE_PODS=
check "nested CI slot lock: free slot pruned" \
  '[ ! -e "$slot/workspace/target/debug/old" ] && [ -e "$r/ws/target/cache-key/slot1.lock" ]'

# A cargo target directory can hold another one (trybuild, cargo-in-cargo
# fixtures). The outermost marked directory is the slot, so the outer files are
# pruned too and no file belongs to two slots.
nested_tree() {
  setup; rm -rf "$r"; mkdir -p "$r"
  outer=$r/ws/target; inner=$r/ws/target/tests/x/target
  mkdir -p "$outer/debug" "$inner/debug"
  echo sig > "$outer/CACHEDIR.TAG"; echo sig > "$inner/CACHEDIR.TAG"
  echo data > "$outer/debug/big"; echo data > "$inner/debug/small"
}
# 1 MiB files: only a cap pass that reaches both slots gets under the small
# cap. (Cap 0 cannot be met: the markers are never deleted.)
nested_big() {
  dd if=/dev/zero of="$outer/debug/big" bs=1024 count=1024 2>/dev/null
  dd if=/dev/zero of="$inner/debug/small" bs=1024 count=1024 2>/dev/null
}
nested_ok='[ ! -e "$outer/debug/big" ] && [ ! -e "$inner/debug/small" ] && [ -e "$outer/CACHEDIR.TAG" ] && [ -e "$inner/CACHEDIR.TAG" ] && [ "$rc" -eq 0 ] && ! grep -q "remains over cap" "$T/out"'
nested_tree; nested_big; echo "vol 8" > "$T/config/caps"
prune_script=$T/prune-smallcap.sh; run FAKE_PODS=; prune_script=$T/prune.sh
check "nested target, cap pass: outer and inner files pruned, markers kept" "$nested_ok"
nested_tree; echo "vol 1" > "$T/config/caps"; old "$outer/debug/big" "$inner/debug/small"; run FAKE_PODS=
check "nested target, age pass: outer and inner files pruned, markers kept" "$nested_ok"
echo "vol 1" > "$T/config/caps"

# A held lock of a slot nested inside the outer slot skips the whole outer slot.
# The inner lock is beside the inner target, or beside an ancestor of it.
nested_lock() { # $1: lock file, $2: inner target dir (both below the outer slot)
  nested_tree; rm -rf "$r/ws/target/tests"
  inner=$r/ws/target/tests/$2; mkdir -p "$inner/debug"
  echo sig > "$inner/CACHEDIR.TAG"; echo data > "$inner/debug/small"
  old "$outer/debug/big" "$inner/debug/small"
  lockf=$r/ws/target/tests/$1; echo > "$lockf"
  hold_lock "$lockf"
  run FAKE_PODS=
}
nested_lock x/target.lock x/target
check "nested slot lock held: outer slot skipped" \
  '[ -e "$outer/debug/big" ] && [ -e "$inner/debug/small" ] && grep -q "locked by a run" "$T/out" && [ "$rc" -eq 0 ]'
release_lock; run FAKE_PODS=
check "nested slot lock free: outer slot pruned" '[ ! -e "$outer/debug/big" ] && [ ! -e "$inner/debug/small" ] && [ -e "$lockf" ]'
nested_lock slot1.lock slot1/work/target
check "lock beside an ancestor of the nested slot held: outer slot skipped" \
  '[ -e "$outer/debug/big" ] && [ -e "$inner/debug/small" ] && grep -q "locked by a run" "$T/out" && [ "$rc" -eq 0 ]'
release_lock; run FAKE_PODS=
check "lock beside an ancestor of the nested slot free: outer slot pruned" '[ ! -e "$outer/debug/big" ] && [ ! -e "$inner/debug/small" ]'
# The cap pass takes the nested locks too.
nested_lock x/target.lock x/target
echo "vol 0" > "$T/config/caps"; run FAKE_PODS=
check "nested slot lock held, cap pass: outer slot skipped" \
  '[ -e "$outer/debug/big" ] && [ -e "$inner/debug/small" ] && grep -q "locked by a run" "$T/out" && [ "$rc" -eq 0 ]'
release_lock
echo "vol 1" > "$T/config/caps"

# The outermost slot holds everything below it, but never the deny-listed
# directories (git mirror, toolchains, CARGO_HOME, registry) nor a git checkout
# (tuna-desktop's target/<key>/slotN/workspace holds .git and the sources next
# to its own target directory). Files there are old, and must survive both
# passes; the build output around them is pruned.
deny_tree() {
  setup; rm -rf "$r"; mkdir -p "$r"
  outer=$r/ws/target; deny_files=
  mk_target "$outer"; echo data > "$outer/debug/o"
  mk_target "$outer/rustup/target"; mkdir -p "$outer/mirror/m" "$outer/toolchains/stable/lib" \
    "$outer/home/.cargo/registry/cache" "$outer/cargo-home-x/bin" "$outer/git/db" "$outer/git/checkouts/c"
  ws=$outer/key/slot1/workspace
  mkdir -p "$ws/.git/objects/pack" "$ws/src" "$ws/target/debug"
  echo sig > "$ws/target/CACHEDIR.TAG"; echo data > "$ws/target/debug/b"
  for f in rustup/target/tool mirror/m/pack toolchains/stable/lib/libstd home/.cargo/registry/cache/crate \
    cargo-home-x/bin/cargo git/db/pack git/checkouts/c/lib.rs key/slot1/workspace/.git/objects/pack/p key/slot1/workspace/src/main.rs; do
    echo data > "$outer/$f"; deny_files="$deny_files $outer/$f"
  done
  # shellcheck disable=SC2086
  old "$outer/debug/o" "$ws/target/debug/b" $deny_files
}
deny_kept='kept_all=0; for f in $deny_files; do [ -e "$f" ] || { echo "deleted: $f"; kept_all=1; }; done; [ "$kept_all" -eq 0 ]'
deny_tree; run FAKE_PODS=
check "age pass: deny-listed and checkout files inside an outer slot kept" "$deny_kept"
check "age pass: build output around them pruned" '[ ! -e "$outer/debug/o" ] && [ ! -e "$ws/target/debug/b" ] && [ -e "$outer/CACHEDIR.TAG" ] && [ -e "$ws/target/CACHEDIR.TAG" ]'
deny_tree; echo "vol 0" > "$T/config/caps"; run FAKE_PODS=
check "cap pass: deny-listed and checkout files inside an outer slot kept" "$deny_kept"
check "cap pass: build output around them pruned" '[ ! -e "$outer/debug/o" ] && [ ! -e "$ws/target/debug/b" ]'
echo "vol 1" > "$T/config/caps"

# No lock file: the pod check is repeated; busy before the slot stops the volume.
setup; run FAKE_PODS= FAKE_BUSY_AFTER=1
check "turns busy mid-run: stopped, nothing deleted" '[ -e $r/ws/target/debug/old ] && grep -q "stopped" $T/out'

# The pod check every 200 deletions: busy mid-slot stops the volume after
# about 200 files (the 251st old file may or may not be among them).
setup
mkdir -p "$r/ws/target/debug/many"
i=0; while [ "$i" -lt 250 ]; do echo data > "$r/ws/target/debug/many/f$i"; i=$((i + 1)); done
old "$r"/ws/target/debug/many/f*
run FAKE_PODS= FAKE_BUSY_AFTER=2
check "busy mid-slot: stopped, some deleted, rest kept" \
  'grep -q "stopped" $T/out && [ $(find $r/ws/target/debug/many -type f | wc -l) -ge 50 ] && [ $(find $r/ws/target/debug/many -type f | wc -l) -le 51 ]'

# A pod-list API failure during the periodic recheck must stop pruning, not be
# mistaken for an empty busy-pod list.
setup
mkdir -p "$r/ws/target/debug/many"
i=0; while [ "$i" -lt 250 ]; do echo data > "$r/ws/target/debug/many/f$i"; i=$((i + 1)); done
old "$r"/ws/target/debug/many/f*
run FAKE_PODS= FAKE_FAIL_AT=3
check "pod-list failure mid-slot fails closed" \
  '[ "$rc" -ne 0 ] && [ $(find $r/ws/target/debug/many -type f | wc -l) -ge 50 ]'

# A file touched after the scan is not removed.
setup; touch "$r/ws/target/debug/old"; run FAKE_PODS=
check "recently modified file kept" '[ -e $r/ws/target/debug/old ]'

# A failed unlink is reported and fails the job without stopping other prunes.
setup
echo data > "$r/ws/target/debug/also-old"
echo data > "$r/ws/target/debug/another-old"
old "$r/ws/target/debug/also-old" "$r/ws/target/debug/another-old"
run FAKE_PODS= FAKE_RM_FAIL_PATH="$r/ws/target/debug/old"
if [ "$rc" -ne 0 ] && grep -Fq "vol: cannot delete $r/ws/target/debug/old" "$T/out" &&
  [ ! -e "$r/ws/target/debug/also-old" ] && [ ! -e "$r/ws/target/debug/another-old" ]; then
  echo "ok   failed delete fails job, logs path, continues pruning"
else
  echo "FAIL failed delete fails job, logs path, continues pruning"; fail=1
fi

# File names are data, not records. A name with a newline must not turn the
# text after it into a "<atime> <size> <path>" record, or into a slot, that
# aims rm at a file outside the slot, outside the volume or in protected
# content. Such names are skipped. Every victim is old, so only the injection
# can reach it.
NL=$(printf '\n_'); NL=${NL%_}
old_all() { find "$1" -type f -exec touch -t "$(date -u -d "@$(( $(date +%s) - 2592000 ))" +%Y%m%d%H%M.%S)" {} +; }
inj_tree() {
  setup; vdir=$T/victimdir; rm -rf "$vdir" "$T/victim-rel" "$T/slotvictim"
  mkdir -p "$vdir" "$T/slotvictim/target/debug"
  echo data > "$vdir/f"; echo data > "$T/victim-rel"; echo data > "$T/slotvictim/target/debug/f"
  d=$r/ws/target/debug
  # A relative path (resolved against the working directory), an absolute path
  # outside the volume, and protected content: a toolchain file, a git mirror
  # file and a slot marker. Each name's tail reads as "1 1 <victim>".
  echo data > "$d/evil${NL}1 1 victim-rel"
  mkdir -p "$d/d${NL}1 1 $vdir"; echo data > "$d/d${NL}1 1 $vdir/f"
  mkdir -p "$d/p${NL}1 1 $r/toolchains/stable/target/debug"; echo data > "$d/p${NL}1 1 $r/toolchains/stable/target/debug/t"
  mkdir -p "$d/q${NL}1 1 $r/mirror/x/target"; echo data > "$d/q${NL}1 1 $r/mirror/x/target/m"
  mkdir -p "$d/m${NL}1 1 $r/ws/target"; echo data > "$d/m${NL}1 1 $r/ws/target/CACHEDIR.TAG"
  # A directory name that reads as a new slot outside the volume.
  mkdir -p "$r/inj${NL}M $T/slotvictim/target"; echo sig > "$r/inj${NL}M $T/slotvictim/target/CACHEDIR.TAG"
  old_all "$T/victimdir"; old_all "$T/slotvictim"; old_all "$r"; old "$T/victim-rel"
}
inj_kept='[ -e "$vdir/f" ] && [ -e "$T/victim-rel" ] && [ -e "$T/slotvictim/target/debug/f" ] && [ -e "$r/toolchains/stable/target/debug/t" ] && [ -e "$r/mirror/x/target/m" ] && [ -e "$r/ws/target/CACHEDIR.TAG" ]'
inj_tree; (cd "$T" && run FAKE_PODS=)
check "age pass: newline names inject no record or slot" "$inj_kept"
check "age pass: ordinary old file still pruned with newline names around" '[ ! -e "$r/ws/target/debug/old" ]'
inj_tree; echo "vol 0" > "$T/config/caps"; (cd "$T" && run FAKE_PODS=)
echo "vol 1" > "$T/config/caps"
check "cap pass: newline names inject no record or slot" "$inj_kept"
check "cap pass: ordinary old file still pruned with newline names around" '[ ! -e "$r/ws/target/debug/old" ]'
# rm_checked is the last guard: a path outside the volume or with dot components
# is never removed, whatever reached it.
sed -n '/^protected_file() {$/,/^}$/p;/^protected() {$/,/^}$/p;/^rm_checked() {$/,/^}$/p' "$T/prune.sh" > "$T/guards.sh"
( . "$T/guards.sh"; root=$r; pvc=vol; failure_file=$T/ff; NL=$(printf '\n_'); NL=${NL%_}
  setup; echo data > "$T/outside"; old "$T/outside"; old "$r/ws/target/debug/old"
  mkdir -p "$r/ws/target/x"; echo data > "$r/ws/target/debug/viaDot"; old "$r/ws/target/debug/viaDot"
  rm_checked age "$(date +%s)" "$T/outside"
  rm_checked age "$(date +%s)" "$r/ws/target/x/../debug/viaDot"
  [ -e "$T/outside" ] && [ -e "$r/ws/target/debug/viaDot" ] ) &&
  echo "ok   rm_checked refuses paths outside the volume and with dot components" || { echo "FAIL rm_checked refuses paths outside the volume and with dot components"; fail=1; }

# The deny-list as a unit: every pattern must match its path, and the real
# slot must pass. find never descends under some of these, so only this
# pins the pattern.
sed -n '/^protected_file() {$/,/^}$/p;/^protected() {$/,/^}$/p' "$T/prune.sh" > "$T/protected.sh"
. "$T/protected.sh"
root=$r
for p in mirror/x/target toolchains/stable/target rustup/target .cargo/registry/target \
  cargo-home/x/target cargo/git/checkouts/foo/target cargo/git/db/pack cargo/registry/cache \
  .git/objects/target; do
  if protected "$r/$p/"; then echo "ok   deny-list $p"; else echo "FAIL deny-list $p"; fail=1; fi
done
for p in ws/target/debug/Cargo.lock ws/target.lock ws/target/CACHEDIR.TAG ws/target/.rustc_info.json; do
  if protected_file "$r/$p"; then echo "ok   protected file $p"; else echo "FAIL protected file $p"; fail=1; fi
done
# Directories and slots whose path contains "lock" are ordinary.
for p in ws/target/debug/build/lock_api-1/out ws/target/debug/.fingerprint/block-buffer-1/lib \
  ws/target/debug/deps/libblock_buffer-1.rlib blocked-ws/target/debug/x; do
  if protected_file "$r/$p"; then echo "FAIL $p must not be a protected file"; fail=1; else echo "ok   not protected file $p"; fi
done
for p in ws/target blocked-ws/target clock/target unlock/x/target ws/target/debug/build/lock_api-1; do
  if protected "$r/$p/"; then echo "FAIL slot $p must not be protected"; fail=1; else echo "ok   real slot allowed $p"; fi
done
# A volume root that contains a denied word does not protect its slots.
root=/caches/mirror-vol
if protected "$root/ws/target/"; then echo "FAIL volume name matched"; fail=1; else echo "ok   volume name not matched"; fi

exit $fail
