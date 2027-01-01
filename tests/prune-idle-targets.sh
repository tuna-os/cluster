#!/bin/bash
# Runs docs/karnataka-disk/prune-idle-targets on a temporary tree with fake
# df, mountpoint and podman.
set -u
here=$(cd "$(dirname "$0")/.." && pwd)
# Stop without a temporary directory: an empty T would point reset at /home.
T=$(mktemp -d) && T=$(realpath "$T") && [ -n "$T" ] || exit 1
trap 'rm -rf "${T:?}"' EXIT
# The script's settings must not come from the caller.
unset IDLE_MIN PRESSURE_IDLE_MIN MOVE_IDLE_MIN LOW_GB SCRATCH_LOW_GB CAP_GB DRY_RUN
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }

sed -e "s#/var/home/james#$T/home#g" -e "s#/home/james#$T/home#g" \
  -e "s#/var/lib/tuna-ci-scratch#$T/disk#g" "$here/docs/karnataka-disk/prune-idle-targets" > "$T/prune"

mkdir -p "$T/bin"
cat > "$T/bin/df" <<'K'
#!/bin/sh
for p; do :; done
case $p in *build-scratch*) n=$SCRATCH_FREE ;; *) n=${VAR_FREE:-500} ;; esac
printf 'Avail\n%sG\n' "$n"
K
printf '#!/bin/sh\nexit "${UNMOUNTED:-0}"\n' > "$T/bin/mountpoint"
printf '#!/bin/sh\nexit 1\n' > "$T/bin/podman"
chmod +x "$T"/bin/*

# target <dir> <idle minutes>
target() {
  mkdir -p "$1/debug"; echo x > "$1/debug/bin"; echo x > "$1/.rustc_info.json"
  find "$1" -exec touch -d "$2 minutes ago" {} +
}
prune() { # <scratch free GiB>
  SCRATCH_FREE=$1 PATH="$T/bin:$PATH" XDG_RUNTIME_DIR=$T bash "$T/prune" > "$T/log" 2>&1
}
reset() { rm -rf "${T:?}/home" "${T:?}/disk"; mkdir -p "$T/home/build-scratch"; }

# A worktree's target, moved from dev/tuna-os to the scratch disk.
deep=$T/home/build-scratch/dev/tuna-os/repo/.claude/worktrees/x/target
reset; target "$deep" 600; prune 500
check "deeply nested output on the scratch disk is deleted" '[ ! -e "$deep/debug" ]'

near=$T/home/build-scratch/dev/tuna-os/repo/target
reset; target "$near" 120; prune 500
check "2 h idle output stays while the scratch disk has room" '[ -e "$near/debug" ]'
reset; target "$near" 120; prune 150
check "2 h idle output goes when the scratch disk is low" '[ ! -e "$near/debug" ]'

reset; target "$near" 120; UNMOUNTED=1 prune 150
check "scratch pressure is ignored while it is not mounted" '[ -e "$near/debug" ]'

# Worktrees in the other trees on the scratch disk are as deep, or deeper.
for path in home-james/dev/tuna-os/repo llmman-migration/session-roots/s/repo; do
  far=$T/disk/$path/.claude/worktrees/x/target
  reset; target "$far" 600; prune 500
  check "${path%%/*}: deeply nested output is deleted" '[ ! -e "$far/debug" ]'
done

# The other build roots on the scratch disk.
for name in home-james llmman-migration; do
  far=$T/disk/$name/repo/target
  reset; target "$far" 120; VAR_FREE=50 prune 500
  check "$name: a low /var does not shorten the age on the scratch disk" '[ -e "$far/debug" ]'
  reset; target "$far" 120; prune 150
  check "$name: 2 h idle output goes when the scratch disk is low" '[ ! -e "$far/debug" ]'
done

src=$T/home/dev/tuna-os/repo/target
reset; target "$src" 120; prune 150
check "a low scratch disk does not shorten the age on /var" '[ -e "$src/debug" ]'
check "nothing is moved to a low scratch disk" '[ ! -L "$src" ]'
reset; target "$src" 120; prune 500
check "output is moved to a scratch disk with room" '[ -L "$src" ] && [ -e "$src/debug/bin" ]'
# The target counts as 1 GiB, and 200 GiB must stay free after the move.
reset; target "$src" 120; prune 200
check "no move that would leave less than 200 GiB free" '[ ! -L "$src" ]'
reset; target "$src" 120; prune 201
check "a move that leaves 200 GiB free goes ahead" '[ -L "$src" ]'

[ "$fail" = 0 ] || cat "$T/log"
exit "$fail"
