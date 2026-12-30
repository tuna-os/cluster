#!/bin/sh
# Mutation testing for infrastructure/cluster-observer/src/observer.py.
# Not part of scripts/validate.sh: the `tests` stage is standard library only,
# and this needs mutmut (pip install 'mutmut==3.10.0') and takes about ten minutes.
#
#   sh infrastructure/cluster-observer/mutation.sh
#       run mutmut; fail when any function has more surviving mutants than
#       infrastructure/cluster-observer/mutation-baseline.txt
#   sh infrastructure/cluster-observer/mutation.sh --update
#       run mutmut and rewrite the baseline
#
# A "survivor" is a mutant the tests did not kill ("survived") or no test runs
# ("no tests"). Config: infrastructure/cluster-observer/src/pyproject.toml.
set -eu
root=$(cd "$(dirname "$0")/../.." && pwd)
baseline=$root/infrastructure/cluster-observer/mutation-baseline.txt
mode=${1:-check}
case $mode in check | --update) ;; *) echo "usage: $0 [--update]" >&2; exit 2 ;; esac
command -v mutmut > /dev/null || { echo "mutmut is not installed: pip install 'mutmut==3.10.0'" >&2; exit 2; }

tmp=$(mktemp -d)
# mutmut writes its work copy to $root/.mutants (git-ignored). It holds a copy
# of apps/, which validate.sh would otherwise scan, so remove it afterwards.
cleanup() { rm -rf "$tmp" "$root/.mutants"; }
trap cleanup EXIT
rm -rf "$root/.mutants"

cd "$root/infrastructure/cluster-observer/src"
if ! mutmut run > "$tmp/run.log" 2>&1; then
  tail -c 3000 "$tmp/run.log" >&2
  echo "FAIL: mutmut run" >&2
  exit 1
fi
# --all lists killed mutants too, so empty or unreadable output cannot pass for
# "nothing survived".
mutmut results --all true > "$tmp/results.txt"

# "observer.x_reconcile__mutmut_12: survived" -> "x_reconcile survived"
sed -n -E 's/^ *observer\.([^:]*)__mutmut_[0-9]+: (.*)$/\1 \2/p' "$tmp/results.txt" > "$tmp/parsed.txt"
if [ ! -s "$tmp/parsed.txt" ]; then
  echo "FAIL: no mutant in the output of 'mutmut results'; is this mutmut 3.10.0?" >&2
  exit 1
fi

# Every status must be one that says whether the tests caught the mutant.
bad=$(awk '{ sub(/^[^ ]+ /, "") } !/^(killed|timeout|caught by type check|skipped|survived|no tests)$/ { c[$0]++ }
  END { for (s in c) printf "%d %s; ", c[s], s }' "$tmp/parsed.txt")
if [ -n "$bad" ]; then
  echo "FAIL: mutmut left mutants without a verdict: $bad" >&2
  exit 1
fi

awk '
  $2 == "survived" { s[$1]++ }
  $2 == "no" { n[$1]++ }
  { seen[$1] = 1 }
  END { for (f in seen) print f, s[f] + 0, n[f] + 0 }' "$tmp/parsed.txt" | LC_ALL=C sort > "$tmp/current.txt"

total() { awk '{ s += $2; n += $3 } END { printf "%d survived, %d without tests", s, n }' "$1"; }

if [ "$mode" = --update ]; then
  {
    echo "# Surviving mutants per function of observer.py: survived, no tests."
    echo "# Written by 'sh infrastructure/cluster-observer/mutation.sh --update'; the check fails when a function exceeds its line."
    awk '$2 + $3 > 0' "$tmp/current.txt"
  } > "$baseline"
  echo "baseline written: $(total "$tmp/current.txt")"
  exit 0
fi

[ -f "$baseline" ] || { echo "FAIL: $baseline is missing; run with --update" >&2; exit 1; }
grep -v '^#' "$baseline" | LC_ALL=C sort > "$tmp/base.txt"
awk '
  NR == FNR { bs[$1] = $2; bn[$1] = $3; next }
  {
    if ($2 > bs[$1] + 0 || $3 > bn[$1] + 0) {
      printf "FAIL: %s: %d survived (baseline %d), %d without tests (baseline %d)\n", $1, $2, bs[$1] + 0, $3, bn[$1] + 0
      bad = 1
    } else if ($2 < bs[$1] + 0 || $3 < bn[$1] + 0) {
      better = 1
    }
  }
  END {
    if (better) print "fewer survivors than the baseline: run with --update to lower it"
    exit bad
  }' "$tmp/base.txt" "$tmp/current.txt" || { echo "mutation check: failed (baseline: $(total "$tmp/base.txt"))" >&2; exit 1; }
echo "mutation check: ok ($(total "$tmp/current.txt"); baseline $(total "$tmp/base.txt"))"
