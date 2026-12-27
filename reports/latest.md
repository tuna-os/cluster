# Cluster report

Generated 2026-12-27T07:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-26T07:07:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 2 | 0.1 | 0.1 | 0.1 |
| last 24 h | 420 | 0.1 | 0.1 | 1.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-26T07:07:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 32 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 0 | - | 156 | 0.0/0.0/2.9 |
| tuna-os/installer | 0 | 0 | - | 3 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 2 | 0.0/0.0/0.0 | 125 | 0.0/0.0/1.2 |
| tuna-os/tunaos-packages | 0 | 0 | - | 20 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 154 | 97 | 3 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 124 | 100 | 0 | 0 | 1 | 0.1/0.1 |
| tuna-os/cluster | 33 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 20 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 3 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 1.2 (5%) | 10% | 7% (90 min) | 62.6 | 4.3 (7%) | 14.6 (23%) |
| karnataka | 28.0 | 7.2 (26%) | 9% | 7% (90 min) | 111.0 | 30.5 (27%) | 40.5 (36%) |

CPU requests by namespace (cores): bihar: `hive-lite` 0.8, `registry-cache` 0.3, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1, `namespace-lister` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 2 | 24 | 8 |
| hive-lite/hive-lite | requests.cpu | 750m | 8 | 9 |
| hive-lite/hive-lite | requests.memory | 1.2 GiB | 16.0 GiB | 8 |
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
| default-tenant/konflux-zot-data | karnataka | 560.5 | 915.8 | 61 | 14 |
| build-cache/sccache | bihar | 822.1 | 1903.7 | 43 | 0 |
| registry-cache/zot-build-cache | bihar | 822.1 | 1903.7 | 43 | 0 |
| registry-cache/zot-data | bihar | 822.1 | 1903.7 | 43 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 393.6 | 1861.9 | 21 | 1 |
| hive-lite/reef-data-bihar | bihar | 393.6 | 1861.9 | 21 | 1 |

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

karnataka, from `headroom.log` at 2026-12-27T07:00:00Z.

| metric | value |
|---|---|
| disk_containerd_gib | 99.1 |
| disk_du_measured_at | 2026-12-27T06:21:55Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 0.0 |
| disk_kubelet_gib | 14.8 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 188.3 |
| disk_other_2_gib | 156.0 |
| disk_other_3_gib | 66.5 |
| disk_other_4_gib | 16.9 |
| disk_other_5_gib | 10.9 |
| disk_other_gib | 440.1 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 559.8 |
| mem_available_gib | 70.0 |
| node_bihar | cpu 11%, mem 19% |
| node_karnataka | cpu 6%, mem 35% |
| psi_io_some_avg10 | 0.00 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 41 |
| var_free_gib | 183 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-27T07:00:41Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 116447.2, self:tuna-ci-24.04 343.5, self:tuna-iso-gpu 4.2 | 136687 | 14124 | 0.1/4.3 | 5 | 84/10/0 | 0 | 394 | 13274.4/486.4 | 261.1 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 115358, either 1436 |
| tunaOS | hosted-ubuntu 69768.7, hosted-ubuntu-arm 1579.4, self:tuna-iso-gpu 737.2 | 106933 | 7002 | 0.1/5.6 | 4 | 92/6/0 | 0 | 1284 | 10884.4/937.9 | 65.7 | 0.1/3.0 | 0.3/11.1 | 88/6/2/4 | 1020 | GitHub | job-min/d PaC 493, GitHub 65553, either 7635 |
| gtk-office-suite | hosted-ubuntu 16517.8, hosted-ubuntu-arm 270.2 | 34016 | 2756 | 0.1/13.7 | 0 | 89/7/0 | 0 | 1457 | 11388.2/892.6 | 60.6 | 0.1/0.4 | 1.0/8.5 | 89/9/0/2 | 100 | split | job-min/d PaC 0, GitHub 7827, either 8960 |
| iso-builder | hosted-ubuntu 2590.1, hosted-windows 16.4, hosted-macos 10.9 | 29941 | 284 | 0.1/397.5 | 15 | 87/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2602, either 15 |
| escape-hatch | hosted-ubuntu 11464.5, hosted-windows 2169.1, hosted-macos 437.7 | 18391 | 3601 | 0.1/7.9 | 4 | 93/5/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 20, GitHub 13306, either 1172 |
| tunaos-packages | hosted-ubuntu 7204.5, hosted-ubuntu-arm 5512.4, self:runs-on=50964551098/runner=chain-arm64 58.1 | 16559 | 3190 | 0.1/0.9 | 2 | 88/10/0 | 0 | 283 | 70.4/121.2 | 1.9 | 0.1/0.5 | 0.5/5.2 | 86/12/1/1 | 10 | split | job-min/d PaC 5, GitHub 2562, either 10378 |
| installer | hosted-ubuntu 2335.0, hosted-ubuntu-arm 198.6, self:tuna-iso-gpu 0.0 | 8604 | 1495 | 0.3/13.7 | 29 | 98/2/0 | 0 | 394 | 552.9/127.7 | 10.9 | 2.0/14.8 | 4.0/31.6 | 61/4/5/30 | 100 | split | job-min/d PaC 197, GitHub 937, either 1398 |
| spindle | hosted-ubuntu 2320.9, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 4717 | 605 | 0.6/12.6 | 13 | 89/9/0 | 0 | 51 | 83.9/50.1 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 166, GitHub 6, either 2152 |
| compass | hosted-ubuntu 3361.3, hosted-ubuntu-arm 154.5 | 4297 | 733 | 0.1/3.1 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 319, either 3195 |
| bootables | hosted-ubuntu 3219.7 | 4132 | 262 | 0.6/10.2 | 0 | 86/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 3094 |
| tromso | hosted-ubuntu 2455.2, hosted-ubuntu-arm 628.0, self:runs-on=51060224235/runner=bst-amd64 23.2 | 4061 | 269 | 0.3/9.0 | 28 | 90/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 3110, either 10 |
| [private] | hosted-ubuntu 2087.2, hosted-macos 21.4, hosted-ubuntu-arm 20.2 | 3060 | 758 | 0.1/2.8 | 24 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2092, either 36 |
| ohio | hosted-ubuntu 1544.3, hosted-ubuntu-arm 266.2 | 2264 | 389 | 0.1/1.0 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1604, either 206 |
| brussels | hosted-ubuntu 916.6, hosted-ubuntu-arm 128.1, self:runs-on=51102895058/runner=bst-amd64/image=ubuntu26-full-x64 12.8 | 2067 | 244 | 0.6/13.0 | 25 | 89/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1068, either 12; BuildStream base rebuild suspected: WRONG |
| hive-lite | hosted-ubuntu 1003.4, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1138 | 185 | 0.2/1.4 | 53 | 94/6/0 | 0 | 126 | 3006.2/14.4 | 184.9 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 754, GitHub 0, either 249 |
| tuna-remote | hosted-ubuntu 386.8 | 1080 | 113 | 1.4/18.1 | 0 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 342, either 44 |
| docs | hosted-ubuntu 113.3, hosted-macos 10.7 | 1002 | 305 | 0.2/6.8 | 7 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 3, GitHub 61, either 58 |
| tuna-mail | hosted-ubuntu 811.9 | 876 | 112 | 0.1/1.6 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 811 |
| athens | hosted-ubuntu 326.9 | 833 | 70 | 2.7/17.2 | 0 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 326, either 0 |
| tuna-auth | hosted-ubuntu 342.5 | 629 | 221 | 0.2/5.1 | 13 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 292 |
| fisherman | hosted-ubuntu 443.1, hosted-ubuntu-arm 7.3 | 545 | 91 | 0.1/3.1 | 15 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 443, either 6 |
| remora | hosted-ubuntu 330.4 | 482 | 96 | 0.1/8.2 | 13 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 323, either 6 |
| ci | hosted-ubuntu 176.1, self:runs-on=51137026052/runner=konflux-amd64 34.3, self:runs-on=51434699741/runner=konflux-amd64 34.2 | 427 | 27 | 0.1/0.4 | 0 | 86/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 400, either 17 |
| bst-image-template | hosted-ubuntu 344.0 | 419 | 61 | 0.1/4.4 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 343, either 0 |
| blueshell | hosted-ubuntu 206.7, hosted-ubuntu-arm 15.4 | 288 | 41 | 0.1/3.6 | 0 | 88/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 43, either 178 |
| tacklebox | hosted-ubuntu 168.6, hosted-macos 0.7, hosted-ubuntu-arm 0.6 | 226 | 60 | 0.1/0.9 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 122, either 47 |
| bootc-vdi | hosted-ubuntu 201.6 | 209 | 21 | 0.1/0.5 | 0 | 68/28/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 198, either 3 |
| Tavern | hosted-ubuntu 95.5 | 204 | 132 | 0.1/0.7 | 11 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 73, either 22 |
| tuta-unofficial-sdk | hosted-ubuntu 167.2 | 202 | 52 | 0.1/1.5 | 0 | 97/3/0 | 10 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 164, either 2 |
| tuna-system | hosted-ubuntu 70.3, hosted-ubuntu-arm 7.4 | 200 | 75 | 0.1/7.4 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 74, either 2 |
| bst-ci | hosted-ubuntu 41.2 | 180 | 38 | 1.6/8.4 | 23 | 85/15/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 38, either 2 |
| bluefin-cli | hosted-ubuntu 102.8, hosted-windows 32.1, hosted-macos 9.1 | 169 | 159 | 0.1/0.3 | 36 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 133, either 10 |
| .github | hosted-ubuntu 23.4 | 137 | 177 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 23 |
| quickcast | hosted-ubuntu 65.3 | 132 | 32 | 0.1/7.3 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 65 |
| mandelbrot | hosted-ubuntu 60.0 | 80 | 10 | 0.3/6.3 | 11 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 47, either 12 |
| gnome-extensions-store | hosted-ubuntu 50.6, hosted-ubuntu-arm 5.1 | 78 | 33 | 0.1/2.5 | 0 | 99/1/0 | 4 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 36, either 18 |
| proton-unofficial-sdk | hosted-ubuntu 36.9, hosted-ubuntu-arm 13.7 | 64 | 41 | 0.1/0.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 50 |
| homebrew-tap | hosted-ubuntu 24.1 | 49 | 30 | 0.1/2.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 22, either 1 |
| ccleft | hosted-ubuntu 20.1 | 37 | 35 | 0.1/0.3 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 20 |
| scoop-bucket | hosted-ubuntu 2.5 | 22 | 15 | 0.1/5.5 | 0 | 80/20/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
