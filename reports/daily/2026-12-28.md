# Cluster report

Generated 2026-12-28T07:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-27T07:07:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 3 | 0.1 | 0.1 | 0.1 |
| last 24 h | 52 | 0.1 | 0.1 | 0.1 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-27T07:07:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 13 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 0 | - | 14 | 0.0/0.0/0.0 |
| tuna-os/installer | 0 | 0 | - | 1 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 3 | 0.0/0.0/0.0 | 21 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 0 | - | 1 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/tunaOS | 21 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/gtk-office-suite | 14 | 93 | 7 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 13 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 1 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 1 | 100 | 0 | 0 | 0 | 0.0/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 2.7 (11%) | 19% | 13% (90 min) | 62.6 | 7.3 (12%) | 5.3 (8%) |
| karnataka | 28.0 | 7.2 (26%) | 13% | 13% (90 min) | 111.0 | 30.5 (27%) | 38.1 (34%) |

CPU requests by namespace (cores): bihar: `hive-lite` 2.2, `registry-cache` 0.3, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1, `namespace-lister` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 5 | 24 | 21 |
| hive-lite/hive-lite | requests.cpu | 2250m | 8 | 28 |
| hive-lite/hive-lite | requests.memory | 4.2 GiB | 16.0 GiB | 27 |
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
| default-tenant/konflux-zot-data | karnataka | 560.0 | 915.8 | 61 | 20 |
| build-cache/sccache | bihar | 830.2 | 1903.7 | 44 | 0 |
| registry-cache/zot-build-cache | bihar | 830.2 | 1903.7 | 44 | 0 |
| registry-cache/zot-data | bihar | 830.2 | 1903.7 | 44 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 442.3 | 1861.9 | 24 | 2 |
| hive-lite/reef-data-bihar | bihar | 442.3 | 1861.9 | 24 | 2 |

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

karnataka, from `headroom.log` at 2026-12-28T06:57:00Z.

| metric | value |
|---|---|
| disk_containerd_gib | 99.7 |
| disk_du_measured_at | 2026-12-28T06:21:24Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 37.9 |
| disk_kubelet_gib | 14.8 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 188.3 |
| disk_other_2_gib | 117.7 |
| disk_other_3_gib | 66.5 |
| disk_other_4_gib | 16.9 |
| disk_other_5_gib | 10.9 |
| disk_other_gib | 401.9 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 560.0 |
| mem_available_gib | 69.6 |
| node_bihar | cpu 6%, mem 5% |
| node_karnataka | cpu 14%, mem 34% |
| psi_io_some_avg10 | 1.10 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 39 |
| var_free_gib | 186 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-28T07:00:25Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 89390.0, self:tuna-ci-24.04 245.0, self:tuna-iso-gpu 4.2 | 111029 | 12125 | 0.2/5.0 | 5 | 83/11/0 | 0 | 394 | 13312.5/430.8 | 295.7 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 88332, either 1307 |
| tunaOS | hosted-ubuntu 64729.3, hosted-ubuntu-arm 1731.6, self:runs-on=51559718445/runner=kvm-amd64 512.2 | 96086 | 6721 | 0.1/5.1 | 4 | 94/4/0 | 0 | 1306 | 10874.8/845.0 | 72.9 | 0.1/2.9 | 0.3/10.8 | 88/6/2/4 | 1020 | GitHub | job-min/d PaC 83, GitHub 60515, either 8407 |
| gtk-office-suite | hosted-ubuntu 17730.4, hosted-ubuntu-arm 217.1 | 34934 | 2813 | 0.1/13.6 | 0 | 85/10/0 | 0 | 1471 | 12110.9/798.2 | 72.0 | 0.1/0.4 | 0.9/8.5 | 89/9/0/2 | 100 | split | job-min/d PaC 0, GitHub 8280, either 9666 |
| iso-builder | hosted-ubuntu 2216.4, hosted-windows 14.4, hosted-macos 9.1 | 25715 | 242 | 0.1/397.5 | 15 | 87/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2229, either 10 |
| escape-hatch | hosted-ubuntu 11117.3, hosted-windows 2275.8, hosted-ubuntu-arm 365.0 | 18162 | 3249 | 0.2/9.0 | 5 | 93/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 21, GitHub 12912, either 1123 |
| tunaos-packages | hosted-ubuntu 5814.1, hosted-ubuntu-arm 4081.1, self:runs-on=51063689513/runner=chain-amd64 669.0 | 14278 | 2658 | 0.1/1.4 | 2 | 91/8/0 | 0 | 284 | 62.4/107.7 | 1.9 | 0.1/0.5 | 0.5/5.2 | 86/12/1/1 | 10 | split | job-min/d PaC 5, GitHub 3020, either 7768 |
| installer | hosted-ubuntu 2231.5, hosted-ubuntu-arm 190.2, self:tuna-iso-gpu 0.0 | 8143 | 1425 | 0.2/13.9 | 29 | 97/2/0 | 0 | 395 | 489.8/113.4 | 10.8 | 2.0/14.8 | 3.9/31.6 | 61/4/5/30 | 100 | split | job-min/d PaC 194, GitHub 902, either 1324 |
| spindle | hosted-ubuntu 2391.4, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 4801 | 617 | 0.6/12.5 | 13 | 96/2/0 | 0 | 51 | 74.3/44.4 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 168, GitHub 6, either 2221 |
| compass | hosted-ubuntu 3456.0, hosted-ubuntu-arm 163.8 | 4645 | 778 | 0.2/3.6 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 374, either 3244 |
| tromso | hosted-ubuntu 1969.2, hosted-ubuntu-arm 628.0, self:runs-on=51060224235/runner=bst-amd64 21.7 | 3699 | 277 | 0.5/10.0 | 32 | 90/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2648, either 11 |
| bootables | hosted-ubuntu 2302.3 | 3257 | 193 | 3.3/11.2 | 0 | 81/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 292, either 2009 |
| [private] | hosted-ubuntu 2087.2, hosted-macos 15.1, hosted-ubuntu-arm 13.6 | 3080 | 742 | 0.1/2.9 | 25 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2079, either 36 |
| ohio | hosted-ubuntu 1586.8, hosted-ubuntu-arm 266.2 | 2345 | 356 | 0.1/1.2 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1645, either 207 |
| brussels | hosted-ubuntu 971.9, hosted-ubuntu-arm 128.7, self:runs-on=51102895058/runner=bst-amd64/image=ubuntu26-full-x64 12.8 | 2265 | 228 | 1.0/15.5 | 25 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1126, either 11; BuildStream base rebuild suspected: WRONG |
| hive-lite | hosted-ubuntu 1027.4, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1165 | 190 | 0.2/1.3 | 53 | 94/6/0 | 0 | 126 | 3065.8/12.8 | 212.9 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 770, GitHub 0, either 257 |
| tuna-remote | hosted-ubuntu 373.2 | 1123 | 111 | 1.7/18.3 | 0 | 91/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 328, either 44 |
| docs | hosted-ubuntu 123.7, hosted-macos 10.3 | 1054 | 322 | 0.2/8.1 | 6 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 72, either 57 |
| athens | hosted-ubuntu 354.7 | 868 | 72 | 2.1/17.1 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 354, either 0 |
| tuna-auth | hosted-ubuntu 339.7 | 625 | 219 | 0.2/5.1 | 13 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 289 |
| tuna-mail | hosted-ubuntu 507.6 | 553 | 63 | 0.1/1.9 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 507 |
| fisherman | hosted-ubuntu 410.3, hosted-ubuntu-arm 7.5 | 547 | 91 | 0.2/3.6 | 15 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 409, either 7 |
| remora | hosted-ubuntu 344.9 | 502 | 97 | 0.2/8.8 | 13 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 338, either 6 |
| ci | hosted-ubuntu 111.2, self:runs-on=51137026052/runner=konflux-amd64 44.6, self:runs-on=51434699741/runner=konflux-amd64 44.5 | 465 | 28 | 0.2/1.4 | 0 | 93/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 368, either 43 |
| bst-image-template | hosted-ubuntu 343.1 | 420 | 61 | 0.1/4.4 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 342, either 0 |
| blueshell | hosted-ubuntu 222.1, hosted-ubuntu-arm 17.2 | 305 | 42 | 0.1/2.7 | 0 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 45, either 193 |
| Tavern | hosted-ubuntu 84.5 | 278 | 111 | 0.1/5.0 | 11 | 90/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 64, either 20 |
| tuna-system | hosted-ubuntu 78.2, hosted-ubuntu-arm 8.1 | 227 | 83 | 0.1/8.1 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 83, either 2 |
| tacklebox | hosted-ubuntu 149.5, hosted-macos 0.7, hosted-ubuntu-arm 0.6 | 222 | 60 | 0.1/2.8 | 19 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 99, either 51 |
| tuta-unofficial-sdk | hosted-ubuntu 147.4 | 214 | 30 | 0.3/8.6 | 0 | 99/1/0 | 19 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 144, either 2 |
| bootc-vdi | hosted-ubuntu 201.6 | 209 | 22 | 0.1/0.5 | 0 | 68/28/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 198, either 3 |
| bst-ci | hosted-ubuntu 42.4 | 187 | 40 | 1.6/8.4 | 23 | 85/15/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 38, either 3 |
| bluefin-cli | hosted-ubuntu 110.4, hosted-windows 33.4, hosted-macos 9.5 | 176 | 169 | 0.1/0.1 | 37 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 143, either 9 |
| .github | hosted-ubuntu 25.7 | 151 | 195 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 25 |
| quickcast | hosted-ubuntu 65.4 | 132 | 32 | 0.1/7.2 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 65 |
| proton-unofficial-sdk | hosted-ubuntu 35.2, hosted-ubuntu-arm 16.1 | 113 | 37 | 0.6/4.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 51 |
| gnome-extensions-store | hosted-ubuntu 51.9, hosted-ubuntu-arm 5.0 | 81 | 33 | 0.1/2.5 | 0 | 99/1/0 | 4 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 37, either 19 |
| mandelbrot | hosted-ubuntu 55.7 | 76 | 10 | 0.5/6.8 | 10 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 42, either 13 |
| homebrew-tap | hosted-ubuntu 25.9 | 53 | 32 | 0.1/2.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 23, either 2 |
| ccleft | hosted-ubuntu 16.6 | 50 | 27 | 0.1/4.8 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 16 |
| flatpak-index | hosted-ubuntu 3.1 | 22 | 23 | 0.2/1.4 | 18 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 3 |
