# Cluster report

Generated 2026-12-27T13:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-26T13:07:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 0 | 0.0 | 0.0 | 0.0 |
| last 24 h | 285 | 0.1 | 0.1 | 1.0 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-26T13:07:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 10 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 0 | - | 109 | 0.0/0.0/1.2 |
| tuna-os/tunaOS | 0 | 0 | - | 88 | 0.0/0.0/1.2 |
| tuna-os/tunaos-packages | 0 | 0 | - | 17 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 106 | 98 | 2 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 87 | 100 | 0 | 0 | 1 | 0.1/0.1 |
| tuna-os/tunaos-packages | 17 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 10 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 0.7 (3%) | 1% | 2% (90 min) | 62.6 | 3.3 (5%) | 3.0 (5%) |
| karnataka | 28.0 | 7.2 (26%) | 8% | 10% (90 min) | 111.0 | 30.5 (27%) | 37.6 (34%) |

CPU requests by namespace (cores): bihar: `registry-cache` 0.3, `hive-lite` 0.2, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1, `namespace-lister` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 1 | 24 | 4 |
| hive-lite/hive-lite | requests.cpu | 250m | 8 | 3 |
| hive-lite/hive-lite | requests.memory | 0.2 GiB | 16.0 GiB | 2 |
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
| default-tenant/konflux-zot-data | karnataka | 523.7 | 915.8 | 57 | 14 |
| build-cache/sccache | bihar | 823.8 | 1903.7 | 43 | 0 |
| registry-cache/zot-build-cache | bihar | 823.8 | 1903.7 | 43 | 0 |
| registry-cache/zot-data | bihar | 823.8 | 1903.7 | 43 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 408.6 | 1861.9 | 22 | 1 |
| hive-lite/reef-data-bihar | bihar | 408.6 | 1861.9 | 22 | 1 |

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

karnataka, from `headroom.log` at 2026-12-27T12:57:52Z.

| metric | value |
|---|---|
| disk_containerd_gib | 99.1 |
| disk_du_measured_at | 2026-12-27T12:21:12Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 4.1 |
| disk_kubelet_gib | 14.8 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 188.3 |
| disk_other_2_gib | 115.8 |
| disk_other_3_gib | 66.5 |
| disk_other_4_gib | 16.9 |
| disk_other_5_gib | 10.9 |
| disk_other_gib | 399.9 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 523.7 |
| mem_available_gib | 68.7 |
| node_bihar | cpu 1%, mem 4% |
| node_karnataka | cpu 11%, mem 34% |
| psi_io_some_avg10 | 2.12 |
| psi_mem_some_avg10 | 0.17 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 41 |
| var_free_gib | 187 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-27T12:01:14Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 139767.6, self:tuna-ci-24.04 314.7, self:tuna-iso-gpu 4.2 | 159942 | 15937 | 0.1/4.2 | 4 | 84/11/0 | 0 | 394 | 13283.1/473.6 | 268.3 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 138655, either 1431 |
| tunaOS | hosted-ubuntu 71036.9, hosted-ubuntu-arm 1689.7, self:tuna-iso-gpu 936.3 | 108381 | 7043 | 0.1/5.6 | 4 | 94/4/0 | 0 | 1289 | 10882.2/916.9 | 67.2 | 0.1/3.0 | 0.3/11.0 | 88/6/2/4 | 1020 | GitHub | job-min/d PaC 386, GitHub 66631, either 8241 |
| gtk-office-suite | hosted-ubuntu 16440.9, hosted-ubuntu-arm 234.1 | 33764 | 2746 | 0.1/13.9 | 0 | 89/7/0 | 0 | 1459 | 11554.1/870.4 | 63.0 | 0.1/0.4 | 0.9/8.5 | 89/9/0/2 | 100 | split | job-min/d PaC 0, GitHub 7759, either 8915 |
| iso-builder | hosted-ubuntu 2572.7, hosted-windows 28.5, hosted-macos 11.5 | 29693 | 281 | 0.1/397.5 | 15 | 87/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2597, either 14 |
| tunaos-packages | hosted-ubuntu 8403.4, hosted-ubuntu-arm 6555.5, self:runs-on=50964551098/runner=chain-arm64 58.1 | 18742 | 4217 | 0.1/0.9 | 1 | 74/17/0 | 0 | 284 | 68.6/118.4 | 1.9 | 0.1/0.5 | 0.5/5.2 | 86/12/1/1 | 10 | split | job-min/d PaC 5, GitHub 2247, either 12935 |
| escape-hatch | hosted-ubuntu 12126.2, hosted-windows 1936.7, hosted-ubuntu-arm 422.5 | 18661 | 3240 | 0.2/8.4 | 5 | 91/6/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 20, GitHub 13615, either 1163 |
| installer | hosted-ubuntu 2333.4, hosted-ubuntu-arm 198.6, self:tuna-iso-gpu 0.0 | 8602 | 1494 | 0.4/13.8 | 29 | 98/2/0 | 0 | 394 | 538.4/124.3 | 10.9 | 2.0/14.8 | 4.0/31.6 | 61/4/5/30 | 100 | split | job-min/d PaC 197, GitHub 937, either 1397 |
| spindle | hosted-ubuntu 2425.6, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 4831 | 615 | 0.6/12.6 | 13 | 96/2/0 | 0 | 51 | 81.7/48.8 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 163, GitHub 6, either 2260 |
| compass | hosted-ubuntu 3255.3, hosted-ubuntu-arm 154.5 | 4211 | 710 | 0.1/3.3 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 344, either 3064 |
| bootables | hosted-ubuntu 3221.0 | 4134 | 262 | 0.6/10.2 | 0 | 86/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 3095 |
| tromso | hosted-ubuntu 2307.1, hosted-ubuntu-arm 628.0, self:runs-on=51060224235/runner=bst-amd64 23.2 | 3979 | 278 | 0.5/8.2 | 31 | 90/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2962, either 10 |
| [private] | hosted-ubuntu 2045.2, hosted-macos 14.8, hosted-ubuntu-arm 13.3 | 3022 | 728 | 0.2/3.0 | 25 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2037, either 36 |
| ohio | hosted-ubuntu 1493.1, hosted-ubuntu-arm 266.2 | 2217 | 366 | 0.1/1.2 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1552, either 206 |
| brussels | hosted-ubuntu 908.0, hosted-ubuntu-arm 128.1, self:runs-on=51102895058/runner=bst-amd64/image=ubuntu26-full-x64 12.8 | 2062 | 242 | 0.6/13.0 | 24 | 89/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1060, either 12; BuildStream base rebuild suspected: WRONG |
| hive-lite | hosted-ubuntu 1003.4, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1138 | 185 | 0.2/1.4 | 53 | 94/6/0 | 0 | 126 | 3019.9/14.0 | 190.8 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 754, GitHub 0, either 249 |
| docs | hosted-ubuntu 128.7, hosted-macos 15.6 | 1090 | 343 | 0.3/6.4 | 6 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 81, either 58 |
| tuna-remote | hosted-ubuntu 393.1 | 1071 | 112 | 1.3/18.1 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 348, either 44 |
| athens | hosted-ubuntu 327.3 | 833 | 70 | 2.5/17.1 | 0 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 327, either 0 |
| tuna-mail | hosted-ubuntu 626.7 | 680 | 85 | 0.1/1.9 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 626 |
| tuna-auth | hosted-ubuntu 342.5 | 629 | 221 | 0.2/5.1 | 13 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 292 |
| fisherman | hosted-ubuntu 397.6, hosted-ubuntu-arm 7.3 | 520 | 87 | 0.1/3.6 | 15 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 398, either 6 |
| remora | hosted-ubuntu 329.6 | 481 | 93 | 0.2/8.8 | 13 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 323, either 6 |
| bst-image-template | hosted-ubuntu 344.0 | 419 | 61 | 0.1/4.4 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 343, either 0 |
| ci | hosted-ubuntu 147.1, self:runs-on=51137026052/runner=konflux-amd64 37.8, self:runs-on=51434699741/runner=konflux-amd64 37.7 | 418 | 26 | 0.1/0.4 | 0 | 87/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 392, either 15 |
| blueshell | hosted-ubuntu 222.7, hosted-ubuntu-arm 17.1 | 308 | 43 | 0.1/3.0 | 0 | 91/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 46, either 193 |
| tuta-unofficial-sdk | hosted-ubuntu 187.6 | 260 | 46 | 0.1/7.4 | 0 | 98/2/0 | 12 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 184, either 2 |
| tacklebox | hosted-ubuntu 156.2, hosted-macos 0.7, hosted-ubuntu-arm 0.6 | 218 | 62 | 0.1/1.2 | 19 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 104, either 53 |
| Tavern | hosted-ubuntu 91.5 | 211 | 125 | 0.1/1.0 | 11 | 88/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 69, either 21 |
| bootc-vdi | hosted-ubuntu 201.6 | 209 | 22 | 0.1/0.5 | 0 | 68/28/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 198, either 3 |
| tuna-system | hosted-ubuntu 68.3, hosted-ubuntu-arm 7.1 | 202 | 73 | 0.1/8.1 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 72, either 2 |
| bst-ci | hosted-ubuntu 41.2 | 180 | 38 | 1.6/8.4 | 23 | 85/15/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 38, either 2 |
| bluefin-cli | hosted-ubuntu 99.6, hosted-windows 31.0, hosted-macos 8.7 | 160 | 152 | 0.1/0.2 | 36 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 129, either 9 |
| .github | hosted-ubuntu 23.4 | 137 | 177 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 23 |
| quickcast | hosted-ubuntu 65.3 | 132 | 32 | 0.1/7.3 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 65 |
| proton-unofficial-sdk | hosted-ubuntu 35.2, hosted-ubuntu-arm 16.1 | 113 | 37 | 0.6/4.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 51 |
| mandelbrot | hosted-ubuntu 60.2 | 80 | 10 | 0.3/6.3 | 11 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 47, either 12 |
| gnome-extensions-store | hosted-ubuntu 47.3, hosted-ubuntu-arm 4.5 | 73 | 30 | 0.1/2.5 | 0 | 99/1/0 | 4 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 33, either 17 |
| homebrew-tap | hosted-ubuntu 24.1 | 49 | 30 | 0.1/2.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 22, either 1 |
| ccleft | hosted-ubuntu 19.6 | 38 | 34 | 0.1/0.5 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 19 |
| scoop-bucket | hosted-ubuntu 2.5 | 22 | 15 | 0.1/5.5 | 0 | 80/20/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
