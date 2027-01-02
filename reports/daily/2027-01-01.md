# Cluster report

Generated 2027-01-01T21:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

Collectors that failed this run (their sections may be missing): `cache` (HTTPError: HTTP Error 404: Not Found)

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-31T21:19:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 32 | 0.1 | 0.1 | 0.2 |
| last 24 h | 942 | 0.1 | 0.1 | 2.9 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-31T21:19:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 39 | 0.0/0.0/0.4 |
| tuna-os/gtk-office-suite | 0 | 15 | 0.0/0.0/1.1 | 442 | 0.0/0.2/4.8 |
| tuna-os/installer | 0 | 0 | - | 32 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 8 | 0.0/0.0/0.0 | 149 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 2 | 0.0/0.0/0.0 | 40 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 428 | 95 | 5 | 0 | 4 | 0.1/0.1 |
| tuna-os/tunaOS | 148 | 99 | 1 | 0 | 2 | 0.1/0.1 |
| tuna-os/tunaos-packages | 40 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 39 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 32 | 94 | 6 | 0 | 1 | 0.1/0.1 |

## Pending pods

| namespace | reason | pods | oldest min |
|---|---|---|---|
| pac-tuna-os | scheduled, starting | 1 | 50 |

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 2.4 (10%) | 7% | 18% (90 min) | 62.6 | 7.1 (11%) | 6.9 (11%) |
| karnataka | 28.0 | 4.2 (15%) | 15% | 20% (90 min) | 111.0 | 16.7 (15%) | 58.1 (52%) |

CPU requests by namespace (cores): bihar: `hive-lite` 1.2, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1, `pac-tuna-os` 0.1; karnataka: `(other namespaces)` 1.5, `pac-tuna-os` 1.1, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 3 | 24 | 12 |
| hive-lite/hive-lite | requests.cpu | 1250m | 8 | 16 |
| hive-lite/hive-lite | requests.memory | 2.2 GiB | 16.0 GiB | 14 |
| pac-tuna-os/pac-tuna-os | pods | 4 | 60 | 7 |
| pac-tuna-os/pac-tuna-os | requests.cpu | 1200m | 44 | 3 |
| pac-tuna-os/pac-tuna-os | requests.memory | 2.5 GiB | 96.0 GiB | 3 |
| tuna-ci/runner-ceiling | pods | 0 | 14 | 0 |
| tuna-ci/runner-ceiling | requests.cpu | 0 | 28 | 0 |
| tuna-ci/runner-ceiling | requests.memory | 0.0 GiB | 82.0 GiB | 0 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 598.7 | 915.8 | 65 | 18 |
| build-cache/sccache | bihar | 1076.0 | 1903.7 | 57 | 0 |
| registry-cache/zot-build-cache | bihar | 1076.0 | 1903.7 | 57 | 0 |
| registry-cache/zot-data | bihar | 1076.0 | 1903.7 | 57 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 424.3 | 1861.9 | 23 | 1 |
| hive-lite/reef-data-bihar | bihar | 424.3 | 1861.9 | 23 | 1 |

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

karnataka, from `headroom.log` at 2027-01-01T21:01:29Z.

| metric | value |
|---|---|
| disk_containerd_gib | 64.4 |
| disk_du_measured_at | 2027-01-01T18:28:26Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 48.5 |
| disk_kubelet_gib | 0.2 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 170.1 |
| disk_other_2_gib | 104.5 |
| disk_other_3_gib | 95.4 |
| disk_other_4_gib | 70.6 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 505.2 |
| disk_pool_gib | 0.7 |
| disk_used_gib | 624.8 |
| mem_available_gib | 49.5 |
| node_bihar | cpu 10%, mem 11% |
| node_karnataka | cpu 12%, mem 53% |
| psi_io_some_avg10 | 0.57 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 63 |
| var_free_gib | 240 |
| warnings | swap>=80%, /tmp>=60% |

## PaC cache pruner

Each node's newest `pac-cache-pruner` pod and the summary lines of its log.

`karnataka`: pod created 2027-01-01T20:17:00Z, phase Pending, pruner: ContainerCreating.

```text
(log not available: HTTP Error 404: Not Found)
```

`bihar`: pod created 2027-01-01T20:47:00Z, phase Succeeded, pruner: Completed.

```text
gtk-office-suite-cache: 25123164 KiB used, cap 40 GiB, max age 7 d
gtk-office-suite-cache: 25123164 KiB after age prune
total delete failures: 0
total unmet caps: 0
```

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2027-01-01T20:01:51Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tunaOS | hosted-ubuntu 31546.4, hosted-ubuntu-arm 1496.9, self:runs-on=51917451899/runner=kvm-amd64 1399.1 | 39520 | 4899 | 0.1/2.8 | 8 | 91/3/0 | 0 | 1046 | 131.0/4.1 | 1.1 | 0.1/0.1 | 0.3/0.4 | 99/0/0/1 | 1020 | GitHub | job-min/d PaC 167, GitHub 27186, either 8028 |
| installer | hosted-ubuntu 22685.2, hosted-ubuntu-arm 697.0, self:tuna-iso-gpu 1.7 | 37675 | 9836 | 0.1/10.9 | 12 | 97/2/0 | 0 | 272 | 0.7/0.9 | 0.0 | 0.1/0.1 | 0.2/0.2 | 98/1/0/1 | 100 | split | job-min/d PaC 1401, GitHub 6252, either 15730 |
| tuna-desktop | hosted-ubuntu 19487.6 | 20022 | 4412 | 0.1/3.6 | 16 | 89/10/0 | 0 | - | -/- | - | -/- | -/- | - | 200 | GitHub | job-min/d PaC 95, GitHub 17918, either 1473 |
| gtk-office-suite | hosted-ubuntu 14850.4, hosted-ubuntu-arm 250.6 | 16384 | 3364 | 0.0/0.9 | 0 | 88/2/0 | 0 | 1598 | 1440.4/511.5 | 8.1 | 0.1/0.1 | 0.7/4.1 | 94/5/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 9578, either 5522 |
| escape-hatch | hosted-ubuntu 8126.3, hosted-windows 1029.3, hosted-macos 846.2 | 14560 | 2837 | 0.1/5.6 | 6 | 94/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 20, GitHub 9444, either 946 |
| ohio | hosted-ubuntu 5041.4, hosted-ubuntu-arm 688.5 | 5973 | 650 | 0.1/0.8 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 5371, either 358 |
| tunaos-packages | hosted-ubuntu 2427.8, hosted-ubuntu-arm 994.1, self:runs-on=52440329886/runner=chain-amd64 135.1 | 4456 | 1023 | 0.1/1.3 | 3 | 92/3/0 | 0 | 239 | 1.2/1.5 | 0.0 | 0.1/0.1 | 0.2/0.5 | 99/1/0/0 | 10 | split | job-min/d PaC 2, GitHub 1398, either 2406 |
| compass | hosted-ubuntu 3608.4, hosted-ubuntu-arm 156.3 | 4214 | 809 | 0.1/1.9 | 0 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 511, either 3253 |
| [private] | hosted-ubuntu 2233.1, hosted-macos 8.7, hosted-ubuntu-arm 8.5 | 2318 | 454 | 0.1/0.3 | 31 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 2236, either 9 |
| spindle | hosted-ubuntu 1598.0, hosted-ubuntu-arm 0.7 | 2025 | 499 | 0.1/1.5 | 14 | 92/2/0 | 0 | - | -/- | - | -/- | -/- | - | 250 | split | job-min/d PaC 99, GitHub 8, either 1489 |
| fisherman | hosted-ubuntu 1666.6, hosted-ubuntu-arm 22.4 | 2021 | 310 | 0.1/3.9 | 14 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1656, either 32 |
| bootables | hosted-ubuntu 1179.5 | 1372 | 118 | 0.3/7.5 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 235, either 943 |
| tromso | hosted-ubuntu 1231.4, self:runs-on=52558417555/runner=bst-amd64 11.3, self:runs-on=52597994930/runner=bst-amd64 7.1 | 1365 | 142 | 0.1/0.7 | 28 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1269, either 22 |
| hive-lite | hosted-ubuntu 916.4 | 943 | 115 | 0.1/1.4 | 31 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 916 |
| bootc-vdi | hosted-ubuntu 676.7, hosted-ubuntu-arm 5.9 | 705 | 57 | 0.1/0.9 | 0 | 62/23/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 678, either 4 |
| iso-builder | hosted-ubuntu 254.1, self:tuna-iso-gpu 114.4, hosted-windows 16.8 | 466 | 115 | 0.1/1.3 | 19 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 384, either 6 |
| tuta-unofficial-sdk | hosted-ubuntu 322.1 | 330 | 30 | 0.1/0.3 | 0 | 100/0/0 | 8 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 320, either 1 |
| athens | hosted-ubuntu 240.3 | 261 | 83 | 0.1/0.2 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 240, either 0 |
| docs | hosted-ubuntu 92.4, hosted-macos 8.6 | 257 | 208 | 0.1/2.0 | 7 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 50, either 48 |
| remora | hosted-ubuntu 233.8 | 252 | 71 | 0.1/0.6 | 14 | 99/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 228, either 5 |
| brussels | hosted-ubuntu 116.2, self:runs-on=53168200980/runner=bst-amd64/image=ubuntu26-full-x64 5.0, self:runs-on=53155800688/runner=bst-amd64/image=ubuntu26-full-x64 4.6 | 244 | 68 | 0.1/5.9 | 16 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 140, either 11 |
| tacklebox | hosted-ubuntu 189.8, hosted-ubuntu-arm 0.7, hosted-macos 0.2 | 221 | 64 | 0.1/2.4 | 21 | 93/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 150, either 40 |
| ci | hosted-ubuntu 140.9, self:runs-on=51900817509/runner=konflux-amd64 20.0, self:runs-on=51924081270/runner=konflux-amd64 8.6 | 197 | 25 | 0.1/0.3 | 0 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 60, either 132 |
| bluefin-cli | hosted-ubuntu 98.6, hosted-windows 25.6, hosted-macos 10.6 | 175 | 149 | 0.1/0.4 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 124, either 9 |
| bst-image-template | hosted-ubuntu 164.1 | 172 | 39 | 0.1/0.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 163, either 0 |
| blueshell | hosted-ubuntu 139.9, hosted-ubuntu-arm 19.1 | 169 | 34 | 0.1/0.7 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 57, either 101 |
| tuna-remote | hosted-ubuntu 157.9 | 168 | 48 | 0.1/0.3 | 0 | 82/18/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 124, either 33 |
| mandelbrot | hosted-ubuntu 130.1 | 148 | 22 | 0.1/2.9 | 13 | 81/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 109, either 20 |
| tuna-auth | hosted-ubuntu 129.3 | 139 | 20 | 0.0/0.4 | 8 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 78, either 50 |
| tuna-system | hosted-ubuntu 92.7, hosted-ubuntu-arm 11.1 | 120 | 86 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 103, either 0 |
| tuna-mail | hosted-ubuntu 88.7 | 101 | 16 | 0.1/2.6 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 88 |
| passwords | hosted-ubuntu 41.4, hosted-ubuntu-arm 15.5 | 99 | 9 | 5.2/8.4 | 0 | 79/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 56 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| proton-unofficial-sdk | hosted-ubuntu 29.0, hosted-ubuntu-arm 16.1 | 78 | 29 | 0.1/4.9 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 45 |
| gnome-extensions-store | hosted-ubuntu 60.2, hosted-ubuntu-arm 4.4 | 73 | 42 | 0.1/0.3 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 37, either 27 |
| Tavern | hosted-ubuntu 32.9 | 64 | 40 | 0.1/3.0 | 10 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 25, either 7 |
| bst-ci | hosted-ubuntu 44.5 | 51 | 28 | 0.0/0.1 | 21 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 42, either 1 |
| quickcast | hosted-ubuntu 27.7 | 44 | 17 | 0.1/3.0 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 27 |
| .github | hosted-ubuntu 14.3 | 42 | 104 | 0.1/0.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 14 |
| homebrew-tap | hosted-ubuntu 34.2 | 42 | 45 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 31, either 3 |
