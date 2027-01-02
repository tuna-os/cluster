# Runner pool tuner

ARC scales each runner set between 0 and `maxRunners`. `runner-tuner` (a user
timer on karnataka, every 2 minutes, [files](runner-tuner/)) moves
`maxRunners` itself, by probing:

- a full pool on a healthy node gets one more runner;
- trouble (95% CPU, 85% memory, IO or memory pressure, under 100 GB free, or a
  runner pod evicted, out of memory or stuck Pending) takes it to one fewer than
  were running, and that limit is remembered;
- severe trouble halves it;
- trouble while no extra runners are busy is other load: step down, learn nothing;
- a remembered limit is retried after 30 minutes.

There is no per-pool ceiling. The `tuna-ci` ResourceQuota is the hard stop, and
no pool goes below 2. Lowering the limit does not kill running jobs, so other
load gets room only as jobs finish. bihar is probed over ssh.

`DRY_RUN=1 ~/bin/runner-tuner` prints its decision. Stop it with
`systemctl --user disable --now runner-tuner.timer`.

Flux owns the `tuna-iso-gpu` HelmRelease; `arc`, `tuna-ci-24-04`,
`tuna-ci-26-04` and `tuna-ci-bihar` remain suspended. The tuner's `SETS` list
includes only the three `tuna-ci-*` runner sets and does not include
`tuna-iso-gpu`. When each remaining release is adopted, Flux resets
`maxRunners` to the value in `runner-sets.yaml`: remove that field or stop
tuning that set first.
