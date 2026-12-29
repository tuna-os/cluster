# Cluster report

Generated 2026-12-29T20:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-28T20:13:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 18 | 0.1 | 0.1 | 0.1 |
| last 24 h | 329 | 0.1 | 0.1 | 2.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-28T20:13:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 25 | 0.0/0.0/0.6 |
| tuna-os/gtk-office-suite | 0 | 9 | 0.0/0.0/0.0 | 120 | 0.0/0.0/0.8 |
| tuna-os/installer | 0 | 3 | 0.0/0.0/0.0 | 28 | 0.0/0.0/0.8 |
| tuna-os/tunaOS | 0 | 1 | 0.0/0.0/0.0 | 63 | 0.0/0.0/2.7 |
| tuna-os/tunaos-packages | 0 | 0 | - | 22 | 0.0/0.0/0.4 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 120 | 96 | 4 | 0 | 2 | 0.1/0.1 |
| tuna-os/tunaOS | 62 | 97 | 3 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 28 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 25 | 100 | 0 | 0 | 0 | 0.1/1.0 |
| tuna-os/tunaos-packages | 22 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 3.9 (16%) | 30% | 22% (90 min) | 62.6 | 10.1 (16%) | 6.4 (10%) |
| karnataka | 28.0 | 7.1 (25%) | 22% | 50% (90 min) | 111.0 | 30.5 (27%) | 56.2 (51%) |

CPU requests by namespace (cores): bihar: `hive-lite` 2.8, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1, `default-tenant` 0.1; karnataka: `tuna-ci` 4.0, `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1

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
| tuna-ci/runner-ceiling | pods | 1 | 14 | 7 |
| tuna-ci/runner-ceiling | requests.cpu | 4 | 28 | 14 |
| tuna-ci/runner-ceiling | requests.memory | 16.0 GiB | 82.0 GiB | 20 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 683.0 | 915.8 | 75 | 18 |
| tuna-ci/tuna-iso-gpu-runner-wzc5m-containers-root | karnataka | 683.0 | 915.8 | 75 | 18 |
| tuna-ci/tuna-iso-gpu-runner-wzc5m-containers-runner | karnataka | 683.0 | 915.8 | 75 | 18 |
| tuna-ci/tuna-iso-gpu-runner-wzc5m-work | karnataka | 683.0 | 915.8 | 75 | 18 |
| build-cache/sccache | bihar | 908.2 | 1903.7 | 48 | 0 |
| registry-cache/zot-build-cache | bihar | 908.2 | 1903.7 | 48 | 0 |
| registry-cache/zot-data | bihar | 908.4 | 1903.7 | 48 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 393.6 | 1861.9 | 21 | 1 |
| hive-lite/reef-data-bihar | bihar | 393.6 | 1861.9 | 21 | 1 |

## Pods

None.

## Flux

13 Ready, 0 not Ready, 1 suspended (private-repository objects not counted).

## k3s restarts

k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.

| node | starts 24 h | last start | bad conditions |
|---|---|---|---|
| bihar | 0 | - | - |
| karnataka | 1 | 2026-12-28T23:32:00Z | - |

## Host

karnataka, from `headroom.log` at 2026-12-29T20:01:11Z.

| metric | value |
|---|---|
| disk_containerd_gib | 61.8 |
| disk_du_measured_at | 2026-12-29T18:37:18Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 19.6 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 158.2 |
| disk_other_2_gib | 146.4 |
| disk_other_3_gib | 95.2 |
| disk_other_4_gib | 65.7 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 476.3 |
| disk_pool_gib | 58.3 |
| disk_used_gib | 621.9 |
| mem_available_gib | 54.2 |
| node_bihar | cpu 53%, mem 20% |
| node_karnataka | cpu 25%, mem 49% |
| psi_io_some_avg10 | 8.22 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 48 |
| var_free_gib | 89 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-29T19:00:05Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 76637.0, self:tuna-ci-24.04 204.9, self:tuna-iso-gpu 4.3 | 95902 | 11239 | 0.2/3.6 | 6 | 92/8/0 | 0 | 181 | 9450.0/215.0 | 469.8 | 0.9/7.8 | 16.5/32.0 | 49/38/0/13 | 200 | GitHub | job-min/d PaC 0, GitHub 75445, either 1400 |
| tunaOS | hosted-ubuntu 35180.2, self:runs-on=51600864414/runner=kvm-amd64 2723.2, hosted-ubuntu-arm 1697.3 | 65474 | 5688 | 0.1/1.4 | 4 | 93/3/0 | 0 | 919 | 198.6/402.7 | 1.9 | 0.1/0.3 | 0.3/1.1 | 96/3/0/1 | 1020 | GitHub | job-min/d PaC 77, GitHub 35209, either 8029 |
| gtk-office-suite | hosted-ubuntu 17205.7, hosted-ubuntu-arm 182.3 | 21854 | 2581 | 0.0/2.5 | 0 | 93/3/0 | 0 | 1541 | 14743.7/812.9 | 86.1 | 0.1/0.3 | 0.8/7.5 | 90/8/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 10105, either 7282 |
| escape-hatch | hosted-ubuntu 10886.2, hosted-windows 1413.3, hosted-macos 348.4 | 15385 | 2664 | 0.1/2.6 | 4 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 14, GitHub 11778, either 1115 |
| tunaos-packages | hosted-ubuntu 6324.5, hosted-ubuntu-arm 5759.5, self:runs-on=52440329886/runner=chain-amd64 135.1 | 13352 | 1033 | 0.1/1.6 | 4 | 87/10/0 | 0 | 235 | 35.4/70.1 | 1.4 | 0.1/0.3 | 0.2/5.1 | 96/3/0/1 | 10 | GitHub | job-min/d PaC 3, GitHub 9179, either 3276 |
| installer | hosted-ubuntu 2608.4, hosted-ubuntu-arm 218.4, self:tuna-iso-gpu 0.9 | 11940 | 1664 | 0.6/14.1 | 30 | 100/0/0 | 0 | 249 | 339.2/59.8 | 12.3 | 2.6/13.2 | 3.3/37.4 | 48/2/5/45 | 100 | split | job-min/d PaC 245, GitHub 1185, either 1396 |
| compass | hosted-ubuntu 4151.3, hosted-ubuntu-arm 201.6 | 6178 | 934 | 0.2/3.9 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 484, either 3868 |
| spindle | hosted-ubuntu 2377.5, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 3792 | 634 | 0.1/8.7 | 14 | 98/2/0 | 0 | 41 | 54.3/34.7 | 11.9 | 3.2/9.3 | 15.8/35.4 | 51/22/0/27 | 250 | split | job-min/d PaC 163, GitHub 8, either 2209 |
| ohio | hosted-ubuntu 2711.5, hosted-ubuntu-arm 432.0 | 3581 | 493 | 0.1/0.7 | 0 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2885, either 257 |
| tromso | hosted-ubuntu 2319.8, hosted-ubuntu-arm 628.0, self:runs-on=51204909237/runner=bst-amd64 11.6 | 3470 | 218 | 0.2/3.0 | 32 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 3020, either 6 |
| [private] | hosted-ubuntu 2012.4, hosted-macos 5.6, hosted-ubuntu-arm 5.4 | 2895 | 723 | 0.1/1.7 | 24 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1987, either 35 |
| bootables | hosted-ubuntu 1988.3 | 2328 | 144 | 0.1/8.9 | 0 | 92/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 266, either 1721 |
| hive-lite | hosted-ubuntu 994.8, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1379 | 159 | 0.2/3.6 | 48 | 89/11/0 | 0 | 53 | 1702.4/6.0 | 289.0 | 0.7/7.9 | 10.0/29.1 | 51/24/2/22 | - | PaC | job-min/d PaC 728, GitHub 0, either 266 |
| tuna-remote | hosted-ubuntu 353.6 | 1006 | 93 | 2.1/13.2 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 307, either 45 |
| tuna-auth | hosted-ubuntu 393.7 | 708 | 201 | 0.2/4.6 | 12 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 269 |
| brussels | hosted-ubuntu 337.2, hosted-ubuntu-arm 128.7, self:runs-on=51159630586/runner=bst-amd64/image=ubuntu26-full-x64 7.4 | 690 | 108 | 0.3/7.0 | 24 | 94/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 495, either 4; BuildStream base rebuild suspected: WRONG |
| tuna-mail | hosted-ubuntu 438.2 | 532 | 55 | 0.1/4.3 | 0 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 438 |
| fisherman | hosted-ubuntu 391.2, hosted-ubuntu-arm 9.9 | 497 | 111 | 0.2/2.3 | 16 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 388, either 12 |
| bst-image-template | hosted-ubuntu 454.2 | 493 | 42 | 0.1/1.9 | 0 | 93/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 453, either 0 |
| athens | hosted-ubuntu 369.2 | 471 | 56 | 0.1/6.8 | 0 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 369, either 0 |
| ci | hosted-ubuntu 153.4, self:runs-on=51434699741/runner=konflux-amd64 41.1, self:runs-on=51522101743/runner=konflux-amd64 38.4 | 360 | 21 | 0.1/0.3 | 0 | 90/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 227, either 127 |
| remora | hosted-ubuntu 300.2 | 354 | 92 | 0.2/1.5 | 13 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 293, either 6 |
| blueshell | hosted-ubuntu 244.8, hosted-ubuntu-arm 18.6 | 306 | 42 | 0.1/1.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 49, either 213 |
| iso-builder | hosted-ubuntu 192.7, self:tuna-iso-gpu 27.8, hosted-windows 0.8 | 250 | 59 | 0.1/0.8 | 18 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 217, either 4 |
| docs | hosted-ubuntu 80.1, hosted-macos 9.7 | 229 | 193 | 0.2/1.2 | 8 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 42, either 44 |
| bootc-vdi | hosted-ubuntu 218.9 | 226 | 23 | 0.1/0.5 | 0 | 68/27/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 215, either 3 |
| tuta-unofficial-sdk | hosted-ubuntu 124.7 | 153 | 22 | 0.1/4.7 | 0 | 100/0/0 | 27 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 123, either 1 |
| .github | hosted-ubuntu 11.5 | 149 | 88 | 0.1/3.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 11 |
| tacklebox | hosted-ubuntu 134.8, hosted-ubuntu-arm 0.6, hosted-macos 0.4 | 148 | 50 | 0.1/0.4 | 20 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 95, either 41 |
| tuna-system | hosted-ubuntu 54.3, hosted-ubuntu-arm 6.2 | 122 | 53 | 0.2/6.1 | 0 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 59, either 1 |
| bluefin-cli | hosted-ubuntu 60.9, hosted-windows 18.1, hosted-macos 5.7 | 120 | 99 | 0.1/0.8 | 35 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 78, either 5 |
| gnome-extensions-store | hosted-ubuntu 61.8, hosted-ubuntu-arm 4.0 | 93 | 37 | 0.1/2.4 | 0 | 98/2/0 | 3 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 43, either 22 |
| bst-ci | hosted-ubuntu 48.3 | 92 | 35 | 0.2/3.9 | 13 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 46, either 1 |
| proton-unofficial-sdk | hosted-ubuntu 35.4, hosted-ubuntu-arm 16.6 | 88 | 37 | 0.5/2.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 52 |
| Tavern | hosted-ubuntu 59.8 | 73 | 67 | 0.1/0.3 | 9 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 47, either 12 |
| mandelbrot | hosted-ubuntu 62.0 | 65 | 9 | 0.1/0.7 | 11 | 94/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 50, either 11 |
| quickcast | hosted-ubuntu 45.4 | 59 | 25 | 0.1/1.0 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 45 |
| valent | hosted-ubuntu 37.0, hosted-ubuntu-arm 3.9 | 41 | 9 | 0.1/0.1 | 0 | 63/37/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 32, either 8 |
| homebrew-tap | hosted-ubuntu 18.4 | 22 | 23 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 16, either 1 |
| ccleft | hosted-ubuntu 10.2 | 16 | 17 | 0.1/0.8 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 10 |
