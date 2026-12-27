# Cluster report

Generated 2026-12-27T01:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-26T01:07:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 3 | 0.1 | 0.1 | 0.1 |
| last 24 h | 520 | 0.1 | 0.1 | 3.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-26T01:07:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 54 | 0.0/0.0/0.8 |
| tuna-os/gtk-office-suite | 0 | 0 | - | 204 | 0.0/0.0/2.9 |
| tuna-os/installer | 0 | 0 | - | 3 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 1 | 0.0/0.0/0.0 | 130 | 0.0/0.0/1.2 |
| tuna-os/tunaos-packages | 0 | 1 | 0.0/0.0/0.0 | 17 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 204 | 98 | 2 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 128 | 100 | 0 | 0 | 1 | 0.1/0.1 |
| tuna-os/cluster | 55 | 100 | 0 | 0 | 1 | 0.1/0.1 |
| tuna-os/tunaos-packages | 17 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 3 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 0.7 (3%) | 1% | 2% (90 min) | 62.6 | 3.3 (5%) | 10.9 (17%) |
| karnataka | 28.0 | 11.2 (40%) | 36% | 16% (90 min) | 111.0 | 46.5 (42%) | 50.1 (45%) |

CPU requests by namespace (cores): bihar: `registry-cache` 0.3, `hive-lite` 0.2, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `tuna-ci` 4.0, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1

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
| tuna-ci/runner-ceiling | pods | 1 | 14 | 7 |
| tuna-ci/runner-ceiling | requests.cpu | 4 | 28 | 14 |
| tuna-ci/runner-ceiling | requests.memory | 16.0 GiB | 82.0 GiB | 20 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 617.3 | 915.8 | 67 | 21 |
| tuna-ci/tuna-iso-gpu-runner-scwft-containers-root | karnataka | 617.3 | 915.8 | 67 | 21 |
| tuna-ci/tuna-iso-gpu-runner-scwft-containers-runner | karnataka | 617.3 | 915.8 | 67 | 21 |
| tuna-ci/tuna-iso-gpu-runner-scwft-work | karnataka | 617.3 | 915.8 | 67 | 21 |
| build-cache/sccache | bihar | 828.2 | 1903.7 | 44 | 0 |
| registry-cache/zot-build-cache | bihar | 828.2 | 1903.7 | 44 | 0 |
| registry-cache/zot-data | bihar | 828.2 | 1903.7 | 44 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 418.4 | 1861.9 | 22 | 2 |
| hive-lite/reef-data-bihar | bihar | 418.4 | 1861.9 | 22 | 2 |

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

karnataka, from `headroom.log` at 2026-12-27T00:58:32Z.

| metric | value |
|---|---|
| disk_containerd_gib | 99.1 |
| disk_du_measured_at | 2026-12-27T00:23:18Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 42.7 |
| disk_kubelet_gib | 14.8 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 188.3 |
| disk_other_2_gib | 155.5 |
| disk_other_3_gib | 66.5 |
| disk_other_4_gib | 16.9 |
| disk_other_5_gib | 10.9 |
| disk_other_gib | 439.6 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 602.1 |
| mem_available_gib | 62.9 |
| node_bihar | cpu 0%, mem 17% |
| node_karnataka | cpu 6%, mem 40% |
| psi_io_some_avg10 | 3.48 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 54 |
| var_free_gib | 185 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-27T00:01:27Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 135324.2, self:tuna-ci-24.04 284.8, self:tuna-iso-gpu 4.2 | 155856 | 15246 | 0.1/4.2 | 4 | 85/9/0 | 0 | 394 | 13261.4/505.4 | 251.1 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 134199, either 1413 |
| tunaOS | hosted-ubuntu 62053.6, hosted-ubuntu-arm 1529.3, self:tuna-iso-gpu 927.2 | 91888 | 6476 | 0.1/5.1 | 5 | 94/4/0 | 0 | 1259 | 10887.6/955.5 | 64.5 | 0.1/3.1 | 0.3/11.4 | 87/6/2/4 | 1020 | GitHub | job-min/d PaC 500, GitHub 57776, either 7202 |
| gtk-office-suite | hosted-ubuntu 17586.1, hosted-ubuntu-arm 270.2 | 35156 | 2830 | 0.1/13.6 | 0 | 85/12/0 | 0 | 1431 | 11134.1/910.9 | 58.0 | 0.1/0.4 | 1.0/8.5 | 89/9/0/2 | 100 | split | job-min/d PaC 0, GitHub 8256, either 9599 |
| iso-builder | hosted-ubuntu 2636.6, hosted-windows 29.0, hosted-macos 13.5 | 30483 | 289 | 0.1/397.5 | 15 | 87/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2663, either 16 |
| escape-hatch | hosted-ubuntu 11379.0, hosted-windows 2130.0, hosted-ubuntu-arm 413.0 | 18226 | 3385 | 0.1/7.9 | 5 | 92/5/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 19, GitHub 13078, either 1168 |
| tunaos-packages | hosted-ubuntu 7738.6, hosted-ubuntu-arm 5767.1, self:runs-on=50964551098/runner=chain-arm64 58.1 | 17575 | 3410 | 0.1/0.8 | 2 | 88/11/0 | 0 | 276 | 73.2/123.9 | 2.0 | 0.1/0.5 | 0.5/5.2 | 85/12/1/1 | 10 | split | job-min/d PaC 6, GitHub 2593, either 11135 |
| installer | hosted-ubuntu 2326.2, hosted-ubuntu-arm 162.9, self:tuna-iso-gpu 0.0 | 8326 | 1519 | 0.2/13.9 | 30 | 97/3/0 | 0 | 394 | 574.5/132.7 | 10.9 | 2.0/14.8 | 4.0/31.6 | 61/4/5/30 | 100 | split | job-min/d PaC 206, GitHub 1001, either 1281 |
| spindle | hosted-ubuntu 2481.3, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 4973 | 635 | 0.6/12.6 | 13 | 93/5/0 | 0 | 51 | 87.2/52.1 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 168, GitHub 6, either 2311 |
| compass | hosted-ubuntu 3636.5, hosted-ubuntu-arm 154.4 | 4588 | 781 | 0.1/2.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 347, either 3443 |
| tromso | hosted-ubuntu 2639.9, hosted-ubuntu-arm 628.0, self:runs-on=51060224235/runner=bst-amd64 23.2 | 4189 | 270 | 0.3/7.0 | 30 | 88/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 3283, either 11 |
| bootables | hosted-ubuntu 3219.7 | 4132 | 262 | 0.6/10.2 | 0 | 86/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 3094 |
| [private] | hosted-ubuntu 1950.8, hosted-macos 15.0, hosted-ubuntu-arm 13.4 | 2904 | 712 | 0.2/3.0 | 23 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1840, either 138 |
| ohio | hosted-ubuntu 1545.4, hosted-ubuntu-arm 266.2 | 2316 | 394 | 0.1/1.1 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1604, either 207 |
| brussels | hosted-ubuntu 918.9, hosted-ubuntu-arm 128.1, self:runs-on=51102895058/runner=bst-amd64/image=ubuntu26-full-x64 12.8 | 2078 | 249 | 0.6/12.9 | 26 | 91/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1070, either 12; BuildStream base rebuild suspected: WRONG |
| hive-lite | hosted-ubuntu 1003.4, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1138 | 185 | 0.2/1.4 | 53 | 94/6/0 | 0 | 126 | 2985.8/15.0 | 176.8 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 754, GitHub 0, either 249 |
| tuna-remote | hosted-ubuntu 416.7 | 1132 | 120 | 1.2/18.1 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 372, either 44 |
| docs | hosted-ubuntu 121.1, hosted-macos 15.3 | 1007 | 322 | 0.2/6.5 | 7 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 74, either 57 |
| athens | hosted-ubuntu 324.8 | 796 | 66 | 2.7/17.2 | 0 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 324, either 0 |
| tuna-mail | hosted-ubuntu 747.5 | 796 | 111 | 0.1/1.1 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 747 |
| tuna-auth | hosted-ubuntu 346.1 | 637 | 224 | 0.2/5.1 | 13 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 296 |
| fisherman | hosted-ubuntu 387.4, hosted-ubuntu-arm 6.3 | 472 | 81 | 0.1/2.9 | 15 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 387, either 5 |
| remora | hosted-ubuntu 306.1 | 444 | 91 | 0.1/7.2 | 13 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 299, either 6 |
| ci | hosted-ubuntu 182.9, self:runs-on=51137026052/runner=konflux-amd64 34.3, self:runs-on=51434699741/runner=konflux-amd64 34.2 | 434 | 28 | 0.1/0.4 | 0 | 86/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 400, either 24 |
| bst-image-template | hosted-ubuntu 334.4 | 408 | 59 | 0.1/4.4 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 333, either 0 |
| blueshell | hosted-ubuntu 255.9, hosted-ubuntu-arm 21.3 | 336 | 51 | 0.1/1.8 | 0 | 87/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 59, either 218 |
| tacklebox | hosted-ubuntu 179.1, hosted-macos 0.7, hosted-ubuntu-arm 0.6 | 242 | 62 | 0.1/2.0 | 22 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 132, either 48 |
| Tavern | hosted-ubuntu 95.6 | 213 | 133 | 0.1/0.9 | 11 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 72, either 22 |
| bootc-vdi | hosted-ubuntu 201.6 | 209 | 21 | 0.1/0.5 | 0 | 68/28/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 198, either 3 |
| tuna-system | hosted-ubuntu 70.3, hosted-ubuntu-arm 7.4 | 200 | 75 | 0.1/7.4 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 74, either 2 |
| tuta-unofficial-sdk | hosted-ubuntu 156.8 | 185 | 54 | 0.1/2.0 | 0 | 97/3/0 | 9 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 153, either 3 |
| bluefin-cli | hosted-ubuntu 111.6, hosted-windows 33.3, hosted-macos 9.4 | 182 | 171 | 0.1/0.3 | 36 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 142, either 11 |
| bst-ci | hosted-ubuntu 41.7 | 146 | 40 | 0.8/7.3 | 23 | 85/15/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 38, either 2 |
| .github | hosted-ubuntu 23.4 | 137 | 177 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 23 |
| quickcast | hosted-ubuntu 62.7 | 127 | 31 | 0.1/7.3 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 62 |
| mandelbrot | hosted-ubuntu 60.0 | 80 | 10 | 0.3/6.3 | 11 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 47, either 12 |
| gnome-extensions-store | hosted-ubuntu 50.6, hosted-ubuntu-arm 5.1 | 78 | 33 | 0.1/2.5 | 0 | 99/1/0 | 4 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 36, either 18 |
| proton-unofficial-sdk | hosted-ubuntu 35.5, hosted-ubuntu-arm 13.0 | 66 | 42 | 0.1/1.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 48 |
| ccleft | hosted-ubuntu 20.2 | 57 | 35 | 0.1/3.9 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 20 |
| homebrew-tap | hosted-ubuntu 23.1 | 47 | 29 | 0.1/2.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 21, either 1 |
| scoop-bucket | hosted-ubuntu 1.9 | 16 | 12 | 0.1/5.5 | 0 | 74/26/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 1 |
