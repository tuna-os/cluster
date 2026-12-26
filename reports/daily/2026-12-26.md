# Cluster report

Generated 2026-12-26T10:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-25T10:09:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 34 | 0.1 | 0.1 | 0.2 |
| last 24 h | 586 | 0.1 | 0.1 | 3.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-25T10:09:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 10 | 0.0/0.0/0.0 | 52 | 0.0/0.0/0.8 |
| tuna-os/gtk-office-suite | 0 | 6 | 0.0/0.0/0.0 | 227 | 0.0/0.0/0.6 |
| tuna-os/installer | 0 | 0 | - | 2 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 10 | 0.0/0.0/0.0 | 147 | 0.0/0.0/0.1 |
| tuna-os/tunaos-packages | 0 | 3 | 0.0/0.0/0.0 | 30 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 227 | 96 | 4 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 146 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 52 | 100 | 0 | 0 | 2 | 0.1/0.1 |
| tuna-os/tunaos-packages | 30 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 2 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 3.2 (13%) | 20% | 29% (90 min) | 62.6 | 8.3 (13%) | 3.2 (5%) |
| karnataka | 28.0 | 7.2 (26%) | 19% | 23% (90 min) | 111.0 | 30.5 (27%) | 50.1 (45%) |

CPU requests by namespace (cores): bihar: `hive-lite` 2.8, `registry-cache` 0.3, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1, `namespace-lister` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 6 | 24 | 25 |
| hive-lite/hive-lite | requests.cpu | 2750m | 8 | 34 |
| hive-lite/hive-lite | requests.memory | 5.2 GiB | 16.0 GiB | 33 |
| pac-tuna-os/pac-tuna-os | pods | 0 | 60 | 0 |
| pac-tuna-os/pac-tuna-os | requests.cpu | 0 | 44 | 0 |
| pac-tuna-os/pac-tuna-os | requests.memory | 0.0 GiB | 96.0 GiB | 0 |
| tuna-ci/runner-ceiling | pods | 0 | 14 | 0 |
| tuna-ci/runner-ceiling | requests.cpu | 0 | 28 | 0 |
| tuna-ci/runner-ceiling | requests.memory | 0.0 GiB | 82.0 GiB | 0 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 705.0 | 915.8 | 77 | 17 |
| build-cache/sccache | bihar | 831.2 | 1903.7 | 44 | 0 |
| registry-cache/zot-build-cache | bihar | 831.1 | 1903.7 | 44 | 0 |
| registry-cache/zot-data | bihar | 831.2 | 1903.7 | 44 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 425.7 | 1861.9 | 23 | 1 |
| hive-lite/reef-data-bihar | bihar | 425.7 | 1861.9 | 23 | 1 |

## Pods

None.

## Flux

11 Ready, 1 not Ready, 1 suspended (private-repository objects not counted).

| object | reason | not Ready for (min) |
|---|---|---|
| Kustomization flux-system/infra-tekton-kueue | DependencyNotReady | 0 |

## k3s restarts

k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.

| node | starts 24 h | last start | bad conditions |
|---|---|---|---|
| bihar | 0 | - | - |
| karnataka | 0 | - | - |

## Host

karnataka, from `headroom.log` at 2026-12-26T09:58:21Z.

| metric | value |
|---|---|
| disk_containerd_gib | 98.2 |
| disk_du_measured_at | 2026-12-26T08:06:20Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 30.2 |
| disk_kubelet_gib | 14.8 |
| disk_local_path_gib | 1.9 |
| disk_other_gib | 567.0 |
| disk_used_gib | 716.0 |
| mem_available_gib | 61.2 |
| node_bihar | cpu 20%, mem 7% |
| node_karnataka | cpu 25%, mem 42% |
| psi_io_some_avg10 | 0.23 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 54 |
| var_free_gib | 185 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-26T10:01:05Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 110033.4, self:tuna-ci-24.04 269.5, self:tuna-iso-gpu 4.0 | 146348 | 13192 | 0.2/5.7 | 5 | 84/10/0 | 0 | 394 | 13232.0/548.3 | 230.9 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 109059, either 1247 |
| tunaOS | hosted-ubuntu 58166.1, hosted-ubuntu-arm 1420.9, self:tuna-iso-gpu 661.4 | 115584 | 5885 | 0.2/13.2 | 5 | 93/6/0 | 0 | 1139 | 10901.9/963.7 | 65.8 | 0.1/3.6 | 0.4/12.5 | 86/7/2/5 | 1020 | GitHub | job-min/d PaC 515, GitHub 54047, either 6515 |
| gtk-office-suite | hosted-ubuntu 13883.0, hosted-ubuntu-arm 349.4 | 59778 | 2710 | 0.1/35.9 | 0 | 79/18/0 | 0 | 1312 | 10494.1/926.7 | 55.0 | 0.1/0.5 | 1.0/9.3 | 88/10/0/2 | 100 | split | job-min/d PaC 0, GitHub 7071, either 7160 |
| installer | hosted-ubuntu 2784.9, hosted-ubuntu-arm 225.3, self:tuna-iso-gpu 0.0 | 34171 | 1744 | 1.6/47.8 | 31 | 99/1/0 | 1 | 391 | 623.3/142.8 | 11.0 | 2.0/14.8 | 4.1/31.7 | 61/4/5/30 | 100 | split | job-min/d PaC 238, GitHub 1177, either 1594 |
| tunaos-packages | hosted-ubuntu 6307.8, hosted-ubuntu-arm 5067.4, self:runs-on=50964551098/runner=chain-arm64 69.7 | 22461 | 3175 | 0.1/2.2 | 3 | 88/9/0 | 0 | 265 | 79.3/129.0 | 2.1 | 0.1/0.6 | 0.6/5.3 | 85/13/1/2 | 10 | split | job-min/d PaC 6, GitHub 2421, either 9154 |
| escape-hatch | hosted-ubuntu 10448.1, hosted-windows 1930.4, hosted-ubuntu-arm 372.3 | 17435 | 3016 | 0.2/9.2 | 5 | 91/7/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 17, GitHub 12224, either 828 |
| compass | hosted-ubuntu 3692.1, hosted-ubuntu-arm 155.1 | 10635 | 782 | 0.4/33.2 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 352, either 3495 |
| spindle | hosted-ubuntu 2551.8, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 8464 | 642 | 1.8/24.4 | 13 | 94/4/0 | 0 | 51 | 94.6/56.5 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 169, GitHub 6, either 2380 |
| tromso | hosted-ubuntu 5850.6, hosted-ubuntu-arm 628.0 | 8332 | 270 | 0.5/13.5 | 27 | 86/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 6467, either 11 |
| ohio | hosted-ubuntu 1353.6, hosted-ubuntu-arm 266.2 | 4700 | 406 | 0.1/2.7 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1429, either 190 |
| brussels | hosted-ubuntu 1383.8, hosted-ubuntu-arm 128.1, self:runs-on=51039172911/runner=bst-amd64 7.8 | 4223 | 267 | 1.1/19.2 | 25 | 89/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1505, either 13; BuildStream base rebuild suspected: WRONG |
| bootables | hosted-ubuntu 3193.3 | 4137 | 258 | 0.7/10.3 | 0 | 86/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 3068 |
| [private] | hosted-ubuntu 1734.8, hosted-macos 14.0, hosted-ubuntu-arm 12.5 | 2623 | 657 | 0.2/3.2 | 23 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1702, either 58 |
| docs | hosted-ubuntu 121.7, hosted-macos 6.9 | 2553 | 321 | 0.5/30.6 | 6 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 68, either 56 |
| .github | hosted-ubuntu 22.4 | 2487 | 178 | 0.3/54.4 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 22 |
| hive-lite | hosted-ubuntu 991.3, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 2001 | 187 | 0.2/2.4 | 48 | 94/6/0 | 0 | 126 | 2939.8/16.3 | 160.4 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 735, GitHub 0, either 256 |
| remora | hosted-ubuntu 361.9 | 1961 | 131 | 5.0/43.9 | 13 | 89/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 351, either 10 |
| tuna-mail | hosted-ubuntu 800.8 | 1675 | 119 | 0.1/27.9 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 800 |
| tuna-auth | hosted-ubuntu 361.9 | 1513 | 244 | 0.3/6.8 | 13 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 311 |
| tuna-remote | hosted-ubuntu 440.4 | 1424 | 126 | 1.6/21.8 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 396, either 44 |
| tacklebox | hosted-ubuntu 290.4, hosted-ubuntu-arm 1.1, hosted-macos 1.0 | 1347 | 90 | 1.8/26.7 | 29 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 232, either 60 |
| iso-builder | hosted-ubuntu 143.1, hosted-windows 62.1, hosted-macos 21.7 | 1327 | 222 | 0.1/12.2 | 23 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 208, either 18 |
| bluefin-cli | hosted-ubuntu 127.9, hosted-windows 33.6, hosted-macos 12.3 | 980 | 195 | 0.3/8.8 | 36 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 161, either 12 |
| blueshell | hosted-ubuntu 279.4, hosted-ubuntu-arm 29.9 | 948 | 66 | 0.1/42.6 | 0 | 88/12/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 84, either 225 |
| homebrew-tap | hosted-ubuntu 50.5 | 739 | 60 | 2.2/36.2 | 0 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 47, either 3 |
| athens | hosted-ubuntu 268.1 | 708 | 60 | 5.5/17.7 | 0 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 268, either 0 |
| fisherman | hosted-ubuntu 372.1, hosted-ubuntu-arm 5.3 | 599 | 73 | 0.2/4.0 | 13 | 92/8/0 | 7 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 372, either 5 |
| bst-image-template | hosted-ubuntu 343.4 | 575 | 59 | 0.1/8.6 | 0 | 96/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 342, either 0 |
| quickcast | hosted-ubuntu 68.1 | 497 | 33 | 0.1/44.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 68 |
| bst-ci | hosted-ubuntu 45.4 | 446 | 50 | 1.4/15.9 | 25 | 87/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 41, either 3 |
| ci | hosted-ubuntu 180.1, self:runs-on=51137026052/runner=konflux-amd64 34.3, self:runs-on=51434699741/runner=konflux-amd64 34.2 | 432 | 26 | 0.3/1.9 | 0 | 85/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 390, either 25 |
| tuta-unofficial-sdk | hosted-ubuntu 174.9 | 289 | 61 | 0.1/5.0 | 0 | 97/3/0 | 8 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 171, either 3 |
| ccleft | hosted-ubuntu 21.9 | 214 | 38 | 0.1/9.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 21 |
| Tavern | hosted-ubuntu 94.7 | 214 | 131 | 0.1/1.0 | 11 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 72, either 22 |
| tuna-system | hosted-ubuntu 70.3, hosted-ubuntu-arm 7.4 | 200 | 75 | 0.1/7.4 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 74, either 2 |
| mandelbrot | hosted-ubuntu 72.1 | 143 | 13 | 1.2/12.5 | 12 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 59, either 12 |
| bootc-vdi | hosted-ubuntu 131.2 | 136 | 13 | 0.1/0.7 | 0 | 69/27/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 112, either 18 |
| proton-unofficial-sdk | hosted-ubuntu 35.4, hosted-ubuntu-arm 13.0 | 116 | 42 | 0.1/1.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 48 |
| scoop-bucket | hosted-ubuntu 2.2 | 69 | 12 | 0.2/10.3 | 0 | 75/25/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
| gnome-extensions-store | hosted-ubuntu 39.8, hosted-ubuntu-arm 4.0 | 68 | 26 | 0.1/2.8 | 0 | 98/2/0 | 6 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 28, either 15 |
