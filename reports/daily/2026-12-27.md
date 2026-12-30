# Cluster report

Generated 2026-12-27T19:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-26T19:07:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 3 | 0.1 | 0.1 | 0.1 |
| last 24 h | 195 | 0.1 | 0.1 | 1.0 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-26T19:07:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 11 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 2 | 0.0/0.0/0.0 | 70 | 0.0/0.0/0.2 |
| tuna-os/tunaOS | 0 | 1 | 0.0/0.0/0.0 | 56 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 0 | - | 17 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 67 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 55 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 17 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 11 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 1.7 (7%) | 1% | 7% (90 min) | 62.6 | 5.3 (9%) | 3.5 (6%) |
| karnataka | 28.0 | 7.2 (26%) | 6% | 9% (90 min) | 111.0 | 30.5 (27%) | 41.6 (38%) |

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
| default-tenant/konflux-zot-data | karnataka | 520.6 | 915.8 | 57 | 14 |
| build-cache/sccache | bihar | 822.4 | 1903.7 | 43 | 0 |
| registry-cache/zot-build-cache | bihar | 822.4 | 1903.7 | 43 | 0 |
| registry-cache/zot-data | bihar | 822.4 | 1903.7 | 43 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 425.5 | 1861.9 | 23 | 1 |
| hive-lite/reef-data-bihar | bihar | 425.5 | 1861.9 | 23 | 1 |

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

karnataka, from `headroom.log` at 2026-12-27T19:01:02Z.

| metric | value |
|---|---|
| disk_containerd_gib | 99.6 |
| disk_du_measured_at | 2026-12-27T18:21:54Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 0.0 |
| disk_kubelet_gib | 14.8 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 188.3 |
| disk_other_2_gib | 119.3 |
| disk_other_3_gib | 66.5 |
| disk_other_4_gib | 16.9 |
| disk_other_5_gib | 10.9 |
| disk_other_gib | 403.4 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 523.6 |
| mem_available_gib | 69.8 |
| node_bihar | cpu 11%, mem 5% |
| node_karnataka | cpu 7%, mem 37% |
| psi_io_some_avg10 | 0.00 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 41 |
| var_free_gib | 187 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-27T18:00:45Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 114319.2, self:tuna-ci-24.04 307.2, self:tuna-iso-gpu 4.2 | 134120 | 13859 | 0.1/4.5 | 5 | 84/10/0 | 0 | 394 | 13293.0/459.2 | 277.0 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 113186, either 1443 |
| tunaOS | hosted-ubuntu 65263.8, hosted-ubuntu-arm 1671.8, self:tuna-iso-gpu 732.8 | 96496 | 6822 | 0.1/5.1 | 4 | 95/4/0 | 0 | 1297 | 10879.7/894.5 | 68.9 | 0.1/2.9 | 0.3/11.0 | 88/6/2/4 | 1020 | GitHub | job-min/d PaC 368, GitHub 60960, either 7911 |
| gtk-office-suite | hosted-ubuntu 17567.5, hosted-ubuntu-arm 213.3 | 34793 | 2813 | 0.1/14.0 | 0 | 85/10/0 | 0 | 1463 | 11741.4/846.3 | 65.9 | 0.1/0.4 | 0.9/8.5 | 89/9/0/2 | 100 | split | job-min/d PaC 0, GitHub 8162, either 9617 |
| iso-builder | hosted-ubuntu 2357.9, hosted-windows 33.3, hosted-macos 12.6 | 27305 | 256 | 0.1/397.9 | 16 | 87/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2392, either 10 |
| escape-hatch | hosted-ubuntu 11006.5, hosted-windows 1984.4, hosted-ubuntu-arm 379.7 | 17854 | 3190 | 0.2/9.0 | 4 | 92/5/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 19, GitHub 12490, either 1171 |
| tunaos-packages | hosted-ubuntu 6140.6, hosted-ubuntu-arm 4515.8, self:runs-on=50964551098/runner=chain-arm64 58.1 | 14347 | 2858 | 0.1/1.0 | 2 | 92/8/0 | 0 | 284 | 66.5/114.8 | 1.9 | 0.1/0.5 | 0.5/5.2 | 86/12/1/1 | 10 | split | job-min/d PaC 5, GitHub 2371, either 8509 |
| installer | hosted-ubuntu 2262.5, hosted-ubuntu-arm 186.8, self:tuna-iso-gpu 0.0 | 8232 | 1428 | 0.2/14.1 | 29 | 97/2/0 | 0 | 394 | 522.1/120.5 | 10.9 | 2.0/14.8 | 4.0/31.6 | 61/4/5/30 | 100 | split | job-min/d PaC 196, GitHub 907, either 1345 |
| spindle | hosted-ubuntu 2388.4, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 4736 | 595 | 0.5/12.5 | 13 | 95/3/0 | 0 | 51 | 79.2/47.3 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 164, GitHub 6, either 2222 |
| compass | hosted-ubuntu 3136.7, hosted-ubuntu-arm 147.0 | 4189 | 694 | 0.2/3.5 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 347, either 2935 |
| tromso | hosted-ubuntu 2074.8, hosted-ubuntu-arm 628.0, self:runs-on=51060224235/runner=bst-amd64 22.5 | 3772 | 270 | 0.4/10.0 | 30 | 91/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2746, either 10 |
| bootables | hosted-ubuntu 2253.7 | 3171 | 187 | 3.3/11.2 | 0 | 81/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 292, either 1960 |
| [private] | hosted-ubuntu 2064.5, hosted-macos 15.0, hosted-ubuntu-arm 13.4 | 3049 | 735 | 0.2/3.0 | 25 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2056, either 36 |
| ohio | hosted-ubuntu 1547.9, hosted-ubuntu-arm 266.2 | 2258 | 362 | 0.1/1.1 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1609, either 204 |
| brussels | hosted-ubuntu 909.9, hosted-ubuntu-arm 128.7, self:runs-on=51102895058/runner=bst-amd64/image=ubuntu26-full-x64 12.8 | 2076 | 243 | 0.7/13.0 | 25 | 89/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1062, either 12; BuildStream base rebuild suspected: WRONG |
| hive-lite | hosted-ubuntu 1013.4, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1150 | 187 | 0.2/1.4 | 53 | 94/6/0 | 0 | 126 | 3035.3/13.6 | 197.8 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 761, GitHub 0, either 252 |
| docs | hosted-ubuntu 128.8, hosted-macos 10.5 | 1066 | 342 | 0.2/7.2 | 7 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 4, GitHub 75, either 59 |
| tuna-remote | hosted-ubuntu 388.3 | 1054 | 110 | 1.4/18.1 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 343, either 44 |
| athens | hosted-ubuntu 327.8 | 839 | 71 | 2.1/17.1 | 0 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 327, either 0 |
| tuna-auth | hosted-ubuntu 342.5 | 629 | 221 | 0.2/5.1 | 13 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 292 |
| tuna-mail | hosted-ubuntu 536.4 | 584 | 71 | 0.1/2.0 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 536 |
| fisherman | hosted-ubuntu 397.6, hosted-ubuntu-arm 7.3 | 522 | 87 | 0.1/3.6 | 15 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 398, either 6 |
| remora | hosted-ubuntu 333.4 | 485 | 94 | 0.2/8.8 | 13 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 326, either 6 |
| bst-image-template | hosted-ubuntu 333.6 | 408 | 59 | 0.1/4.4 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 332, either 0 |
| ci | hosted-ubuntu 126.1, self:runs-on=51137026052/runner=konflux-amd64 37.8, self:runs-on=51434699741/runner=konflux-amd64 37.7 | 397 | 27 | 0.2/0.7 | 0 | 88/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 371, either 16 |
| blueshell | hosted-ubuntu 222.1, hosted-ubuntu-arm 17.2 | 305 | 42 | 0.1/2.7 | 0 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 45, either 193 |
| Tavern | hosted-ubuntu 90.5 | 235 | 123 | 0.1/1.7 | 11 | 88/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 69, either 21 |
| tacklebox | hosted-ubuntu 156.2, hosted-macos 0.7, hosted-ubuntu-arm 0.6 | 218 | 62 | 0.1/1.2 | 19 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 104, either 53 |
| tuta-unofficial-sdk | hosted-ubuntu 152.1 | 211 | 35 | 0.1/8.4 | 0 | 96/4/0 | 15 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 149, either 2 |
| bootc-vdi | hosted-ubuntu 201.6 | 209 | 22 | 0.1/0.5 | 0 | 68/28/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 198, either 3 |
| tuna-system | hosted-ubuntu 68.3, hosted-ubuntu-arm 7.1 | 202 | 73 | 0.1/8.1 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 72, either 2 |
| bst-ci | hosted-ubuntu 42.1 | 190 | 40 | 1.6/8.4 | 24 | 86/14/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 39, either 2 |
| bluefin-cli | hosted-ubuntu 99.6, hosted-windows 31.0, hosted-macos 8.7 | 160 | 152 | 0.1/0.2 | 36 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 129, either 9 |
| .github | hosted-ubuntu 23.4 | 137 | 177 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 23 |
| quickcast | hosted-ubuntu 65.4 | 132 | 32 | 0.1/7.2 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 65 |
| proton-unofficial-sdk | hosted-ubuntu 35.2, hosted-ubuntu-arm 16.1 | 113 | 37 | 0.6/4.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 51 |
| gnome-extensions-store | hosted-ubuntu 47.5, hosted-ubuntu-arm 4.5 | 73 | 30 | 0.1/2.5 | 0 | 99/1/0 | 4 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 33, either 18 |
| mandelbrot | hosted-ubuntu 46.3 | 66 | 8 | 0.8/7.6 | 11 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 35, either 10 |
| ccleft | hosted-ubuntu 17.9 | 52 | 30 | 0.1/4.8 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 17 |
| homebrew-tap | hosted-ubuntu 24.1 | 49 | 30 | 0.1/2.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 22, either 1 |
| scoop-bucket | hosted-ubuntu 2.4 | 21 | 14 | 0.1/5.4 | 0 | 80/20/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
