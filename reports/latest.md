# Cluster report

Generated 2026-12-26T11:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-25T11:18:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 20 | 0.1 | 0.1 | 1.8 |
| last 24 h | 580 | 0.1 | 0.1 | 3.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-25T11:18:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 6 | 0.0/0.0/0.0 | 58 | 0.0/0.0/0.8 |
| tuna-os/gtk-office-suite | 0 | 6 | 0.0/0.0/0.0 | 223 | 0.0/0.0/0.6 |
| tuna-os/installer | 0 | 1 | 0.0/0.0/0.0 | 3 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 5 | 0.0/0.0/0.0 | 144 | 0.0/0.0/0.1 |
| tuna-os/tunaos-packages | 0 | 0 | - | 27 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 223 | 96 | 4 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 143 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 58 | 100 | 0 | 0 | 2 | 0.1/0.1 |
| tuna-os/tunaos-packages | 27 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 3 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 3.2 (13%) | 22% | 18% (90 min) | 62.6 | 8.3 (13%) | 11.5 (18%) |
| karnataka | 28.0 | 7.2 (26%) | 21% | 24% (90 min) | 111.0 | 30.5 (27%) | 47.2 (43%) |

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
| default-tenant/konflux-zot-data | karnataka | 708.6 | 915.8 | 77 | 17 |
| build-cache/sccache | bihar | 830.7 | 1903.7 | 44 | 0 |
| registry-cache/zot-build-cache | bihar | 830.8 | 1903.7 | 44 | 0 |
| registry-cache/zot-data | bihar | 830.7 | 1903.7 | 44 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 429.8 | 1861.9 | 23 | 1 |
| hive-lite/reef-data-bihar | bihar | 429.8 | 1861.9 | 23 | 1 |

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

karnataka, from `headroom.log` at 2026-12-26T11:03:28Z.

| metric | value |
|---|---|
| disk_containerd_gib | 97.8 |
| disk_du_measured_at | 2026-12-26T11:06:05Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 38.7 |
| disk_kubelet_gib | 14.6 |
| disk_local_path_gib | 1.9 |
| disk_other_gib | 551.8 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 708.6 |
| mem_available_gib | 62.2 |
| node_bihar | cpu 11%, mem 12% |
| node_karnataka | cpu 13%, mem 42% |
| psi_io_some_avg10 | 0.00 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 54 |
| var_free_gib | 185 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-26T11:00:26Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 125065.9, self:tuna-ci-24.04 271.2, self:tuna-iso-gpu 4.0 | 157237 | 14393 | 0.2/5.7 | 4 | 84/10/0 | 0 | 394 | 13234.2/545.0 | 232.3 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 124077, either 1263 |
| tunaOS | hosted-ubuntu 58674.4, hosted-ubuntu-arm 1452.0, self:tuna-iso-gpu 664.3 | 116245 | 5951 | 0.2/12.8 | 5 | 93/6/0 | 0 | 1145 | 10900.4/961.0 | 65.8 | 0.1/3.6 | 0.4/12.3 | 86/7/2/5 | 1020 | GitHub | job-min/d PaC 519, GitHub 54407, either 6693 |
| gtk-office-suite | hosted-ubuntu 12718.2, hosted-ubuntu-arm 349.4 | 52688 | 2660 | 0.1/33.4 | 0 | 83/15/0 | 0 | 1314 | 10539.0/922.6 | 55.5 | 0.1/0.5 | 1.0/9.3 | 88/10/0/2 | 100 | GitHub | job-min/d PaC 0, GitHub 6615, either 6451 |
| installer | hosted-ubuntu 2502.8, hosted-ubuntu-arm 225.6, self:tuna-iso-gpu 0.0 | 22149 | 1625 | 1.3/34.3 | 30 | 99/1/0 | 1 | 392 | 619.6/142.3 | 10.9 | 2.0/14.8 | 4.1/31.6 | 61/4/5/30 | 100 | split | job-min/d PaC 236, GitHub 1077, either 1414 |
| tunaos-packages | hosted-ubuntu 6261.0, hosted-ubuntu-arm 5067.4, self:runs-on=50964551098/runner=chain-arm64 69.7 | 21279 | 3169 | 0.1/2.2 | 2 | 88/9/0 | 0 | 266 | 78.8/128.8 | 2.1 | 0.1/0.6 | 0.6/5.3 | 85/13/1/2 | 10 | split | job-min/d PaC 5, GitHub 2421, either 9108 |
| escape-hatch | hosted-ubuntu 10451.3, hosted-windows 1925.9, hosted-ubuntu-arm 372.6 | 17354 | 3017 | 0.2/8.7 | 5 | 91/7/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 17, GitHub 12230, either 822 |
| compass | hosted-ubuntu 3704.2, hosted-ubuntu-arm 155.1 | 10660 | 783 | 0.4/33.1 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 352, either 3507 |
| tromso | hosted-ubuntu 5915.2, hosted-ubuntu-arm 628.0 | 7987 | 280 | 0.5/12.5 | 29 | 86/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 6531, either 11 |
| spindle | hosted-ubuntu 2687.0, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 7217 | 673 | 1.4/16.8 | 14 | 95/2/0 | 0 | 51 | 94.0/56.2 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 253, GitHub 6, either 2432 |
| ohio | hosted-ubuntu 1352.8, hosted-ubuntu-arm 266.2 | 4277 | 405 | 0.1/2.7 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1429, either 189 |
| bootables | hosted-ubuntu 3194.2 | 4088 | 258 | 0.6/10.2 | 0 | 86/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 3069 |
| brussels | hosted-ubuntu 1369.1, hosted-ubuntu-arm 128.1, self:runs-on=51039172911/runner=bst-amd64 7.8 | 3691 | 266 | 1.1/16.4 | 26 | 91/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1491, either 13; BuildStream base rebuild suspected: WRONG |
| [private] | hosted-ubuntu 1747.5, hosted-macos 14.1, hosted-ubuntu-arm 12.6 | 2642 | 662 | 0.2/3.2 | 23 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1715, either 58 |
| docs | hosted-ubuntu 123.4, hosted-macos 7.0 | 2593 | 326 | 0.5/30.6 | 6 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 69, either 57 |
| .github | hosted-ubuntu 22.5 | 2496 | 179 | 0.3/54.4 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 22 |
| remora | hosted-ubuntu 362.2 | 2020 | 135 | 5.1/43.6 | 14 | 89/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 352, either 10 |
| hive-lite | hosted-ubuntu 984.7, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1728 | 186 | 0.2/2.4 | 48 | 94/6/0 | 0 | 126 | 2943.3/16.2 | 161.6 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 727, GitHub 0, either 257 |
| tuna-mail | hosted-ubuntu 800.7 | 1663 | 119 | 0.1/27.4 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 800 |
| tuna-remote | hosted-ubuntu 425.4 | 1263 | 124 | 1.6/18.1 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 381, either 44 |
| tacklebox | hosted-ubuntu 257.6, hosted-ubuntu-arm 1.1, hosted-macos 1.0 | 1139 | 85 | 1.7/24.2 | 28 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 199, either 60 |
| blueshell | hosted-ubuntu 264.0, hosted-ubuntu-arm 27.6 | 871 | 64 | 0.1/40.4 | 0 | 85/15/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 78, either 212 |
| iso-builder | hosted-ubuntu 123.7, hosted-windows 42.8, hosted-macos 17.8 | 801 | 199 | 0.1/10.7 | 22 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 166, either 17 |
| homebrew-tap | hosted-ubuntu 50.5 | 739 | 60 | 2.2/36.2 | 0 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 47, either 3 |
| tuna-auth | hosted-ubuntu 350.7 | 733 | 230 | 0.3/6.0 | 13 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 300 |
| athens | hosted-ubuntu 285.5 | 725 | 61 | 4.5/17.6 | 0 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 285, either 0 |
| bluefin-cli | hosted-ubuntu 138.1, hosted-windows 35.8, hosted-macos 13.0 | 699 | 208 | 0.2/6.0 | 37 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 174, either 12 |
| bst-image-template | hosted-ubuntu 337.2 | 461 | 59 | 0.1/7.4 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 336, either 0 |
| ci | hosted-ubuntu 180.1, self:runs-on=51137026052/runner=konflux-amd64 34.3, self:runs-on=51434699741/runner=konflux-amd64 34.2 | 432 | 26 | 0.3/1.9 | 0 | 85/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 390, either 25 |
| bst-ci | hosted-ubuntu 53.8 | 428 | 51 | 2.3/20.5 | 23 | 84/16/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 50, either 3 |
| fisherman | hosted-ubuntu 329.2, hosted-ubuntu-arm 5.0 | 421 | 68 | 0.1/3.1 | 14 | 92/8/0 | 7 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 329, either 5 |
| quickcast | hosted-ubuntu 66.3 | 339 | 32 | 0.1/30.5 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 66 |
| tuta-unofficial-sdk | hosted-ubuntu 177.8 | 293 | 61 | 0.1/5.0 | 0 | 97/3/0 | 8 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 174, either 3 |
| ccleft | hosted-ubuntu 21.9 | 214 | 38 | 0.1/9.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 21 |
| Tavern | hosted-ubuntu 95.6 | 213 | 132 | 0.1/0.9 | 11 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 72, either 22 |
| tuna-system | hosted-ubuntu 70.3, hosted-ubuntu-arm 7.4 | 200 | 75 | 0.1/7.4 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 74, either 2 |
| bootc-vdi | hosted-ubuntu 142.5 | 147 | 14 | 0.1/0.6 | 0 | 69/27/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 122, either 19 |
| mandelbrot | hosted-ubuntu 72.1 | 143 | 13 | 1.2/12.5 | 12 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 59, either 12 |
| scoop-bucket | hosted-ubuntu 2.2 | 69 | 12 | 0.2/10.3 | 0 | 75/25/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
| gnome-extensions-store | hosted-ubuntu 39.8, hosted-ubuntu-arm 4.0 | 68 | 26 | 0.1/2.8 | 0 | 98/2/0 | 6 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 28, either 15 |
| proton-unofficial-sdk | hosted-ubuntu 35.4, hosted-ubuntu-arm 13.0 | 66 | 42 | 0.1/1.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 48 |
