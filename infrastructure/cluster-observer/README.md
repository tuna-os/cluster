# cluster-observer

The cluster's improvement loop. A CronJob reads the cluster every 30 minutes,
turns hard signals into findings, and keeps one GitHub issue per finding.
hive-lite's agents fix the cause by pull request; Flux applies the fix; the
observer sees the signal clear and closes the issue.

```
signal over threshold -> issue (stage/010-actionable, hive-lite/actionable, cluster-observer)
  -> hive-lite worker -> PR here (or in the app repo) -> merge -> Flux applies
  -> signal clear for 2 runs -> observer comments and closes the issue
```

Detection is code and thresholds, never a model: the same cluster state gives
the same findings. Agents only do the fixing.

## What it checks

Thresholds live in [`config.json`](config.json). Change them by pull request;
the next run reads them (the ConfigMap is mounted).

| Signal (fingerprint prefix) | Fires when | Issue goes to |
|---|---|---|
| `pac-queue/<ns>` | TaskRun creation-to-first-step p90 over the last 60 min > 10 min (5+ samples; TaskRuns still waiting count with their wait so far) | tuna-os/cluster |
| `pac-admission/<ns>` | PipelineRun creation-to-`status.startTime`, per repository: a repository's p90 over the last 60 min > 15 min, or any run pending > 15 min (pending runs count with their age; runs that finished without starting are left out) | tuna-os/cluster |
| `pac-pending/<ns>/<reason>` | a PaC pod unschedulable > 10 min; reason from the scheduler message: `insufficient-cpu`, `insufficient-memory`, `pvc-node-pin`, `pvc-missing`, `taint`, `node-selector`, combined with `+` | tuna-os/cluster |
| `quota/<ns>/<name>` | a ResourceQuota resource >= 95% used (pac-tuna-os, hive-lite, tuna-ci); counts TaskRuns refused with ExceededResourceQuota | tuna-os/cluster |
| `node-cpu/<node>` | CPU requested > 90% of allocatable and used < 50% (mean over 90 min): over-reservation | tuna-os/cluster |
| `pac-red/<org>/<repo>/<pipeline>` | the last 5 completed PR runs of a PaC pipeline all Failed or timed out (Cancelled not counted), across 3+ distinct PRs. Body has the failing task, step and matching log lines | the app repo |
| `pac-push-red/<org>/<repo>/<pipeline>/<branch>` | the last 2 push runs on the default branch failed | the app repo |
| `pod-stuck/<ns>/<workload>/<container>/<reason>` | CrashLoopBackOff (3+ restarts), ImagePullBackOff, ErrImagePull, CreateContainerConfigError, InvalidImageName, pod older than 15 min | tuna-os/cluster; PaC pods: the app repo |
| `oom/<ns>/<workload>/<container>` | an OOMKilled termination in the last 60 min | as above |
| `restarts/<ns>/<workload>/<container>` | > 5 restarts in about an hour (kube-system excluded) | as above |
| `flux/<kind>/<ns>/<name>` | a Kustomization, HelmRelease or source not Ready for 15 min (suspended ones skipped) | tuna-os/cluster |
| `pvc/<ns>/<name>` | a PVC >= 85% full, bytes or inodes (kubelet stats/summary). Bytes are not filed for a volume of the scratch storage class, or one the size of its node's root filesystem: it reports a shared filesystem that `disk/...` watches (while that collector is on with a threshold no higher). Such a volume stays in the report's PVC table | tuna-os/cluster |
| `disk/<node>/<root\|tuna-ci-scratch>` | the node root filesystem (kubelet `node.fs`) or the tuna-ci-scratch volume >= 80% used (`disk.used_pct`). The scratch figure is the filesystem behind PVCs of storage class `tuna-ci-scratch`, so it is only measured on a node while such a PVC is mounted there. When root is filed and the scratch volume has the same capacity as the root filesystem, they are one filesystem: only `disk/<node>/root` is filed, and its body says it covers the scratch volume. A scratch issue that is already open is then closed as a duplicate (`not_planned`), with a comment that names the root issue and says the signal has not cleared; it stays open while root has no issue yet. Both rows stay in the report, and the kill-switch check still looks at both. At >= 90% (`disk.killswitch_pct`) on a node in `disk.killswitch_nodes` the kill-switch fires, see below. karnataka's root is the shared scratch disk, where kubelet image GC only starts at 87% (see [`docs/control-plane.md`](../../docs/control-plane.md)), so use in the low 70s is expected; the alert at 80% still comes before image GC and the 90% kill-switch. A local-path PVC on karnataka, such as `default-tenant/konflux-zot-data`, reports the usage of the whole filesystem, so its figure in the PVC table is not the size of that volume | tuna-os/cluster |
| `var/karnataka` | karnataka's `/var` has less than 100 GiB free (`var.min_free_gib`), from `var_free_gib` in the [host data](#host-data-karnataka). With the ConfigMap or `headroom.log` older than `report.host_stale_minutes` (60), or no figure, the collector errors: nothing is filed and an open issue stays open | tuna-os/cluster |
| `cache/<name>` | a PaC cache volume on karnataka's `/var` (`tuna-desktop`, `gtk-office-suite`) is more than 10 GiB (`cache.margin_gib`) over its cap (`cache.caps_gib`, the same as `caps-karnataka` of the [pruner](../pac-tuna-os/cache-pruner.yaml); a test checks it; the pruner's `hive-lite-cache` line is not observed), from the sizes in the log of karnataka's newest [pruner pod](#pac-cache-pruner): each volume's last size line (`after cap prune`, else `after age prune`, else `used, cap`). A `Failed` pod counts, as the pruner exits 1 on an unmet cap. With no such pod, one created more than `cache.pod_stale_hours` (3) ago, a log that cannot be read or is cut off, or a size missing (also in a pod still running), the collector errors: an open issue stays open. A cache whose size is there is still filed | tuna-os/cluster |
| `node-restart/<node>` | 2+ kubelet `Starting` events (one per k3s start) in 24 h. Starts more than 5 minutes older than the Node object are not counted: a node that left and joined again under the same name, such as the AWS spot machine `aws-utah`, has not restarted | tuna-os/cluster |
| `node-condition/<node>/<type>` | Ready not True, or Memory/Disk/PID pressure | tuna-os/cluster |

Workloads are named by their owner (`deployment/dex`,
`pipeline/<repo>/<pipeline>/<task>`), not by pod, so a fingerprint survives
pod churn.

Not visible from a pod, so not checked: the host journal (why k3s
restarted), host disk beyond the root filesystem, the scratch volume and the
free space of karnataka's `/var` and the sizes of its directories (from the host data), containerd's image store.
On karnataka `node.fs` is the scratch disk, because `/var/lib/kubelet` is bind-mounted from it: the
`root` finding and the kill-switch do **not** cover karnataka's `/var`; `var/karnataka` does (alert only).

## Issues

- One open issue per fingerprint, found by the marker
  `<!-- cluster-observer fingerprint: ... -->` in its body. Never duplicated:
  if a repository's issues cannot be listed, the run writes nothing there.
- Every body starts with a link to the finding's section of the cluster
  report (`reports/latest.md#<section>`, below), so the worker that picks
  the issue up reads the surrounding numbers first.
- A fresh finding refreshes the issue body (quietly: an edit, not a comment)
  when its evidence changed.
- Labels on creation: `cluster-observer`, `stage/010-actionable`,
  `hive-lite/actionable`. hive-lite moves the stage label after that; the
  observer never touches labels again.
- The signal clear for 2 consecutive runs closes the issue with a comment. A
  collector that errored does not count as clear.
- A signal that still fires but is covered by another finding (a scratch
  volume on the root filesystem, see `disk/...` above) is not clear: its open
  issue is closed as a duplicate, not as fixed.
- A signal that returns after its issue closed gets a new issue that links the
  old one.
- At most 5 new issues per run, broken checks and stuck workloads first.

Public repository, public issues: only namespaces in `public_namespaces` /
`public_namespace_prefixes` are reported. Everything else (personal services)
is counted in the job log and never filed. Flux objects sourced from the
private `home-cluster` repository are skipped. Log lines are redacted (tokens,
keys, email addresses, credentials in URLs).

## Successful-run comments

PaC shows log lines only for failed checks, so the check summary of a
successful run cannot carry them. For successful `gtk-office-suite-test` runs
the observer instead keeps one comment on the pull request
(tuna-os/gtk-office-suite#3295) with the run name, head SHA, and the disk I/O,
target slot (or all-slots-busy), unchanged-paths and `written by <phase>: N MB`
lines. It uses the observer's token; the PipelineRun gets none. The run
executes pull request code, so only whole lines of the exact expected shape are
used and no free log text is copied, apart from the phase name (at most 40
letters, digits, spaces and `_.+()-`; at most 20 phases). The values are still
what the log says, so code in the run can print false ones: read them as
diagnostics, not as evidence. The first 2 MiB and the last 200 lines of the log
are searched.

A run is reported once, up to 30 minutes after it ends. One that is pruned
(`max-keep-runs`) or replaced by a newer run before then is not reported.
Settings are under `"run_comment"` in `config.json`; delete the key to turn it
off. A dry run writes no comment.

## Disk kill-switch (ci#60 step 6)

At or above `disk.killswitch_pct` (90) on the root or tuna-ci-scratch
filesystem of a node in `disk.killswitch_nodes` (karnataka), the observer opens
a pull request from branch `cluster-observer/disk-killswitch` that sets
`maxRunners: 0` on every scale set in
`infrastructure/arc-runners/runner-sets.yaml` (a text edit of the
`maxRunners:` lines, nothing else), and squash-merges it once cluster-validate
passes. It refuses to merge if the PR touches any other path or changes any
other line. Flux applies the result; the observer patches nothing live and has
no RBAC for it. It opens nothing while that PR is open, nor while every
`maxRunners` on `main` is already 0. The `disk/...` issue says the kill-switch
fired.

**Runners are not restored automatically.** Recovery is a human or agent
pull request that reverts the kill-switch PR, after the disk has been
cleaned. If the disk is still at 90% the observer will fire again.

Turn it off: `disk.killswitch_enabled: false`, or remove
`disk.killswitch_pct`; the observer then behaves as an alert only.

## Permissions

`rbac.yaml`: get/list/watch on pods, nodes, events, quotas, PVCs, namespaces,
Tekton runs and Flux objects; metrics.k8s.io; `pods/log` in `pac-tuna-os`
only; `nodes/proxy` get (kubelet stats for PVC usage; its own ClusterRole,
because nodes/proxy reaches every kubelet endpoint: delete that role and
binding to drop the PVC check); create/update of its own state ConfigMap
`cluster-observer-state` and its report ConfigMap `cluster-observer-report`
(a namespaced Role, its own namespace only). No Secret access, no hostPath,
not privileged.

## Cluster report (`reports/` in tuna-os/cluster)

Every run renders one report: the open findings with links to their issues,
then the numbers behind them. It is what a hive-lite worker reads first;
every issue body links to its section of `reports/latest.md`.

| Section (anchor) | Content | Source |
|---|---|---|
| Open findings (`#open-findings`) | every public finding, its issue, its section | this run |
| PaC queue (`#pac-queue`) | TaskRun queue p50/p90/max, last 1 h and 24 h, waiting now | TaskRuns; 24 h kept in state |
| PaC admission (`#pac-admission`) | per repo: PipelineRun admission wait p50/p90/max, last 1 h and 24 h, pending now | PipelineRuns; 24 h kept in state |
| PaC runs (`#pac-runs`) | per repo: runs, ok/failed/timeout %, cancelled, queue p50/p90, last 24 h | PipelineRuns; kept in state |
| Pending pods (`#pending-pods`) | Pending pods per namespace and scheduler reason, oldest | pods |
| Nodes (`#nodes`) | CPU and memory: allocatable, requested, used; CPU requests by namespace | pods, metrics API |
| Quota (`#quota`) | ResourceQuota use in public namespaces | quotas |
| PVCs (`#pvcs`) | PVC bytes and inodes used | kubelet stats/summary |
| Pods (`#pods`) | containers crash-looping or stuck, OOMKilled in 24 h, restarted in the last hour | pods |
| Flux (`#flux`) | Ready / not Ready / suspended, and the not-Ready ones | Flux objects |
| k3s restarts (`#k3s-restarts`) | k3s starts per node in 24 h, bad node conditions | kubelet events; kept in state |
| Host (`#host`) | karnataka memory (and what holds it), swap, PSI, /tmp, /var | host data ConfigMap |
| PaC cache pruner (`#cache-pruner`) | each node's newest pruner pod and the summary lines of its log (see [below](#pac-cache-pruner)) | pods, pod logs |
| CI cost (`#ci-cost`) | per-repo GitHub-vs-cluster CI cost table | host data ConfigMap |

Where it goes:

- Always: the job log (between `---- reports/latest.md ----` and
  `---- end of report ----`), and the ConfigMap `cluster-observer-report`
  (`latest.md`, `latest.json`):
  `kubectl -n cluster-observer get cm cluster-observer-report -o jsonpath='{.data.latest\.md}'`
- With the token: `reports/latest.md`, `reports/latest.json` and
  `reports/daily/<UTC date>.md` on `main`. The observer rebuilds branch
  `cluster-observer/report` from `main` with one commit that touches only
  `reports/**`, opens or refreshes its one PR, waits up to 5 minutes for
  cluster-validate, and squash-merges it. A PR still pending is merged by a
  later run. Daily files older than 14 days are deleted in the same commit.
- How often: at most every 6 hours, sooner when the set of open findings
  changes, and never when nothing but timestamps changed (fields ending in
  `_at` are ignored when comparing with the last published report).

Scope: the same `public_namespaces` / `public_namespace_prefixes` as issues.
Personal namespaces are left out by every section, Flux objects from the
private repository are not counted, and before anything leaves the cluster
the whole report is scrubbed: secrets and e-mail addresses are redacted and
the name of every non-public namespace is replaced by `[private]` wherever it
appears. If the namespace list cannot be read, nothing is published.

Settings are under `"report"` in `config.json` (`min_hours`,
`daily_keep_days`, `merge_wait_seconds`, the check name and app id).

### PaC cache pruner

The `cache-pruner` collector adds the section **PaC cache pruner**
(`cache_pruner` in `latest.json`). It files no finding and no issue (the
`cache` collector reads karnataka's log itself for its `cache/<name>`
findings). For
karnataka and bihar it takes the newest pod in `pac-tuna-os` owned by a
`pac-cache-pruner-<node>-...` Job of the
[pruner](../pac-tuna-os/cache-pruner.yaml) and shows its creation time, phase
and each container's waiting or terminated reason, so a pod stuck in
`ContainerCreating` (a missing hostPath) shows. A node without such a pod is
listed as having none.

From the pod's log it copies only the per-volume summaries (`KiB used, cap`,
`KiB after age prune`, `KiB after cap prune`, `remains over cap`, `in use by`,
`in use, stopped`, `slots-locked`, `cannot list pods, nothing deleted`,
`not mounted`) and the two `total` lines, at most 40 per node. Slots `locked by
a run` become a count per volume. No file path is copied. A log that cannot be
read is noted in that node's row.

### Host data (karnataka)

Memory, swap, PSI and /var free (`headroom.log`) and the CI cost table
(`ci-cost.md`, hourly) exist only on karnataka. `host/report-host.py` packs
the latest of each into the ConfigMap `cluster-observer/cluster-observer-host`
(key `host.json`) every 15 minutes; the CronJob mounts it read-only (optional:
without it the report says so). The observer gets no RBAC for it and no
hostPath.

The same table shows what uses karnataka's `/var` (the `var/karnataka` signal,
`var_*_gib` and `cache_*_gib`, below) and its scratch disk (the "root" and
`tuna-ci-scratch` disk signals): the `disk_*_gib` rows. The root system unit
`cluster-observer-du` runs `du` every 6 h over a fixed list of directories
(`DU_DIRS` in `report-host.py`; read-only, in `user.slice` so that it is
throttled when etcd's I/O latency target is missed) and writes
`/run/cluster-observer-du.txt`. `disk_pool_gib` is the ARC `tuna-ci-scratch`
runner pool, `/var/lib/tuna-ci-scratch/pool`, as one total (no slot names).
`disk_gufo_models_gib` is the gufo Deployment's hostPath model cache
(`apps/gufo/gufo.yaml`).
`disk_other_gib` is the rest of the disk.
`cache_tuna_desktop_gib` and `cache_gtk_office_suite_gib` are the PaC cache
volumes `/var/lib/tuna-ci-cache/{tuna-desktop,gtk-office-suite}`. They are on
`/var`, not on the scratch disk, so the same unit measures them with a separate
`du` that follows the symlink, and they are not part of `disk_other_gib`.
`var_tunaos_ci_cache_gib`, `var_hive_lite_reef_data_gib` and
`var_hive_lite_cache_gib` are the volumes this repository declares under
`/var/lib/k3s-fast` (the tunaos CI cache, and hive-lite's karnataka volumes kept
for rollback). `var_other_1_gib` to `var_other_5_gib` are the largest other
entries of `/var` (1 GiB or more, size only): each directory in `/var`,
`/var/lib` and `/var/lib/k3s-fast`, and the files directly in each of those three
as one more. They do not include the rows above or the PaC caches. The unit finds
them with one more walk, `du -x -d3 /var`, which skips other filesystems, the
scratch disk and the kubelet. Read the names on karnataka with
`sort -rn /run/cluster-observer-du.txt` (those sizes include what is under them).
`disk_other_1_gib` to `disk_other_5_gib` are the largest top-level entries of
the disk that are not in the list (1 GiB or more, not counting what the listed
directories already cover). The report is public, so it has no names: read them
on karnataka with `sort -rn /run/cluster-observer-du.txt`.
`disk_kubelet_gib` leaves out the local volumes and subPaths mounted under
`/var/lib/kubelet`: they are not kubelet data.
What holds memory is read live by `report-host.py`: `mem_shmem_gib` (shared
and tmpfs memory) and, for the fixed top-level cgroups `user`, `system`,
`machine` and `kubepods`, `cgroup_<name>_gib` (all of it, page cache included),
`_anon_gib` and `_swap_gib`. A cgroup that does not exist has no rows. The last
sample with less than 16 GiB available or memory PSI over 10 is kept in
`~/.local/state/hive-lite/memory-high.json` and shown as `high_mem_*`; check
`high_mem_measured_at`, as it stays until the next such sample. The script runs
every 15 minutes, so a shorter spike can be missed.

Why k3s restarted is in the `k3s_*` rows. The root system unit
`cluster-observer-k3s` runs every 15 minutes and keeps, from the journal of all
boots, systemd's messages about `k3s.service` (24 h) and the kernel's OOM kills
in `/run/cluster-observer-k3s.txt`. For the latest 5 starts, `1` the newest:

| Row `k3s_start_<n>_…` | Value |
|---|---|
| `at` | when k3s was started |
| `prev_result` | how the run before ended: `stopped` (a stop was requested: `systemctl stop` or `restart`, or a host shutdown; a failure that systemd logged for that run is shown instead), `success` (k3s ended cleanly with no stop requested: it exited 0 by itself, or for example got SIGTERM from `kill`), `exit-code`, `signal`, `oom-kill`, `timeout`, `watchdog`, `core-dump`, `other` or `unknown` (the journal does not say, for example after a power loss) |
| `prev_status`, `prev_signal` | its exit status or signal number, when systemd logged one |
| `prev_stop_requested` | `yes` when systemd logged a stop request since the previous start, also when `prev_result` is a failure (for example k3s hit the stop timeout during `systemctl restart`). No row when none was collected |
| `host_booted` | `yes`, `no`, or `unknown` (nothing about k3s was collected before this start): the host booted since the previous start |
| `oom_before` | what the kernel OOM-killed in the 15 minutes before the start, by cgroup: `none`, `k3s`, `kubepods` or `other` |

`k3s_collected_at` is when the unit last ran. `k3s_data` is `missing` or `stale`
(older than 45 minutes) instead of the start rows: that says nothing about
restarts or OOM kills. A fresh `k3s_collected_at` with no start rows means no
start in 24 h. After the host was down for hours, the lines about the run before
can be older than 24 h while the start is not: `prev_result` and `host_booted`
are then `unknown`, or partial. A journal that is not persistent does not reach across boots.
No log text leaves the host; read the same entries on karnataka with:

```sh
sudo journalctl --since=-24h _PID=1 UNIT=k3s.service
sudo journalctl --since=-25h _TRANSPORT=kernel | grep -iE 'oom|out of memory'
```

The rows show up only while `headroom.log` is there. Install or update, as james
on karnataka. A change to the script or a root unit, such as a new row, shows
up only after this reinstall:

```sh
install -m 0755 host/report-host.py ~/.local/share/hive-lite/cluster-observer-host.py
install -m 0644 host/cluster-observer-host.{service,timer} ~/.config/systemd/user/
systemctl --user daemon-reload && systemctl --user enable --now cluster-observer-host.timer
sudo install -m 0644 host/cluster-observer-du.{service,timer} /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now cluster-observer-du.timer
sudo systemctl start cluster-observer-du.service   # first measurement now
sudo install -m 0644 host/cluster-observer-k3s.{service,timer} /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now cluster-observer-k3s.timer
sudo systemctl start cluster-observer-k3s.service  # first collection now
python3 host/report-host.py --print     # what would be sent
```

The ConfigMap is not in git: Flux neither manages nor prunes it.

## GitHub token (a person creates it)

The observer writes issues, successful-run comments and the `reports/` pull
request with one token, in the Secret `cluster-observer/github`, key `token`.
Without it every run is a dry run: it logs the findings and the report and
writes the report ConfigMap, nothing on GitHub.

1. GitHub, Settings, Developer settings, Fine-grained tokens, Generate:
   - Resource owner: `tuna-os`
   - Repository access: All repositories (CI findings go to the app repo whose
     check is red), or select `cluster` plus every repo with a `.tekton/`
     PaC pipeline
   - Repository permissions, exactly these:

     | Permission | Access | Used for |
     |---|---|---|
     | Issues | Read and write | file, refresh and close finding issues; labels; successful-run comments |
     | Contents | Read and write | the `cluster-observer/report` branch and its commit (reports/** only) |
     | Pull requests | Read and write | open, refresh and squash-merge the report PR |
     | Checks | Read | see that **Pipelines as Code CI / cluster-validate** passed before merging |
     | Metadata | Read | added automatically |

     Nothing else. Contents and Pull requests are only used on tuna-os/cluster.
     tuna-os/gtk-office-suite needs Issues read and write, for the
     successful-run comments. A fine-grained token applies one permission set
     to every repository it selects.
   - Expiry: the longest the org allows; note the date.
2. If the org requires approval for fine-grained tokens, approve it under
   tuna-os, Settings, Personal access tokens, Pending requests.
3. On a machine with cluster access:

   ```sh
   read -rs TOKEN   # paste, Enter
   printf %s "$TOKEN" | kubectl -n cluster-observer create secret generic github --from-file=token=/dev/stdin
   unset TOKEN
   ```

   To rotate: `kubectl -n cluster-observer delete secret github` and run step 3
   again. The Secret is never in git.

To stop filing without removing anything, set `"mode": "dry-run"` in
`config.json` (PR), or delete the Secret. To stop only the report PRs, set
`"report": {"enabled": false, ...}`.

The token's owner is a repository admin, and admins bypass the `main`
ruleset: GitHub would merge the report PR before its check ran. So the
observer checks itself, and merges only when the check run
`Pipelines as Code CI / cluster-validate` from the PaC app (id 6177391)
concluded `success` on the PR's head commit and every changed file is under
`reports/`.

## Roll out

Merge to `main`. Flux updates the ConfigMap `cluster-observer-code`, which
holds `src/observer.py` (standard library only), and the next run uses it:
there is no image to build or import. The CronJob runs it on the public
`python:3.12-slim` image, pinned by digest in `cronjob.yaml`.

Run the tests first: `python3 -m unittest discover -s src`.

## Mutation testing

`sh infrastructure/cluster-observer/mutation.sh` runs [mutmut](https://github.com/boxed/mutmut)
(`pip install 'mutmut==3.10.0'`) against `src/observer.py` with the unit tests
and takes about ten minutes. It is not part of `scripts/validate.sh` or the
required check, which stay standard library only. Configuration is in
`src/pyproject.toml` (`also_copy` brings in the files the tests read, such as
`config.json`, `cronjob.yaml` and `apps/`). The script fails when a
function has more surviving mutants than its line in
`mutation-baseline.txt` (in this directory). After adding tests,
`sh infrastructure/cluster-observer/mutation.sh --update` lowers the baseline.

It also fails when mutmut's results are empty or unreadable, or when a mutant
has no verdict (not checked, segfault, suspicious).

Coverage is partial. In `reconcile`, `render_body`, `priority`, `collector_of`,
`evidence_digest`, `redact`, `scrub`, `short`, `public` and `red_streak`, the
mutants that survive change no behavior, such as `split("/", 1)[0]` becoming
`split("/", )[0]`. In `Observer.run` they change only how a collector failure is
worded and logged.

Every collector (`c_*`) has tests for its thresholds, counts and time windows
below, at and above the limit, and for the fingerprint and repo of what it
files. So do the helpers that decide or route (`pod_request`, `pod_cpu_request`,
`pending_reason`, `pac_repo`, `repo_label`, `workload`, `_route`, `run_class`,
`_pac_runs`), and `failing_step` is tested.

The tests also pin what a finding publishes: private namespaces stay unnamed,
messages taken from pods, Flux and step logs are redacted, and the failing step
log reaches a `pac-red` issue. `qty`, which reads every quantity the quota and
CPU decisions use, is tested for each suffix.

Survivors accepted there, and kept in the baseline:

- text in an issue that does not change whether it is filed, its fingerprint or
  its repo: titles, done-when text, notes, error messages, and in the evidence
  the wording, the order of rows and the figures quoted (such as p50, the oldest
  age or a container's memory limit);
- report metrics (`self.m`) and the history kept only for them, such as the
  queue waits and `runs24`. Which namespaces they name is tested;
- code that behaves the same on the data the cluster returns, such as
  `get("status", {}) or {}` becoming `get("status") or {}`, a default for a
  field that is always set, or a default that no configured threshold can reach.

No boundary tests, and out of scope: the clients and entry points (`main`,
`do_report`, `publish_report`, `GitHub`, `Kube`, `State`), report rendering
and publishing, the run-log comment and the disk kill switch.
Some of their functions have no test at all ("without tests" in the baseline's
third column).

## Run it by hand

```sh
# from a workstation with kubectl: findings and issue bodies, nothing written
python3 src/observer.py --dry-run --state-file /tmp/observer-state.json
python3 src/observer.py --dry-run --no-github --json      # findings only, offline
# the report, rendered to files (host data from karnataka's report-host.py)
python3 host/report-host.py --print > /tmp/host.json
python3 src/observer.py --dry-run --state-file /tmp/observer-state.json --host-file /tmp/host.json --report-dir /tmp/reports

# in the cluster, now
kubectl -n cluster-observer create job --from=cronjob/cluster-observer observe-now
kubectl -n cluster-observer logs -f job/observe-now
```
