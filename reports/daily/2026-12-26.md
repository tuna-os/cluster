# Cluster report

Generated 2026-12-26T19:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-25T19:10:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 13 | 0.1 | 0.1 | 0.1 |
| last 24 h | 537 | 0.1 | 0.1 | 3.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-25T19:10:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 63 | 0.0/0.0/0.8 |
| tuna-os/gtk-office-suite | 0 | 2 | 0.0/0.0/0.0 | 213 | 0.0/0.0/2.9 |
| tuna-os/installer | 0 | 0 | - | 3 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 10 | 0.0/0.0/1.2 | 144 | 0.0/0.0/1.2 |
| tuna-os/tunaos-packages | 0 | 0 | - | 11 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 213 | 96 | 4 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 143 | 100 | 0 | 0 | 1 | 0.1/0.1 |
| tuna-os/cluster | 63 | 100 | 0 | 0 | 2 | 0.1/0.1 |
| tuna-os/tunaos-packages | 11 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 3 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

| namespace | reason | pods | oldest min |
|---|---|---|---|
| default-tenant | scheduled, starting | 2 | 0 |

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 2.1 (9%) | 6% | 7% (90 min) | 62.6 | 6.3 (10%) | 8.3 (13%) |
| karnataka | 28.0 | 8.1 (29%) | 19% | 10% (90 min) | 111.0 | 32.4 (29%) | 62.1 (56%) |

CPU requests by namespace (cores): bihar: `default-tenant` 0.9, `hive-lite` 0.8, `registry-cache` 0.3, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `default-tenant` 1.1, `flux-system` 0.4, `tekton-pipelines` 0.2, `arc-systems` 0.2, `konflux-operator` 0.1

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
| default-tenant/konflux-zot-data | karnataka | 598.8 | 915.8 | 65 | 18 |
| build-cache/sccache | bihar | 831.1 | 1903.7 | 44 | 0 |
| registry-cache/zot-build-cache | bihar | 830.9 | 1903.7 | 44 | 0 |
| registry-cache/zot-data | bihar | 831.7 | 1903.7 | 44 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 430.1 | 1861.9 | 23 | 2 |
| hive-lite/reef-data-bihar | bihar | 430.1 | 1861.9 | 23 | 2 |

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

karnataka, from `headroom.log` at 2026-12-26T19:00:34Z.

| metric | value |
|---|---|
| disk_containerd_gib | 98.4 |
| disk_du_measured_at | 2026-12-26T18:22:40Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 32.3 |
| disk_kubelet_gib | 14.8 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 188.3 |
| disk_other_2_gib | 155.2 |
| disk_other_3_gib | 66.5 |
| disk_other_4_gib | 16.9 |
| disk_other_5_gib | 10.9 |
| disk_other_gib | 440.5 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 591.8 |
| mem_available_gib | 61.6 |
| node_bihar | cpu 13%, mem 4% |
| node_karnataka | cpu 15%, mem 51% |
| psi_io_some_avg10 | 13.63 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 54 |
| var_free_gib | 183 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-26T19:00:35Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 113550.9, self:tuna-ci-24.04 281.1, self:tuna-iso-gpu 4.2 | 134175 | 13749 | 0.1/4.7 | 5 | 84/10/0 | 0 | 394 | 13251.4/519.9 | 243.9 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 112444, either 1391 |
| tunaOS | hosted-ubuntu 59499.7, hosted-ubuntu-arm 1507.1, self:tuna-iso-gpu 703.7 | 88110 | 6256 | 0.1/5.8 | 5 | 94/5/0 | 0 | 1229 | 10890.0/965.6 | 64.2 | 0.1/3.2 | 0.4/11.6 | 87/6/2/4 | 1020 | GitHub | job-min/d PaC 484, GitHub 55037, either 7034 |
| gtk-office-suite | hosted-ubuntu 15989.5, hosted-ubuntu-arm 267.2 | 36879 | 2718 | 0.1/15.9 | 0 | 89/8/0 | 0 | 1389 | 10917.4/913.0 | 57.0 | 0.1/0.5 | 1.0/9.0 | 89/10/0/2 | 100 | split | job-min/d PaC 0, GitHub 8073, either 8182 |
| tunaos-packages | hosted-ubuntu 7581.3, hosted-ubuntu-arm 5525.7, self:runs-on=50964551098/runner=chain-arm64 63.9 | 17935 | 3528 | 0.1/1.2 | 2 | 86/11/0 | 0 | 267 | 75.2/123.3 | 2.0 | 0.1/0.6 | 0.6/5.3 | 85/13/1/2 | 10 | split | job-min/d PaC 6, GitHub 3048, either 10304 |
| escape-hatch | hosted-ubuntu 10683.4, hosted-windows 2140.6, hosted-ubuntu-arm 378.3 | 17052 | 3202 | 0.2/7.9 | 4 | 91/6/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 17, GitHub 12669, either 837 |
| installer | hosted-ubuntu 2688.9, hosted-ubuntu-arm 222.6, self:tuna-iso-gpu 0.0 | 15074 | 1695 | 1.1/22.0 | 31 | 97/2/0 | 1 | 394 | 591.1/136.5 | 10.9 | 2.0/14.8 | 4.0/31.6 | 61/4/5/30 | 100 | split | job-min/d PaC 219, GitHub 1131, either 1560 |
| tromso | hosted-ubuntu 5780.5, hosted-ubuntu-arm 628.0, self:runs-on=51060224235/runner=bst-amd64 24.0 | 7551 | 286 | 0.4/10.4 | 31 | 87/12/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 6421, either 11 |
| spindle | hosted-ubuntu 2668.5, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 5690 | 656 | 1.2/13.6 | 13 | 95/3/0 | 0 | 51 | 89.7/53.6 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 185, GitHub 6, either 2481 |
| compass | hosted-ubuntu 3553.2, hosted-ubuntu-arm 150.1 | 4632 | 758 | 0.1/3.4 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 342, either 3360 |
| bootables | hosted-ubuntu 3195.0 | 4089 | 258 | 0.6/10.2 | 0 | 86/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 3069 |
| [private] | hosted-ubuntu 1912.6, hosted-macos 14.7, hosted-ubuntu-arm 13.2 | 2849 | 700 | 0.2/3.0 | 23 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1810, either 129 |
| ohio | hosted-ubuntu 1343.4, hosted-ubuntu-arm 266.2 | 2148 | 401 | 0.1/1.2 | 0 | 91/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1402, either 207 |
| brussels | hosted-ubuntu 1068.7, hosted-ubuntu-arm 128.1, self:runs-on=51057869777/runner=bst-amd64/image=ubuntu26-full-x64 10.6 | 2096 | 260 | 0.5/8.7 | 28 | 88/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1201, either 13; BuildStream base rebuild suspected: WRONG |
| docs | hosted-ubuntu 129.0, hosted-macos 15.2 | 1304 | 350 | 0.4/8.5 | 7 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 4, GitHub 76, either 63 |
| tuna-remote | hosted-ubuntu 427.1 | 1210 | 122 | 1.6/18.1 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 382, either 44 |
| hive-lite | hosted-ubuntu 984.3, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1128 | 186 | 0.2/1.4 | 47 | 94/6/0 | 0 | 126 | 2970.2/15.4 | 170.9 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 723, GitHub 0, either 261 |
| athens | hosted-ubuntu 324.8 | 796 | 66 | 2.7/17.2 | 0 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 324, either 0 |
| tuna-mail | hosted-ubuntu 747.5 | 796 | 111 | 0.1/1.1 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 747 |
| remora | hosted-ubuntu 352.5 | 722 | 117 | 1.3/10.7 | 13 | 92/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 344, either 8 |
| tuna-auth | hosted-ubuntu 345.4 | 703 | 226 | 0.3/6.3 | 13 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 295 |
| ci | hosted-ubuntu 183.6, self:runs-on=51137026052/runner=konflux-amd64 34.3, self:runs-on=51434699741/runner=konflux-amd64 34.2 | 436 | 28 | 0.1/1.1 | 0 | 86/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 400, either 25 |
| fisherman | hosted-ubuntu 342.3, hosted-ubuntu-arm 5.2 | 433 | 70 | 0.1/3.1 | 14 | 92/8/0 | 7 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 342, either 5 |
| iso-builder | hosted-ubuntu 142.5, hosted-windows 43.4, hosted-macos 19.5 | 398 | 228 | 0.1/4.2 | 23 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 189, either 16 |
| bst-image-template | hosted-ubuntu 324.9 | 397 | 58 | 0.1/4.4 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 323, either 0 |
| tacklebox | hosted-ubuntu 218.3, hosted-ubuntu-arm 1.1, hosted-macos 1.0 | 384 | 74 | 0.2/6.0 | 25 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 163, either 57 |
| blueshell | hosted-ubuntu 275.0, hosted-ubuntu-arm 25.2 | 369 | 55 | 0.1/2.8 | 0 | 88/12/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 71, either 228 |
| bluefin-cli | hosted-ubuntu 130.8, hosted-windows 37.9, hosted-macos 12.6 | 311 | 198 | 0.1/2.4 | 36 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 168, either 12 |
| Tavern | hosted-ubuntu 95.6 | 213 | 133 | 0.1/0.9 | 11 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 72, either 22 |
| bootc-vdi | hosted-ubuntu 201.4 | 208 | 21 | 0.1/0.5 | 0 | 67/28/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 156, either 44 |
| tuna-system | hosted-ubuntu 70.3, hosted-ubuntu-arm 7.4 | 200 | 75 | 0.1/7.4 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 74, either 2 |
| tuta-unofficial-sdk | hosted-ubuntu 156.8 | 185 | 54 | 0.1/2.0 | 0 | 97/3/0 | 9 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 153, either 3 |
| bst-ci | hosted-ubuntu 41.4 | 143 | 39 | 0.8/7.3 | 23 | 84/16/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 38, either 2 |
| .github | hosted-ubuntu 22.1 | 130 | 167 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 22 |
| quickcast | hosted-ubuntu 62.7 | 127 | 31 | 0.1/7.3 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 62 |
| homebrew-tap | hosted-ubuntu 28.7 | 109 | 36 | 0.1/5.7 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 26, either 2 |
| mandelbrot | hosted-ubuntu 60.0 | 80 | 10 | 0.3/6.3 | 11 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 47, either 12 |
| proton-unofficial-sdk | hosted-ubuntu 35.5, hosted-ubuntu-arm 13.0 | 66 | 42 | 0.1/1.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 48 |
| gnome-extensions-store | hosted-ubuntu 39.6, hosted-ubuntu-arm 4.0 | 62 | 26 | 0.1/2.5 | 0 | 98/2/0 | 6 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 28, either 15 |
| ccleft | hosted-ubuntu 20.2 | 57 | 35 | 0.1/3.9 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 20 |
| flatpak-index | hosted-ubuntu 3.6 | 31 | 26 | 0.2/2.3 | 18 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 3 |
