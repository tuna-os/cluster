# Cluster report

**Agents diagnosing the cluster: read [`latest.md`](latest.md) first.** It
lists the open cluster-observer findings, each linked to its issue and to
the section that holds its numbers, and then the numbers themselves. Every
cluster-observer issue links to its section here.

Written by [cluster-observer](../infrastructure/cluster-observer/) (the
CronJob in namespace `cluster-observer`), never by hand. It lands by a pull
request from branch `cluster-observer/report` that touches only `reports/**`
and is squash-merged once **Pipelines as Code CI / cluster-validate** passes:
at most every 6 hours, sooner when the set of open findings changes, never
when only timestamps changed. `reports/**` is not a guarded path. Do not
edit these files: the next report overwrites them. To change what is in
them, change `infrastructure/cluster-observer/` by pull request.

| File | What it is |
|---|---|
| [`latest.md`](latest.md) | The current report, for people and agents: findings, PaC queue p50/p90/max (1 h, 24 h), PaC runs per repo with ok/failed/timeout rates, Pending pods and why, node CPU and memory requested vs used, quota use, PVC use, crash-looping, OOMKilled and restarting containers, Flux readiness, k3s restarts, karnataka host headroom, and the per-repo CI cost table. |
| [`latest.json`](latest.json) | The same data, machine-readable (`schema: 1`). Fields ending in `_at` are timestamps. |
| `daily/YYYY-MM-DD.md` | The last report of each UTC day, kept 14 days; older files are deleted by the observer. |
| `README.md` | This file (the only one here written by a person). |

Scope: tuna-os infrastructure namespaces only (the observer's
`public_namespaces` in `config.json`). Personal services are never in the
report, and secrets, environment values, tokens and e-mail addresses are
redacted before it leaves the cluster.

The data is as of `generated_at`. For anything newer, the same report is
in the cluster, refreshed every 30 minutes:
`kubectl -n cluster-observer get cm cluster-observer-report -o jsonpath='{.data.latest\.md}'`.
