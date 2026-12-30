# Cluster report

Generated 2026-12-28T19:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-27T19:07:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 11 | 0.1 | 0.1 | 0.1 |
| last 24 h | 93 | 0.1 | 0.1 | 0.1 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-27T19:07:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 16 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 8 | 0.0/0.0/0.0 | 43 | 0.0/0.0/0.0 |
| tuna-os/installer | 0 | 0 | - | 1 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 2 | 0.0/0.0/0.0 | 14 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 0 | - | 2 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 43 | 88 | 12 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 16 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 14 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 2 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 1 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 1.7 (7%) | 2% | 4% (90 min) | 62.6 | 5.3 (9%) | 7.5 (12%) |
| karnataka | 28.0 | 7.2 (26%) | 10% | 8% (90 min) | 111.0 | 30.5 (27%) | 49.1 (44%) |

CPU requests by namespace (cores): bihar: `hive-lite` 1.2, `registry-cache` 0.3, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1, `namespace-lister` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 3 | 24 | 12 |
| hive-lite/hive-lite | requests.cpu | 1250m | 8 | 16 |
| hive-lite/hive-lite | requests.memory | 2.2 GiB | 16.0 GiB | 14 |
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
| default-tenant/konflux-zot-data | karnataka | 489.3 | 915.8 | 53 | 14 |
| build-cache/sccache | bihar | 825.0 | 1903.7 | 43 | 0 |
| registry-cache/zot-build-cache | bihar | 825.1 | 1903.7 | 43 | 0 |
| registry-cache/zot-data | bihar | 825.0 | 1903.7 | 43 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 405.6 | 1861.9 | 22 | 1 |
| hive-lite/reef-data-bihar | bihar | 405.6 | 1861.9 | 22 | 1 |

## Pods

None.

## Flux

12 Ready, 0 not Ready, 1 suspended (private-repository objects not counted).

## k3s restarts

k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.

| node | starts 24 h | last start | bad conditions |
|---|---|---|---|
| bihar | 0 | - | - |
| karnataka | 0 | - | - |

## Host

karnataka, from `headroom.log` at 2026-12-28T18:57:24Z.

| metric | value |
|---|---|
| disk_containerd_gib | 99.9 |
| disk_du_measured_at | 2026-12-28T18:21:43Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 5.6 |
| disk_kubelet_gib | 14.8 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 188.3 |
| disk_other_2_gib | 78.3 |
| disk_other_3_gib | 66.5 |
| disk_other_4_gib | 16.9 |
| disk_other_5_gib | 10.9 |
| disk_other_gib | 362.9 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 489.0 |
| mem_available_gib | 69.7 |
| node_bihar | cpu 2%, mem 12% |
| node_karnataka | cpu 10%, mem 44% |
| psi_io_some_avg10 | 0.00 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8188 |
| tmp_used_pct | 39 |
| var_free_gib | 186 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-28T19:00:25Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 110469.6, self:tuna-ci-24.04 242.8, self:tuna-iso-gpu 4.2 | 132145 | 13674 | 0.3/4.8 | 5 | 80/11/0 | 0 | 391 | 13690.7/415.7 | 315.1 | 0.7/9.1 | 17.8/37.6 | 33/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 109460, either 1256 |
| tunaOS | hosted-ubuntu 52381.2, self:runs-on=51600864414/runner=kvm-amd64 3138.2, hosted-ubuntu-arm 1746.3 | 94442 | 6358 | 0.1/5.4 | 4 | 94/4/0 | 0 | 1303 | 11165.5/818.0 | 77.1 | 0.1/2.7 | 0.3/10.6 | 88/6/2/4 | 1020 | GitHub | job-min/d PaC 278, GitHub 51423, either 8056 |
| gtk-office-suite | hosted-ubuntu 16321.1, hosted-ubuntu-arm 226.0 | 34227 | 2745 | 0.1/14.5 | 0 | 89/7/0 | 0 | 1495 | 12773.1/786.5 | 76.9 | 0.1/0.3 | 0.9/8.3 | 89/9/0/1 | 100 | split | job-min/d PaC 0, GitHub 7646, either 8900 |
| iso-builder | hosted-ubuntu 1661.5, hosted-windows 2.4, hosted-macos 1.8 | 18649 | 141 | 0.8/405.2 | 11 | 84/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1659, either 5 |
| escape-hatch | hosted-ubuntu 9785.0, hosted-windows 1830.2, hosted-macos 426.7 | 16892 | 2897 | 0.3/10.5 | 5 | 93/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 20, GitHub 11238, either 1094 |
| tunaos-packages | hosted-ubuntu 3972.1, hosted-ubuntu-arm 2633.5, self:runs-on=51063689513/runner=chain-amd64 641.7 | 11125 | 1756 | 0.1/4.3 | 3 | 89/10/0 | 0 | 285 | 60.0/105.1 | 1.9 | 0.1/0.5 | 0.5/5.2 | 86/12/1/1 | 10 | split | job-min/d PaC 4, GitHub 3332, either 4139 |
| installer | hosted-ubuntu 1821.9, hosted-ubuntu-arm 171.0, self:tuna-iso-gpu 0.4 | 10445 | 1173 | 1.5/21.9 | 28 | 97/3/0 | 0 | 389 | 473.9/108.6 | 11.0 | 2.0/14.8 | 4.0/31.7 | 60/4/5/30 | 100 | split | job-min/d PaC 156, GitHub 711, either 1125 |
| spindle | hosted-ubuntu 2971.7, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 5926 | 717 | 1.1/12.6 | 13 | 94/4/0 | 0 | 51 | 72.3/43.2 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 193, GitHub 8, either 2773 |
| compass | hosted-ubuntu 3376.2, hosted-ubuntu-arm 163.8 | 4977 | 753 | 0.3/4.8 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 360, either 3179 |
| tromso | hosted-ubuntu 1912.1, hosted-ubuntu-arm 628.0, self:runs-on=51060224235/runner=bst-amd64 21.7 | 3805 | 266 | 0.9/12.7 | 32 | 90/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2604, either 10 |
| bootables | hosted-ubuntu 2298.5 | 3276 | 192 | 3.6/11.2 | 0 | 81/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 292, either 2005 |
| [private] | hosted-ubuntu 1988.8, hosted-macos 15.1, hosted-ubuntu-arm 13.6 | 3054 | 727 | 0.2/3.1 | 24 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1979, either 37 |
| brussels | hosted-ubuntu 1035.4, hosted-ubuntu-arm 128.7, self:runs-on=51102895058/runner=bst-amd64/image=ubuntu26-full-x64 12.8 | 2480 | 221 | 1.6/17.7 | 24 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1190, either 10; BuildStream base rebuild suspected: WRONG |
| ohio | hosted-ubuntu 1649.2, hosted-ubuntu-arm 266.2 | 2411 | 364 | 0.1/1.2 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1708, either 207 |
| tuna-remote | hosted-ubuntu 444.8 | 1213 | 115 | 1.6/18.2 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 397, either 47 |
| hive-lite | hosted-ubuntu 997.7, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1137 | 182 | 0.2/1.3 | 52 | 94/6/0 | 0 | 123 | 3174.5/12.1 | 232.3 | 0.2/6.4 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 707, GitHub 0, either 291 |
| docs | hosted-ubuntu 104.5, hosted-macos 17.2 | 938 | 275 | 0.5/8.1 | 7 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 67, either 51 |
| athens | hosted-ubuntu 356.3 | 885 | 74 | 2.1/17.0 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 356, either 0 |
| tuna-auth | hosted-ubuntu 412.6 | 731 | 214 | 0.2/4.6 | 13 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 121, either 288 |
| tuna-mail | hosted-ubuntu 533.0 | 581 | 67 | 0.1/1.9 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 532 |
| fisherman | hosted-ubuntu 397.6, hosted-ubuntu-arm 8.3 | 554 | 96 | 0.4/3.6 | 16 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 396, either 9 |
| ci | hosted-ubuntu 119.2, self:runs-on=51137026052/runner=konflux-amd64 48.0, self:runs-on=51434699741/runner=konflux-amd64 47.9 | 498 | 25 | 0.2/1.5 | 0 | 92/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 360, either 79 |
| bst-image-template | hosted-ubuntu 417.3 | 490 | 45 | 0.1/5.4 | 0 | 93/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 416, either 0 |
| remora | hosted-ubuntu 303.4 | 467 | 91 | 0.5/8.4 | 13 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 297, either 6 |
| blueshell | hosted-ubuntu 227.0, hosted-ubuntu-arm 20.1 | 324 | 46 | 0.1/2.7 | 0 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 54, either 193 |
| Tavern | hosted-ubuntu 77.6 | 279 | 92 | 0.1/6.8 | 9 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 60, either 17 |
| tuna-system | hosted-ubuntu 54.9, hosted-ubuntu-arm 6.4 | 267 | 55 | 1.8/14.4 | 0 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 58, either 2 |
| tuta-unofficial-sdk | hosted-ubuntu 146.6 | 219 | 29 | 0.5/8.4 | 0 | 99/1/0 | 20 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 144, either 2 |
| bst-ci | hosted-ubuntu 33.1 | 215 | 34 | 3.5/11.1 | 25 | 87/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 30, either 2 |
| bootc-vdi | hosted-ubuntu 202.9 | 210 | 22 | 0.1/0.5 | 0 | 68/27/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 199, either 3 |
| tacklebox | hosted-ubuntu 122.3, hosted-ubuntu-arm 0.6, hosted-macos 0.5 | 203 | 54 | 0.1/5.2 | 19 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 73, either 50 |
| .github | hosted-ubuntu 13.4 | 172 | 102 | 0.2/5.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 13 |
| bluefin-cli | hosted-ubuntu 66.2, hosted-windows 20.4, hosted-macos 6.2 | 157 | 104 | 0.2/1.5 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 86, either 6 |
| quickcast | hosted-ubuntu 62.4 | 139 | 31 | 0.2/8.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 62 |
| proton-unofficial-sdk | hosted-ubuntu 35.2, hosted-ubuntu-arm 16.1 | 115 | 37 | 0.8/4.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 51 |
| mandelbrot | hosted-ubuntu 84.3 | 107 | 14 | 0.2/5.9 | 12 | 91/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 69, either 14 |
| homebrew-tap | hosted-ubuntu 23.3 | 85 | 26 | 0.5/6.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 21, either 1 |
| gnome-extensions-store | hosted-ubuntu 48.1, hosted-ubuntu-arm 3.4 | 75 | 30 | 0.1/2.5 | 0 | 99/1/0 | 4 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 33, either 17 |
| ccleft | hosted-ubuntu 12.6 | 49 | 21 | 0.2/6.5 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
| scoop-bucket | hosted-ubuntu 2.4 | 22 | 15 | 0.1/5.3 | 0 | 82/18/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
