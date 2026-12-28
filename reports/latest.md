# Cluster report

Generated 2026-12-28T13:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-27T13:07:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 2 | 0.1 | 0.1 | 0.1 |
| last 24 h | 49 | 0.1 | 0.1 | 0.1 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-27T13:07:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 11 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 2 | 0.0/0.0/0.0 | 14 | 0.0/0.0/0.0 |
| tuna-os/installer | 0 | 0 | - | 1 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 0 | - | 20 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 0 | - | 1 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/tunaOS | 20 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/gtk-office-suite | 14 | 93 | 7 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 11 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 1 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 1 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 1.2 (5%) | 2% | 1% (90 min) | 62.6 | 4.3 (7%) | 4.3 (7%) |
| karnataka | 28.0 | 7.2 (26%) | 10% | 10% (90 min) | 111.0 | 30.5 (27%) | 38.9 (35%) |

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
| default-tenant/konflux-zot-data | karnataka | 479.5 | 915.8 | 52 | 13 |
| build-cache/sccache | bihar | 823.2 | 1903.7 | 43 | 0 |
| registry-cache/zot-build-cache | bihar | 823.2 | 1903.7 | 43 | 0 |
| registry-cache/zot-data | bihar | 823.2 | 1903.7 | 43 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 428.9 | 1861.9 | 23 | 1 |
| hive-lite/reef-data-bihar | bihar | 428.9 | 1861.9 | 23 | 1 |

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

karnataka, from `headroom.log` at 2026-12-28T13:00:00Z.

| metric | value |
|---|---|
| disk_containerd_gib | 99.9 |
| disk_du_measured_at | 2026-12-28T12:21:54Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 19.0 |
| disk_kubelet_gib | 14.8 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 188.3 |
| disk_other_2_gib | 75.2 |
| disk_other_3_gib | 66.5 |
| disk_other_4_gib | 16.9 |
| disk_other_5_gib | 10.9 |
| disk_other_gib | 359.2 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 498.7 |
| mem_available_gib | 72.6 |
| node_bihar | cpu 3%, mem 6% |
| node_karnataka | cpu 7%, mem 35% |
| psi_io_some_avg10 | 1.11 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 39 |
| var_free_gib | 187 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-28T13:00:10Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 114995.2, self:tuna-ci-24.04 245.1, self:tuna-iso-gpu 4.2 | 136254 | 14054 | 0.2/4.8 | 5 | 84/11/0 | 0 | 393 | 13323.0/417.9 | 305.1 | 0.7/9.0 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 113979, either 1264 |
| tunaOS | hosted-ubuntu 63847.7, hosted-ubuntu-arm 1749.5, self:runs-on=51559718445/runner=kvm-amd64 512.2 | 95758 | 6720 | 0.1/5.0 | 4 | 93/4/0 | 0 | 1309 | 10874.6/821.8 | 74.8 | 0.1/2.9 | 0.3/10.8 | 88/6/2/4 | 1020 | GitHub | job-min/d PaC 83, GitHub 59422, either 8636 |
| gtk-office-suite | hosted-ubuntu 16355.3, hosted-ubuntu-arm 224.4 | 33529 | 2510 | 0.1/14.0 | 0 | 89/7/0 | 0 | 1471 | 12268.5/776.2 | 75.0 | 0.1/0.4 | 0.9/8.5 | 89/9/0/2 | 100 | split | job-min/d PaC 0, GitHub 7523, either 9056 |
| iso-builder | hosted-ubuntu 1899.3, hosted-windows 7.3, hosted-macos 4.6 | 21802 | 181 | 0.3/403.7 | 12 | 86/12/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1903, either 7 |
| escape-hatch | hosted-ubuntu 9830.9, hosted-windows 1856.4, hosted-ubuntu-arm 344.1 | 16549 | 2783 | 0.3/10.0 | 5 | 94/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 18, GitHub 11238, either 1113 |
| tunaos-packages | hosted-ubuntu 5480.3, hosted-ubuntu-arm 3705.4, self:runs-on=51063689513/runner=chain-amd64 641.7 | 13487 | 2577 | 0.1/1.5 | 2 | 92/8/0 | 0 | 285 | 60.7/105.1 | 1.9 | 0.1/0.5 | 0.5/5.2 | 86/12/1/1 | 10 | split | job-min/d PaC 5, GitHub 2439, either 7612 |
| installer | hosted-ubuntu 2182.4, hosted-ubuntu-arm 185.2, self:tuna-iso-gpu 0.0 | 8253 | 1388 | 0.3/14.0 | 29 | 97/2/0 | 0 | 395 | 476.2/110.2 | 10.8 | 2.0/14.8 | 3.9/31.6 | 61/4/5/30 | 100 | split | job-min/d PaC 196, GitHub 875, either 1295 |
| spindle | hosted-ubuntu 2384.1, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 4851 | 622 | 0.7/12.6 | 13 | 96/2/0 | 0 | 51 | 72.3/43.2 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 159, GitHub 8, either 2220 |
| compass | hosted-ubuntu 3341.8, hosted-ubuntu-arm 163.8 | 4577 | 755 | 0.2/3.9 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 361, either 3144 |
| tromso | hosted-ubuntu 2076.0, hosted-ubuntu-arm 628.0, self:runs-on=51060224235/runner=bst-amd64 22.5 | 3804 | 263 | 0.5/11.1 | 30 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2758, either 10 |
| bootables | hosted-ubuntu 2297.7 | 3275 | 192 | 3.6/11.2 | 0 | 81/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 292, either 2004 |
| [private] | hosted-ubuntu 1986.4, hosted-macos 15.1, hosted-ubuntu-arm 13.5 | 3049 | 728 | 0.2/3.1 | 24 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1977, either 37 |
| ohio | hosted-ubuntu 1584.9, hosted-ubuntu-arm 266.2 | 2344 | 357 | 0.1/1.2 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1643, either 208 |
| brussels | hosted-ubuntu 947.2, hosted-ubuntu-arm 128.7, self:runs-on=51102895058/runner=bst-amd64/image=ubuntu26-full-x64 12.8 | 2278 | 220 | 1.2/15.8 | 25 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1102, either 10; BuildStream base rebuild suspected: WRONG |
| tuna-remote | hosted-ubuntu 442.3 | 1209 | 115 | 1.6/18.2 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 397, either 44 |
| hive-lite | hosted-ubuntu 1036.8, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1176 | 191 | 0.2/1.3 | 53 | 94/6/0 | 0 | 126 | 3079.2/12.4 | 219.9 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 776, GitHub 0, either 260 |
| docs | hosted-ubuntu 117.0, hosted-macos 13.6 | 968 | 307 | 0.2/8.0 | 7 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 70, either 56 |
| athens | hosted-ubuntu 355.5 | 874 | 72 | 2.1/17.0 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 355, either 0 |
| tuna-auth | hosted-ubuntu 335.3 | 620 | 219 | 0.2/5.2 | 13 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 43, either 289 |
| tuna-mail | hosted-ubuntu 506.7 | 552 | 63 | 0.1/1.9 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 506 |
| fisherman | hosted-ubuntu 386.7, hosted-ubuntu-arm 8.1 | 539 | 94 | 0.4/3.6 | 16 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 385, either 9 |
| remora | hosted-ubuntu 303.4 | 466 | 91 | 0.5/8.4 | 13 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 297, either 6 |
| ci | hosted-ubuntu 90.2, self:runs-on=51137026052/runner=konflux-amd64 44.6, self:runs-on=51434699741/runner=konflux-amd64 44.5 | 452 | 27 | 0.3/1.5 | 0 | 93/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 355, either 35 |
| bst-image-template | hosted-ubuntu 351.8 | 431 | 62 | 0.1/4.4 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 350, either 0 |
| blueshell | hosted-ubuntu 258.5, hosted-ubuntu-arm 20.6 | 358 | 49 | 0.1/2.7 | 0 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 56, either 222 |
| tuna-system | hosted-ubuntu 60.7, hosted-ubuntu-arm 7.0 | 289 | 62 | 1.1/14.4 | 0 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 64, either 2 |
| Tavern | hosted-ubuntu 87.4 | 268 | 107 | 0.1/3.3 | 10 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 67, either 19 |
| tuta-unofficial-sdk | hosted-ubuntu 146.6 | 219 | 29 | 0.5/8.4 | 0 | 99/1/0 | 20 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 144, either 2 |
| tacklebox | hosted-ubuntu 145.4, hosted-macos 0.6, hosted-ubuntu-arm 0.6 | 219 | 59 | 0.1/2.9 | 19 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 97, either 49 |
| bootc-vdi | hosted-ubuntu 201.6 | 209 | 22 | 0.1/0.5 | 0 | 68/27/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 198, either 3 |
| bst-ci | hosted-ubuntu 35.1 | 199 | 34 | 2.5/10.8 | 24 | 86/14/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 32, either 2 |
| bluefin-cli | hosted-ubuntu 113.1, hosted-windows 33.5, hosted-macos 9.5 | 179 | 172 | 0.1/0.1 | 37 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 145, either 10 |
| .github | hosted-ubuntu 21.2 | 153 | 169 | 0.1/2.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 21 |
| quickcast | hosted-ubuntu 65.3 | 132 | 32 | 0.1/7.3 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 65 |
| proton-unofficial-sdk | hosted-ubuntu 35.1, hosted-ubuntu-arm 16.1 | 115 | 37 | 0.8/4.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 51 |
| mandelbrot | hosted-ubuntu 83.3 | 106 | 13 | 0.2/5.9 | 12 | 91/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 69, either 13 |
| gnome-extensions-store | hosted-ubuntu 47.3, hosted-ubuntu-arm 3.4 | 74 | 30 | 0.1/2.5 | 0 | 99/1/0 | 4 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 32, either 18 |
| homebrew-tap | hosted-ubuntu 21.1 | 63 | 24 | 0.2/5.2 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 19, either 1 |
| ccleft | hosted-ubuntu 12.6 | 47 | 21 | 0.1/6.2 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
| scoop-bucket | hosted-ubuntu 2.6 | 24 | 16 | 0.1/5.4 | 0 | 82/18/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
