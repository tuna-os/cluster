#!/bin/bash
# Runs docs/karnataka-disk/prune-idle-targets on a temporary tree with fake
# df, mountpoint and podman.
set -u
here=$(cd "$(dirname "$0")/.." && pwd)
T=$(realpath "$(mktemp -d)"); trap 'rm -rf "$T"' EXIT
fail=0
check() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }

sed -e "s#/var/home/james#$T/home#g" -e "s#/home/james#$T/home#g" \
  -e "s#/var/lib/tuna-ci-scratch#$T/disk#g" "$here/docs/karnataka-disk/prune-idle-targets" > "$T/prune"

mkdir -p "$T/bin"
cat > "$T/bin/df" <<'K'
#!/bin/sh
for p; do :; done
case $p in *build-scratch*) n=$SCRATCH_FREE ;; *) n=500 ;; esac
printf 'Avail\n%sG\n' "$n"
K
printf '#!/bin/sh\nexit 0\n' > "$T/bin/mountpoint"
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
reset() { rm -rf "$T/home"; mkdir -p "$T/home/build-scratch"; }

# A worktree's target, moved from dev/tuna-os to the scratch disk.
deep=$T/home/build-scratch/dev/tuna-os/repo/.claude/worktrees/x/target
reset; target "$deep" 600; prune 500
check "deeply nested output on the scratch disk is deleted" '[ ! -e "$deep/debug" ]'

near=$T/home/build-scratch/dev/tuna-os/repo/target
reset; target "$near" 120; prune 500
check "2 h idle output stays while the scratch disk has room" '[ -e "$near/debug" ]'
reset; target "$near" 120; prune 150
check "2 h idle output goes when the scratch disk is low" '[ ! -e "$near/debug" ]'

src=$T/home/dev/tuna-os/repo/target
reset; target "$src" 120; prune 150
check "a low scratch disk does not shorten the age on /var" '[ -e "$src/debug" ]'
check "nothing is moved to a low scratch disk" '[ ! -L "$src" ]'
reset; target "$src" 120; prune 500
check "output is moved to a scratch disk with room" '[ -L "$src" ] && [ -e "$src/debug/bin" ]'

[ "$fail" = 0 ] || cat "$T/log"
exit "$fail"
