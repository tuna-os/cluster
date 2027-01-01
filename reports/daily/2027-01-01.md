# Cluster report

Generated 2027-01-01T14:37:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

Collectors that failed this run (their sections may be missing): `cache` (HTTPError: HTTP Error 400: Bad Request)

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 82% full | [tuna-os/cluster#343](https://github.com/tuna-os/cluster/issues/343) | [Nodes](#nodes) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-31T14:37:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 45 | 0.1 | 0.2 | 1.6 |
| last 24 h | 921 | 0.1 | 0.1 | 2.9 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-31T14:37:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 1 | 0.0/0.0/0.0 | 37 | 0.0/0.0/0.4 |
| tuna-os/gtk-office-suite | 0 | 21 | 2.4/4.5/4.8 | 392 | 0.0/0.2/4.8 |
| tuna-os/installer | 0 | 0 | - | 46 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 9 | 0.0/0.0/0.0 | 147 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 2 | 0.0/0.0/0.0 | 59 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 380 | 96 | 4 | 0 | 4 | 0.1/0.1 |
| tuna-os/tunaOS | 145 | 100 | 0 | 0 | 1 | 0.1/0.1 |
| tuna-os/tunaos-packages | 59 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 46 | 93 | 7 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 37 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

| namespace | reason | pods | oldest min |
|---|---|---|---|
| hive-lite | scheduled, starting | 1 | 0 |
| pac-tuna-os | scheduled, starting | 1 | 20 |

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 3.9 (16%) | 16% | 35% (90 min) | 62.6 | 10.0 (16%) | 16.6 (27%) |
| karnataka | 28.0 | 9.1 (33%) | 51% | 39% (90 min) | 111.0 | 34.6 (31%) | 74.7 (67%) |

CPU requests by namespace (cores): bihar: `hive-lite` 2.8, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1, `pac-tuna-os` 0.1; karnataka: `tuna-ci` 6.0, `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 6 | 24 | 25 |
| hive-lite/hive-lite | requests.cpu | 2750m | 8 | 34 |
| hive-lite/hive-lite | requests.memory | 5.2 GiB | 16.0 GiB | 33 |
| pac-tuna-os/pac-tuna-os | pods | 2 | 60 | 3 |
| pac-tuna-os/pac-tuna-os | requests.cpu | 150m | 44 | 0 |
| pac-tuna-os/pac-tuna-os | requests.memory | 0.2 GiB | 96.0 GiB | 0 |
| tuna-ci/runner-ceiling | pods | 3 | 14 | 21 |
| tuna-ci/runner-ceiling | requests.cpu | 6 | 28 | 21 |
| tuna-ci/runner-ceiling | requests.memory | 20.0 GiB | 82.0 GiB | 24 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 751.0 | 915.8 | 82 | 22 |
| tuna-ci/tuna-iso-gpu-runner-xr7mz-containers-root | karnataka | 751.1 | 915.8 | 82 | 22 |
| tuna-ci/tuna-iso-gpu-runner-xr7mz-containers-runner | karnataka | 751.1 | 915.8 | 82 | 22 |
| tuna-ci/tuna-iso-gpu-runner-xr7mz-work | karnataka | 751.1 | 915.8 | 82 | 22 |
| build-cache/sccache | bihar | 1072.6 | 1903.7 | 56 | 0 |
| registry-cache/zot-build-cache | bihar | 1072.8 | 1903.7 | 56 | 0 |
| registry-cache/zot-data | bihar | 1072.4 | 1903.7 | 56 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 419.0 | 1861.9 | 23 | 1 |
| hive-lite/reef-data-bihar | bihar | 419.0 | 1861.9 | 23 | 1 |

## Pods

None.

## Flux

13 Ready, 0 not Ready, 1 suspended (private-repository objects not counted).

## k3s restarts

k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.

| node | starts 24 h | last start | bad conditions |
|---|---|---|---|
| bihar | 0 | - | - |
| karnataka | 0 | - | - |

## Host

karnataka, from `headroom.log` at 2027-01-01T14:30:16Z.

| metric | value |
|---|---|
| disk_containerd_gib | 63.6 |
| disk_du_measured_at | 2027-01-01T12:24:30Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 0.0 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 174.4 |
| disk_other_2_gib | 170.1 |
| disk_other_3_gib | 95.4 |
| disk_other_4_gib | 89.6 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 601.4 |
| disk_pool_gib | 62.6 |
| disk_used_gib | 733.6 |
| mem_available_gib | 42.5 |
| node_bihar | cpu 48%, mem 18% |
| node_karnataka | cpu 32%, mem 59% |
| psi_io_some_avg10 | 5.52 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 63 |
| var_free_gib | 221 |
| warnings | swap>=80%, /tmp>=60% |

## PaC cache pruner

Each node's newest `pac-cache-pruner` pod and the summary lines of its log.

`karnataka`: pod created 2027-01-01T14:17:00Z, phase Pending, pruner: ContainerCreating.

```text
(log not available: HTTP Error 400: Bad Request)
```

`bihar`: pod created 2027-01-01T13:47:00Z, phase Succeeded, pruner: Completed.

```text
gtk-office-suite-cache: 9249860 KiB used, cap 40 GiB, max age 7 d
gtk-office-suite-cache: in use by gtk-office-suite-test-52j4s-test-pod, skipped
total delete failures: 0
total unmet caps: 0
```

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2027-01-01T14:01:05Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tunaOS | hosted-ubuntu 31727.4, self:runs-on=51796566060/runner=kvm-amd64 6469.3, hosted-ubuntu-arm 1589.8 | 73916 | 5001 | 0.1/1.6 | 8 | 89/4/0 | 0 | 1020 | 119.9/4.1 | 1.1 | 0.1/0.1 | 0.3/0.4 | 99/0/0/1 | 1020 | GitHub | job-min/d PaC 163, GitHub 34366, either 7953 |
| tuna-desktop | hosted-ubuntu 38148.2 | 39284 | 5271 | 0.1/2.6 | 13 | 83/15/0 | 0 | - | -/- | - | -/- | -/- | - | 200 | GitHub | job-min/d PaC 100, GitHub 36624, either 1423 |
| installer | hosted-ubuntu 22247.5, hosted-ubuntu-arm 690.0, self:tuna-iso-gpu 1.7 | 36971 | 9705 | 0.1/10.8 | 12 | 97/2/0 | 0 | 267 | 0.6/0.6 | 0.0 | 0.1/0.1 | 0.2/0.2 | 98/1/0/0 | 100 | split | job-min/d PaC 1381, GitHub 6162, either 15395 |
| gtk-office-suite | hosted-ubuntu 14527.9, hosted-ubuntu-arm 242.0 | 15293 | 3177 | 0.0/0.2 | 0 | 91/2/0 | 0 | 1533 | 1131.7/452.0 | 6.6 | 0.1/0.1 | 0.6/4.0 | 95/4/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 9406, either 5362 |
| escape-hatch | hosted-ubuntu 7554.7, hosted-windows 975.6, hosted-macos 867.3 | 13294 | 2795 | 0.1/4.4 | 6 | 94/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 18, GitHub 8502, either 1236 |
| ohio | hosted-ubuntu 4927.7, hosted-ubuntu-arm 688.5 | 5830 | 629 | 0.1/0.5 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 5248, either 367 |
| tunaos-packages | hosted-ubuntu 2576.3, hosted-ubuntu-arm 1241.8, self:runs-on=52440329886/runner=chain-amd64 135.1 | 4759 | 1156 | 0.1/0.7 | 3 | 94/3/0 | 0 | 238 | 1.2/1.5 | 0.0 | 0.1/0.1 | 0.2/0.4 | 99/1/0/0 | 10 | split | job-min/d PaC 1, GitHub 1165, either 3029 |
| compass | hosted-ubuntu 3531.2, hosted-ubuntu-arm 163.0 | 4010 | 819 | 0.0/1.4 | 0 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 504, either 3189 |
| [private] | hosted-ubuntu 2508.8, hosted-macos 5.2, hosted-ubuntu-arm 4.6 | 2610 | 559 | 0.1/0.3 | 33 | 98/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 5, GitHub 2497, either 15 |
| fisherman | hosted-ubuntu 1633.7, hosted-ubuntu-arm 22.0 | 1980 | 305 | 0.1/3.9 | 14 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1623, either 32 |
| spindle | hosted-ubuntu 1512.4, hosted-ubuntu-arm 0.7 | 1850 | 489 | 0.1/0.8 | 13 | 92/2/0 | 0 | - | -/- | - | -/- | -/- | - | 250 | split | job-min/d PaC 94, GitHub 8, either 1409 |
| tromso | hosted-ubuntu 1340.9, hosted-ubuntu-arm 109.0, self:runs-on=52558417555/runner=bst-amd64 11.3 | 1588 | 152 | 0.1/0.8 | 29 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1488, either 22 |
| bootables | hosted-ubuntu 991.3 | 1156 | 104 | 0.2/7.6 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 197, either 794 |
| hive-lite | hosted-ubuntu 872.2 | 909 | 123 | 0.1/1.8 | 31 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 872 |
| bootc-vdi | hosted-ubuntu 659.2, hosted-ubuntu-arm 2.1 | 684 | 57 | 0.1/0.9 | 0 | 62/25/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 657, either 4 |
| athens | hosted-ubuntu 528.6 | 550 | 81 | 0.1/0.3 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 528, either 0 |
| iso-builder | hosted-ubuntu 245.9, self:tuna-iso-gpu 110.7, hosted-windows 16.2 | 451 | 112 | 0.1/1.3 | 19 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 371, either 6 |
| tuta-unofficial-sdk | hosted-ubuntu 322.1 | 330 | 30 | 0.1/0.3 | 0 | 100/0/0 | 8 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 320, either 1 |
| tuna-auth | hosted-ubuntu 293.7 | 310 | 75 | 0.0/0.6 | 10 | 92/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 78, either 214 |
| remora | hosted-ubuntu 246.3 | 266 | 74 | 0.1/0.6 | 14 | 98/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 241, either 4 |
| docs | hosted-ubuntu 91.1, hosted-macos 11.3 | 262 | 210 | 0.1/1.9 | 7 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 2, GitHub 51, either 48 |
| tacklebox | hosted-ubuntu 204.1, hosted-ubuntu-arm 0.7, hosted-macos 0.2 | 220 | 66 | 0.1/0.9 | 22 | 93/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 161, either 43 |
| brussels | hosted-ubuntu 94.2, self:runs-on=52416711297/runner=bst-amd64/image=ubuntu26-full-x64 3.7, self:runs-on=53042865838/runner=bst-amd64/image=ubuntu26-full-x64 3.6 | 204 | 63 | 0.1/5.8 | 16 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 108, either 10 |
| ci | hosted-ubuntu 141.0, self:runs-on=51900817509/runner=konflux-amd64 20.0, self:runs-on=51924081270/runner=konflux-amd64 8.6 | 197 | 25 | 0.1/0.3 | 0 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 60, either 133 |
| bst-image-template | hosted-ubuntu 166.4 | 175 | 39 | 0.1/0.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 165, either 0 |
| bluefin-cli | hosted-ubuntu 94.7, hosted-windows 24.6, hosted-macos 10.2 | 169 | 143 | 0.1/0.4 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 120, either 9 |
| tuna-remote | hosted-ubuntu 157.9 | 168 | 48 | 0.1/0.3 | 0 | 82/18/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 124, either 33 |
| blueshell | hosted-ubuntu 137.4, hosted-ubuntu-arm 17.8 | 165 | 33 | 0.1/0.7 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 53, either 101 |
| mandelbrot | hosted-ubuntu 130.1 | 148 | 22 | 0.1/2.9 | 13 | 81/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 109, either 20 |
| tuna-system | hosted-ubuntu 92.7, hosted-ubuntu-arm 11.1 | 120 | 86 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 103, either 0 |
| tuna-mail | hosted-ubuntu 88.7 | 101 | 16 | 0.1/2.3 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 88 |
| proton-unofficial-sdk | hosted-ubuntu 30.2, hosted-ubuntu-arm 16.3 | 82 | 30 | 0.1/4.9 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 46 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| gnome-extensions-store | hosted-ubuntu 59.8, hosted-ubuntu-arm 4.4 | 73 | 42 | 0.1/0.3 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 37, either 26 |
| Tavern | hosted-ubuntu 35.0 | 56 | 43 | 0.1/1.9 | 10 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 26, either 8 |
| bst-ci | hosted-ubuntu 44.5 | 51 | 28 | 0.0/0.1 | 21 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 42, either 1 |
| homebrew-tap | hosted-ubuntu 35.6 | 44 | 47 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 32, either 3 |
| quickcast | hosted-ubuntu 27.7 | 43 | 17 | 0.1/3.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 27 |
| .github | hosted-ubuntu 14.3 | 42 | 104 | 0.1/0.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 14 |
| ccleft | hosted-ubuntu 14.3 | 24 | 24 | 0.1/1.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 14 |
