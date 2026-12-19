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
the next run reads them (the ConfigMap is mounted, no rebuild).

| Signal (fingerprint prefix) | Fires when | Issue goes to |
|---|---|---|
| `pac-queue/<ns>` | TaskRun creation-to-first-step p90 over the last 60 min > 10 min (5+ samples; TaskRuns still waiting count with their wait so far) | tuna-os/cluster |
| `pac-pending/<ns>/<reason>` | a PaC pod unschedulable > 10 min; reason from the scheduler message: `insufficient-cpu`, `insufficient-memory`, `pvc-node-pin`, `pvc-missing`, `taint`, `node-selector`, combined with `+` | tuna-os/cluster |
| `quota/<ns>/<name>` | a ResourceQuota resource >= 95% used (pac-tuna-os, hive-lite, tuna-ci); counts TaskRuns refused with ExceededResourceQuota | tuna-os/cluster |
| `node-cpu/<node>` | CPU requested > 90% of allocatable and used < 50% (mean over 90 min): over-reservation | tuna-os/cluster |
| `pac-red/<org>/<repo>/<pipeline>` | the last 5 completed PR runs of a PaC pipeline all Failed or timed out (Cancelled not counted), across 3+ distinct PRs. Body has the failing task, step and matching log lines | the app repo |
| `pac-push-red/<org>/<repo>/<pipeline>/<branch>` | the last 2 push runs on the default branch failed | the app repo |
| `pod-stuck/<ns>/<workload>/<container>/<reason>` | CrashLoopBackOff (3+ restarts), ImagePullBackOff, ErrImagePull, CreateContainerConfigError, InvalidImageName, pod older than 15 min | tuna-os/cluster; PaC pods: the app repo |
| `oom/<ns>/<workload>/<container>` | an OOMKilled termination in the last 60 min | as above |
| `restarts/<ns>/<workload>/<container>` | > 5 restarts in about an hour (kube-system excluded) | as above |
| `flux/<kind>/<ns>/<name>` | a Kustomization, HelmRelease or source not Ready for 15 min (suspended ones skipped) | tuna-os/cluster |
| `pvc/<ns>/<name>` | a PVC >= 85% full, bytes or inodes (kubelet stats/summary) | tuna-os/cluster |
| `node-restart/<node>` | 2+ kubelet `Starting` events (one per k3s start) in 24 h | tuna-os/cluster |
| `node-condition/<node>/<type>` | Ready not True, or Memory/Disk/PID pressure | tuna-os/cluster |

Workloads are named by their owner (`deployment/dex`,
`pipeline/<repo>/<pipeline>/<task>`), not by pod, so a fingerprint survives
pod churn.

Not visible from a pod, so not checked: the host journal (why k3s
restarted), host disk outside PVCs, containerd's image store.

## Issues

- One open issue per fingerprint, found by the marker
  `<!-- cluster-observer fingerprint: ... -->` in its body. Never duplicated:
  if a repository's issues cannot be listed, the run writes nothing there.
- A fresh finding refreshes the issue body (quietly: an edit, not a comment)
  when its evidence changed.
- Labels on creation: `cluster-observer`, `stage/010-actionable`,
  `hive-lite/actionable`. hive-lite moves the stage label after that; the
  observer never touches labels again.
- The signal clear for 2 consecutive runs closes the issue with a comment. A
  collector that errored does not count as clear.
- A signal that returns after its issue closed gets a new issue that links the
  old one.
- At most 5 new issues per run, broken checks and stuck workloads first.

Public repository, public issues: only namespaces in `public_namespaces` /
`public_namespace_prefixes` are reported. Everything else (personal services)
is counted in the job log and never filed. Flux objects sourced from the
private `home-cluster` repository are skipped. Log lines are redacted (tokens,
keys, email addresses, credentials in URLs).

## Permissions

`rbac.yaml`: get/list/watch on pods, nodes, events, quotas, PVCs, namespaces,
Tekton runs and Flux objects; metrics.k8s.io; `pods/log` in `pac-tuna-os`
only; `nodes/proxy` get (kubelet stats for PVC usage; its own ClusterRole,
because nodes/proxy reaches every kubelet endpoint: delete that role and
binding to drop the PVC check); create/update of its own state ConfigMap
`cluster-observer-state`. No Secret access.

## GitHub token (a person creates it)

The observer writes issues with a token in the Secret `cluster-observer/github`,
key `token`. Without it every run is a dry run that only logs.

1. GitHub, Settings, Developer settings, Fine-grained tokens, Generate:
   - Resource owner: `tuna-os`
   - Repository access: All repositories (CI findings go to the app repo whose
     check is red), or select `cluster` plus every repo with a `.tekton/`
     PaC pipeline
   - Repository permissions: **Issues: Read and write** (also covers labels).
     Metadata: Read is added automatically. Nothing else.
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
`config.json` (PR), or delete the Secret.

## Build and roll out

The image holds only `src/observer.py` (standard library) on python:3.12-slim.
It is tagged with the script's hash and lives only in karnataka's containerd:

```sh
cd infrastructure/cluster-observer/src
python3 -m unittest discover -s .           # tests
TAG=$(sha256sum observer.py | cut -c1-12)
podman build -t localhost/cluster-observer:$TAG -f Containerfile .
podman save localhost/cluster-observer:$TAG | sudo k3s ctr images import -   # on karnataka
```

Then set the tag in `cronjob.yaml` in the same PR as the code change. A
change to `config.json` alone needs no rebuild.

## Run it by hand

```sh
# from a workstation with kubectl: findings and issue bodies, nothing written
python3 src/observer.py --dry-run --state-file /tmp/observer-state.json
python3 src/observer.py --dry-run --no-github --json      # findings only, offline

# in the cluster, now
kubectl -n cluster-observer create job --from=cronjob/cluster-observer observe-now
kubectl -n cluster-observer logs -f job/observe-now
```
