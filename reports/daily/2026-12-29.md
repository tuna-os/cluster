# Cluster report

Generated 2026-12-29T06:37:02Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-28T06:51:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 5 | 0.1 | 0.1 | 0.1 |
| last 24 h | 210 | 0.1 | 0.1 | 2.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-28T06:51:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 29 | 0.0/0.0/0.6 |
| tuna-os/gtk-office-suite | 0 | 2 | 0.0/0.0/0.0 | 89 | 0.0/0.0/0.8 |
| tuna-os/installer | 0 | 1 | 0.0/0.0/0.0 | 7 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 1 | 0.0/0.0/0.0 | 33 | 0.0/0.0/2.7 |
| tuna-os/tunaos-packages | 0 | 0 | - | 11 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 89 | 93 | 7 | 0 | 2 | 0.1/0.1 |
| tuna-os/tunaOS | 33 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 29 | 100 | 0 | 0 | 0 | 0.1/0.4 |
| tuna-os/tunaos-packages | 11 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 7 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 1.8 (8%) | 35% | 19% (90 min) | 62.6 | 5.8 (9%) | 8.6 (14%) |
| karnataka | 28.0 | 3.1 (11%) | 114% | 92% (90 min) | 111.0 | 14.5 (13%) | 59.8 (54%) |

CPU requests by namespace (cores): bihar: `hive-lite` 0.8, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1, `namespace-lister` 0.1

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
| default-tenant/konflux-zot-data | karnataka | 673.0 | 915.8 | 73 | 14 |
| build-cache/sccache | bihar | 857.5 | 1903.7 | 45 | 0 |
| registry-cache/zot-build-cache | bihar | 858.7 | 1903.7 | 45 | 0 |
| registry-cache/zot-data | bihar | 858.7 | 1903.7 | 45 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 407.9 | 1861.9 | 22 | 1 |
| hive-lite/reef-data-bihar | bihar | 407.9 | 1861.9 | 22 | 1 |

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

karnataka, from `headroom.log` at 2026-12-29T06:28:21Z.

| metric | value |
|---|---|
| disk_containerd_gib | 59.9 |
| disk_du_measured_at | 2026-12-29T06:25:30Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 0.0 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 217.8 |
| disk_other_2_gib | 158.2 |
| disk_other_3_gib | 97.8 |
| disk_other_4_gib | 65.0 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 609.0 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 674.8 |
| mem_available_gib | 56.2 |
| node_bihar | cpu 48%, mem 29% |
| node_karnataka | cpu 25%, mem 52% |
| psi_io_some_avg10 | 5.60 |
| psi_mem_some_avg10 | 0.01 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 49 |
| var_free_gib | 115 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-29T06:00:48Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 88488.2, self:tuna-ci-24.04 243.5, self:tuna-iso-gpu 4.2 | 111673 | 12155 | 0.3/5.2 | 5 | 83/11/0 | 0 | 342 | 12566.5/356.4 | 330.6 | 0.6/6.4 | 17.3/37.3 | 34/48/0/18 | 200 | GitHub | job-min/d PaC 0, GitHub 87391, either 1343 |
| tunaOS | hosted-ubuntu 49880.9, self:runs-on=51600864414/runner=kvm-amd64 3008.5, hosted-ubuntu-arm 1783.4 | 93020 | 6294 | 0.1/5.4 | 4 | 94/4/0 | 0 | 1264 | 681.3/789.1 | 4.8 | 0.1/1.8 | 0.3/9.4 | 89/5/1/4 | 1020 | GitHub | job-min/d PaC 188, GitHub 49555, either 8303 |
| gtk-office-suite | hosted-ubuntu 20518.0, hosted-ubuntu-arm 229.7 | 37611 | 2962 | 0.1/13.1 | 0 | 91/5/0 | 0 | 1517 | 13661.6/791.7 | 81.0 | 0.1/0.3 | 0.8/8.0 | 90/9/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 11814, either 8932 |
| escape-hatch | hosted-ubuntu 12202.7, hosted-windows 1689.4, hosted-macos 423.6 | 19898 | 3001 | 0.3/10.1 | 5 | 94/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 18, GitHub 13610, either 984 |
| tunaos-packages | hosted-ubuntu 6211.7, hosted-ubuntu-arm 5071.8, self:runs-on=51063689513/runner=chain-amd64 641.7 | 15408 | 1398 | 0.4/6.4 | 3 | 86/12/0 | 0 | 260 | 48.2/86.3 | 1.7 | 0.1/0.4 | 0.3/5.1 | 92/7/0/1 | 10 | GitHub | job-min/d PaC 4, GitHub 7567, either 4459 |
| installer | hosted-ubuntu 1468.1, hosted-ubuntu-arm 145.4, self:tuna-iso-gpu 0.7 | 12451 | 888 | 7.3/26.0 | 28 | 98/2/0 | 0 | 272 | 346.8/65.3 | 11.5 | 1.9/13.2 | 3.3/34.2 | 51/2/5/42 | 100 | split | job-min/d PaC 119, GitHub 599, either 895 |
| spindle | hosted-ubuntu 2691.4, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 5715 | 698 | 1.2/12.7 | 13 | 96/2/0 | 0 | 41 | 54.3/34.7 | 11.9 | 3.2/9.3 | 15.8/35.4 | 51/22/0/27 | 250 | split | job-min/d PaC 186, GitHub 8, either 2500 |
| compass | hosted-ubuntu 3455.5, hosted-ubuntu-arm 163.8 | 5113 | 774 | 0.3/4.8 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 375, either 3243 |
| tromso | hosted-ubuntu 1824.8, hosted-ubuntu-arm 628.0, self:runs-on=51060224235/runner=bst-amd64 20.1 | 3725 | 241 | 0.5/13.0 | 32 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2542, either 10 |
| ohio | hosted-ubuntu 2189.3, hosted-ubuntu-arm 378.8 | 3312 | 440 | 0.1/1.3 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2326, either 242 |
| bootables | hosted-ubuntu 2303.5 | 3290 | 193 | 3.6/11.2 | 0 | 81/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 292, either 2010 |
| [private] | hosted-ubuntu 2044.8, hosted-macos 15.6, hosted-ubuntu-arm 14.0 | 3171 | 754 | 0.2/3.3 | 24 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2036, either 38 |
| brussels | hosted-ubuntu 801.1, hosted-ubuntu-arm 128.7, self:runs-on=51102895058/runner=bst-amd64/image=ubuntu26-full-x64 11.8 | 2036 | 170 | 1.9/17.2 | 21 | 90/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 978, either 7; BuildStream base rebuild suspected: WRONG |
| tuna-remote | hosted-ubuntu 444.8 | 1213 | 115 | 1.6/18.2 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 397, either 47 |
| hive-lite | hosted-ubuntu 890.2, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1060 | 162 | 0.2/1.9 | 45 | 94/6/0 | 0 | 98 | 3347.7/10.2 | 307.4 | 0.2/5.4 | 7.3/26.9 | 63/13/1/23 | - | PaC | job-min/d PaC 610, GitHub 0, either 279 |
| docs | hosted-ubuntu 106.5, hosted-macos 20.0 | 1009 | 281 | 0.6/9.0 | 7 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 71, either 51 |
| athens | hosted-ubuntu 383.2 | 914 | 74 | 2.0/17.0 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 383, either 0 |
| tuna-auth | hosted-ubuntu 404.4 | 705 | 205 | 0.2/4.5 | 13 | 98/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 280 |
| fisherman | hosted-ubuntu 465.2, hosted-ubuntu-arm 9.7 | 643 | 113 | 0.3/3.4 | 16 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 463, either 11 |
| bst-image-template | hosted-ubuntu 502.0 | 588 | 47 | 0.1/5.3 | 0 | 93/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 501, either 0 |
| tuna-mail | hosted-ubuntu 413.0 | 504 | 51 | 0.1/6.2 | 0 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 412 |
| ci | hosted-ubuntu 113.0, self:runs-on=51137026052/runner=konflux-amd64 48.0, self:runs-on=51434699741/runner=konflux-amd64 47.9 | 493 | 25 | 0.1/1.5 | 0 | 91/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 347, either 85 |
| remora | hosted-ubuntu 278.0 | 392 | 84 | 0.3/3.2 | 13 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 272, either 5 |
| blueshell | hosted-ubuntu 244.7, hosted-ubuntu-arm 21.0 | 344 | 45 | 0.1/4.0 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 57, either 208 |
| tuna-system | hosted-ubuntu 70.2, hosted-ubuntu-arm 8.2 | 334 | 70 | 1.8/14.4 | 0 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 75, either 2 |
| iso-builder | hosted-ubuntu 168.6 | 271 | 66 | 0.3/5.2 | 15 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 163, either 5 |
| .github | hosted-ubuntu 11.8 | 255 | 92 | 0.1/10.2 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 11 |
| Tavern | hosted-ubuntu 63.6 | 240 | 73 | 0.1/9.7 | 9 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 50, either 13 |
| bootc-vdi | hosted-ubuntu 202.9 | 210 | 22 | 0.1/0.5 | 0 | 68/27/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 199, either 3 |
| tuta-unofficial-sdk | hosted-ubuntu 137.8 | 207 | 27 | 0.8/7.4 | 0 | 100/0/0 | 23 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 135, either 2 |
| bst-ci | hosted-ubuntu 44.9 | 196 | 38 | 1.5/10.7 | 20 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 42, either 2 |
| tacklebox | hosted-ubuntu 112.5, hosted-ubuntu-arm 0.6, hosted-macos 0.4 | 182 | 49 | 0.1/2.4 | 17 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 65, either 48 |
| quickcast | hosted-ubuntu 61.1 | 159 | 31 | 0.2/9.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 61 |
| bluefin-cli | hosted-ubuntu 66.2, hosted-windows 20.4, hosted-macos 6.2 | 157 | 104 | 0.2/1.5 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 86, either 6 |
| proton-unofficial-sdk | hosted-ubuntu 36.8, hosted-ubuntu-arm 16.9 | 120 | 39 | 0.8/4.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 53 |
| mandelbrot | hosted-ubuntu 84.7 | 106 | 12 | 0.2/5.9 | 11 | 94/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 70, either 14 |
| gnome-extensions-store | hosted-ubuntu 57.6, hosted-ubuntu-arm 3.8 | 89 | 35 | 0.1/2.5 | 0 | 98/2/0 | 4 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 40, either 21 |
| homebrew-tap | hosted-ubuntu 23.2 | 73 | 26 | 0.4/6.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 21, either 1 |
| ccleft | hosted-ubuntu 12.6 | 49 | 21 | 0.2/6.5 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
| agents | hosted-ubuntu 8.4 | 12 | 5 | 0.2/3.0 | 0 | 93/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 8 |
