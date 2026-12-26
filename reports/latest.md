# Cluster report

Generated 2026-12-26T13:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-25T13:07:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 29 | 0.1 | 0.1 | 0.9 |
| last 24 h | 572 | 0.1 | 0.1 | 3.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-25T13:10:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 4 | 0.0/0.0/0.0 | 64 | 0.0/0.0/0.8 |
| tuna-os/gtk-office-suite | 0 | 12 | 0.0/1.6/2.9 | 213 | 0.0/0.0/2.9 |
| tuna-os/installer | 0 | 2 | 0.0/0.0/0.0 | 5 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 5 | 0.0/0.0/0.0 | 145 | 0.0/0.0/0.1 |
| tuna-os/tunaos-packages | 0 | 0 | - | 27 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 215 | 95 | 5 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 144 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 64 | 100 | 0 | 0 | 2 | 0.1/0.1 |
| tuna-os/tunaos-packages | 27 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 5 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 3.2 (13%) | 21% | 25% (90 min) | 62.6 | 8.3 (13%) | 4.0 (6%) |
| karnataka | 28.0 | 7.3 (26%) | 27% | 23% (90 min) | 111.0 | 30.6 (28%) | 55.2 (50%) |

CPU requests by namespace (cores): bihar: `hive-lite` 2.8, `registry-cache` 0.3, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `flux-system` 0.4, `default-tenant` 0.3, `tekton-pipelines` 0.2, `arc-systems` 0.2, `konflux-operator` 0.1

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
| default-tenant/konflux-zot-data | karnataka | 679.1 | 915.8 | 74 | 16 |
| build-cache/sccache | bihar | 828.5 | 1903.7 | 44 | 0 |
| registry-cache/zot-build-cache | bihar | 828.5 | 1903.7 | 44 | 0 |
| registry-cache/zot-data | bihar | 828.5 | 1903.7 | 44 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 416.7 | 1861.9 | 22 | 1 |
| hive-lite/reef-data-bihar | bihar | 416.7 | 1861.9 | 22 | 1 |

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

karnataka, from `headroom.log` at 2026-12-26T12:58:57Z.

| metric | value |
|---|---|
| disk_containerd_gib | 98.5 |
| disk_du_measured_at | 2026-12-26T12:25:31Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 38.8 |
| disk_kubelet_gib | 14.7 |
| disk_local_path_gib | 1.9 |
| disk_other_gib | 547.6 |
| disk_pool_gib | 33.2 |
| disk_used_gib | 738.5 |
| mem_available_gib | 60.4 |
| node_bihar | cpu 13%, mem 9% |
| node_karnataka | cpu 14%, mem 45% |
| psi_io_some_avg10 | 0.00 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 54 |
| var_free_gib | 184 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-26T13:00:11Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 110592.8, self:tuna-ci-24.04 274.1, self:tuna-iso-gpu 4.1 | 131468 | 13155 | 0.2/5.0 | 5 | 83/11/0 | 0 | 394 | 13238.6/538.5 | 235.2 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 109587, either 1283 |
| tunaOS | hosted-ubuntu 56763.6, hosted-ubuntu-arm 1522.3, self:tuna-iso-gpu 869.4 | 95223 | 6018 | 0.1/9.8 | 4 | 94/5/0 | 0 | 1161 | 10897.6/960.8 | 65.7 | 0.1/3.6 | 0.4/12.1 | 86/7/2/5 | 1020 | GitHub | job-min/d PaC 528, GitHub 52616, either 6831 |
| gtk-office-suite | hosted-ubuntu 12511.4, hosted-ubuntu-arm 349.4 | 47080 | 2521 | 0.1/32.6 | 0 | 82/15/0 | 0 | 1338 | 10638.1/928.3 | 55.7 | 0.1/0.5 | 1.0/9.2 | 89/10/0/2 | 100 | GitHub | job-min/d PaC 0, GitHub 6606, either 6254 |
| installer | hosted-ubuntu 2570.0, hosted-ubuntu-arm 218.8, self:tuna-iso-gpu 0.0 | 24720 | 1648 | 1.4/42.6 | 31 | 98/2/0 | 1 | 394 | 612.2/141.4 | 10.9 | 2.0/14.8 | 4.0/31.6 | 61/4/5/30 | 100 | split | job-min/d PaC 213, GitHub 1138, either 1436 |
| tunaos-packages | hosted-ubuntu 6222.0, hosted-ubuntu-arm 5028.4, self:runs-on=50964551098/runner=chain-arm64 69.7 | 19461 | 3181 | 0.1/1.6 | 2 | 88/9/0 | 0 | 267 | 77.9/127.7 | 2.0 | 0.1/0.6 | 0.6/5.3 | 85/13/1/2 | 10 | split | job-min/d PaC 5, GitHub 2415, either 9036 |
| escape-hatch | hosted-ubuntu 10524.9, hosted-windows 2112.2, hosted-ubuntu-arm 372.3 | 16820 | 3165 | 0.2/8.2 | 4 | 91/6/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 17, GitHub 12500, either 811 |
| tromso | hosted-ubuntu 5814.9, hosted-ubuntu-arm 628.0, self:runs-on=51060224235/runner=bst-amd64 24.8 | 7932 | 284 | 0.4/11.2 | 29 | 87/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 6456, either 11 |
| spindle | hosted-ubuntu 2658.6, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 7538 | 684 | 1.5/18.9 | 13 | 96/2/0 | 0 | 51 | 92.9/55.5 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 183, GitHub 6, either 2473 |
| compass | hosted-ubuntu 3656.3, hosted-ubuntu-arm 151.5 | 6908 | 771 | 0.2/5.6 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 348, either 3459 |
| bootables | hosted-ubuntu 3195.0 | 4089 | 258 | 0.6/10.2 | 0 | 86/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 3069 |
| brussels | hosted-ubuntu 1371.2, hosted-ubuntu-arm 128.1, self:runs-on=51039172911/runner=bst-amd64 7.8 | 3871 | 263 | 1.0/17.3 | 26 | 91/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1493, either 13; BuildStream base rebuild suspected: WRONG |
| ohio | hosted-ubuntu 1355.3, hosted-ubuntu-arm 266.2 | 3090 | 387 | 0.1/1.5 | 0 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1431, either 189 |
| [private] | hosted-ubuntu 1783.7, hosted-macos 14.2, hosted-ubuntu-arm 12.8 | 2688 | 671 | 0.2/3.1 | 23 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1737, either 72 |
| docs | hosted-ubuntu 122.7, hosted-macos 15.3 | 1922 | 340 | 0.5/20.5 | 6 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 77, either 56 |
| tuna-mail | hosted-ubuntu 811.8 | 1645 | 119 | 0.1/27.6 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 811 |
| remora | hosted-ubuntu 354.7 | 1609 | 128 | 3.1/42.4 | 14 | 89/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 345, either 9 |
| .github | hosted-ubuntu 22.1 | 1260 | 175 | 0.1/30.1 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 22 |
| tuna-remote | hosted-ubuntu 427.1 | 1211 | 123 | 1.6/18.1 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 382, either 44 |
| hive-lite | hosted-ubuntu 976.8, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1119 | 184 | 0.2/1.4 | 47 | 94/6/0 | 0 | 126 | 2950.3/16.0 | 163.9 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 717, GitHub 0, either 259 |
| iso-builder | hosted-ubuntu 127.7, hosted-windows 42.0, hosted-macos 17.5 | 1017 | 207 | 0.1/12.4 | 23 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 169, either 17 |
| tuna-auth | hosted-ubuntu 354.3 | 842 | 233 | 0.3/6.8 | 13 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 304 |
| bluefin-cli | hosted-ubuntu 136.2, hosted-windows 37.1, hosted-macos 12.8 | 727 | 205 | 0.1/6.2 | 37 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 173, either 12 |
| athens | hosted-ubuntu 285.5 | 725 | 61 | 4.5/17.6 | 0 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 285, either 0 |
| tacklebox | hosted-ubuntu 246.2, hosted-ubuntu-arm 1.1, hosted-macos 1.0 | 655 | 78 | 0.7/9.8 | 28 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 188, either 60 |
| homebrew-tap | hosted-ubuntu 39.0 | 565 | 50 | 0.9/38.1 | 0 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 35, either 2 |
| blueshell | hosted-ubuntu 268.1, hosted-ubuntu-arm 27.6 | 530 | 61 | 0.1/26.1 | 0 | 86/14/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 78, either 217 |
| ci | hosted-ubuntu 180.3, self:runs-on=51137026052/runner=konflux-amd64 34.3, self:runs-on=51434699741/runner=konflux-amd64 34.2 | 438 | 26 | 0.3/1.9 | 0 | 85/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 396, either 25 |
| fisherman | hosted-ubuntu 342.4, hosted-ubuntu-arm 5.2 | 438 | 70 | 0.1/3.1 | 14 | 92/8/0 | 7 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 342, either 5 |
| bst-image-template | hosted-ubuntu 327.8 | 419 | 58 | 0.1/5.4 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 326, either 0 |
| tuta-unofficial-sdk | hosted-ubuntu 169.4 | 283 | 58 | 0.1/4.0 | 0 | 97/3/0 | 9 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 166, either 3 |
| bst-ci | hosted-ubuntu 44.9 | 249 | 47 | 1.9/8.6 | 24 | 87/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 41, either 3 |
| Tavern | hosted-ubuntu 95.6 | 213 | 133 | 0.1/0.9 | 11 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 72, either 22 |
| tuna-system | hosted-ubuntu 70.3, hosted-ubuntu-arm 7.4 | 200 | 75 | 0.1/7.4 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 74, either 2 |
| bootc-vdi | hosted-ubuntu 176.9 | 183 | 19 | 0.1/0.6 | 0 | 67/28/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 135, either 41 |
| mandelbrot | hosted-ubuntu 73.0 | 145 | 13 | 1.2/12.5 | 12 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 59, either 13 |
| quickcast | hosted-ubuntu 62.7 | 127 | 31 | 0.1/7.4 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 62 |
| proton-unofficial-sdk | hosted-ubuntu 35.5, hosted-ubuntu-arm 13.0 | 66 | 42 | 0.1/1.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 48 |
| gnome-extensions-store | hosted-ubuntu 39.2, hosted-ubuntu-arm 4.0 | 61 | 26 | 0.1/2.5 | 0 | 98/2/0 | 6 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 28, either 14 |
| ccleft | hosted-ubuntu 20.2 | 57 | 35 | 0.1/3.9 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 20 |
| flatpak-index | hosted-ubuntu 3.6 | 31 | 26 | 0.2/2.3 | 18 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 3 |
