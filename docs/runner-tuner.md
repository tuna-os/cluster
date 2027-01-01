# Runner pool tuner

ARC scales each runner set between 0 and `maxRunners`. `runner-tuner` (a user
timer on karnataka, every 2 minutes, [files](runner-tuner/)) moves
`maxRunners` itself, one step at a time:

- **up** when the set is at its limit and the node is under 60% CPU and 70% memory;
- **down** at 85% CPU or memory, and on karnataka also on IO or memory pressure
  (etcd runs there) or under 100 GB free on either disk.

Bounds (floor, ceiling): `tuna-ci-24.04` 2–8, `tuna-ci-26.04` 2–4,
`tuna-ci-bihar` 2–8. The `tuna-ci` ResourceQuota still caps the total.
Lowering the limit does not kill running jobs.

`DRY_RUN=1 ~/bin/runner-tuner` prints its decision. Stop it with
`systemctl --user disable --now runner-tuner.timer`.

The runner sets' Flux layer is suspended. When it is adopted, Flux would reset
`maxRunners` to the value in `runner-sets.yaml`: remove that field or stop the
tuner first.
