# Cluster report

Generated 2026-12-26T09:37:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

| finding | issue | section |
|---|---|---|
| k3s on aws-utah restarted 2 times in 24h | [tuna-os/cluster#187](https://github.com/tuna-os/cluster/issues/187) | [k3s restarts](#k3s-restarts) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-25T09:48:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 27 | 0.1 | 0.1 | 0.2 |
| last 24 h | 579 | 0.1 | 0.1 | 3.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-25T09:48:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 5 | 0.0/0.0/0.0 | 47 | 0.0/0.0/0.8 |
| tuna-os/gtk-office-suite | 0 | 7 | 0.0/0.0/0.0 | 227 | 0.0/0.0/0.6 |
| tuna-os/installer | 0 | 0 | - | 2 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 8 | 0.0/0.0/0.1 | 145 | 0.0/0.0/0.1 |
| tuna-os/tunaos-packages | 0 | 2 | 0.0/0.0/0.0 | 30 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 227 | 96 | 4 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 144 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 47 | 100 | 0 | 0 | 2 | 0.1/0.1 |
| tuna-os/tunaos-packages | 30 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 2 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| aws-utah | 15.0 | 0.0 (0%) | 0% | 28% (90 min) | 119.1 | 0.0 (0%) | 4.3 (4%) |
| bihar | 24.0 | 2.7 (11%) | 21% | 25% (90 min) | 62.6 | 7.3 (12%) | 4.9 (8%) |
| karnataka | 28.0 | 7.3 (26%) | 43% | 31% (90 min) | 111.0 | 30.6 (28%) | 50.3 (45%) |

CPU requests by namespace (cores): aws-utah: ; bihar: `hive-lite` 2.2, `registry-cache` 0.3, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `flux-system` 0.4, `default-tenant` 0.3, `tekton-pipelines` 0.2, `arc-systems` 0.2, `konflux-operator` 0.1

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
| default-tenant/konflux-zot-data | karnataka | 711.7 | 915.8 | 78 | 18 |
| build-cache/sccache | bihar | 831.3 | 1903.7 | 44 | 0 |
| registry-cache/zot-build-cache | bihar | 830.9 | 1903.7 | 44 | 0 |
| registry-cache/zot-data | bihar | 830.8 | 1903.7 | 44 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 427.2 | 1861.9 | 23 | 1 |
| hive-lite/reef-data-bihar | bihar | 427.2 | 1861.9 | 23 | 1 |

## Pods

None.

## Flux

12 Ready, 0 not Ready, 1 suspended (private-repository objects not counted).

## k3s restarts

k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.

| node | starts 24 h | last start | bad conditions |
|---|---|---|---|
| aws-utah | 2 | 2026-12-26T08:51:00Z | - |
| bihar | 0 | - | - |
| karnataka | 0 | - | - |

## Host

karnataka, from `headroom.log` at 2026-12-26T09:28:18Z.

| metric | value |
|---|---|
| disk_containerd_gib | 98.2 |
| disk_du_measured_at | 2026-12-26T08:06:20Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 30.2 |
| disk_kubelet_gib | 14.8 |
| disk_local_path_gib | 1.9 |
| disk_other_gib | 567.0 |
| disk_used_gib | 716.0 |
| mem_available_gib | 61.3 |
| node_aws-utah | cpu 54%, mem 4% |
| node_bihar | cpu 30%, mem 12% |
| node_karnataka | cpu 29%, mem 43% |
| psi_io_some_avg10 | 3.78 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 54 |
| var_free_gib | 185 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-26T09:01:58Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 109054.1, self:tuna-ci-24.04 267.9, self:tuna-iso-gpu 3.9 | 150592 | 13237 | 0.2/6.5 | 5 | 84/10/0 | 0 | 394 | 13229.7/551.6 | 229.5 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 108084, either 1241 |
| tunaOS | hosted-ubuntu 58474.4, hosted-ubuntu-arm 1435.4, self:tuna-iso-gpu 657.1 | 117740 | 5834 | 0.2/13.9 | 4 | 94/5/0 | 0 | 1127 | 10903.3/959.3 | 66.1 | 0.1/3.6 | 0.4/12.6 | 86/7/2/5 | 1020 | GitHub | job-min/d PaC 506, GitHub 54278, either 6603 |
| gtk-office-suite | hosted-ubuntu 13789.6, hosted-ubuntu-arm 345.8 | 62890 | 2751 | 0.1/36.8 | 0 | 79/19/0 | 0 | 1306 | 10448.8/928.7 | 54.7 | 0.1/0.5 | 1.0/9.3 | 88/10/0/2 | 100 | split | job-min/d PaC 0, GitHub 7049, either 7085 |
| installer | hosted-ubuntu 2708.8, hosted-ubuntu-arm 227.1, self:tuna-iso-gpu 0.0 | 35968 | 1720 | 1.5/51.5 | 31 | 99/1/0 | 1 | 391 | 627.0/143.7 | 11.0 | 2.0/14.8 | 4.1/31.7 | 61/4/5/30 | 100 | split | job-min/d PaC 239, GitHub 1251, either 1444 |
| tunaos-packages | hosted-ubuntu 6282.1, hosted-ubuntu-arm 5048.7, self:runs-on=50964551098/runner=chain-arm64 69.7 | 23802 | 3176 | 0.1/2.2 | 3 | 88/9/0 | 0 | 263 | 79.8/128.8 | 2.1 | 0.1/0.6 | 0.7/5.3 | 85/13/1/2 | 10 | split | job-min/d PaC 6, GitHub 2418, either 9113 |
| escape-hatch | hosted-ubuntu 10551.6, hosted-windows 1932.2, hosted-ubuntu-arm 372.6 | 20303 | 3079 | 0.2/10.4 | 5 | 91/7/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 17, GitHub 12330, either 829 |
| compass | hosted-ubuntu 3659.2, hosted-ubuntu-arm 155.1 | 10763 | 782 | 0.5/33.2 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 349, either 3465 |
| spindle | hosted-ubuntu 2758.3, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 9784 | 677 | 1.9/25.7 | 13 | 93/5/0 | 0 | 51 | 95.1/56.8 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 174, GitHub 6, either 2581 |
| tromso | hosted-ubuntu 6312.0, hosted-ubuntu-arm 628.0 | 9117 | 280 | 0.5/14.3 | 30 | 86/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 6928, either 11 |
| brussels | hosted-ubuntu 1550.5, hosted-ubuntu-arm 128.1, self:runs-on=51039172911/runner=bst-amd64 7.8 | 5427 | 297 | 1.1/23.3 | 30 | 93/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1672, either 14; BuildStream base rebuild suspected: WRONG |
| ohio | hosted-ubuntu 1378.8, hosted-ubuntu-arm 266.2 | 5131 | 416 | 0.1/2.7 | 0 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1454, either 190 |
| bootables | hosted-ubuntu 3186.4 | 4126 | 257 | 0.7/10.3 | 0 | 86/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 3061 |
| [private] | hosted-ubuntu 1871.2, hosted-macos 20.2, hosted-ubuntu-arm 18.7 | 3849 | 702 | 0.2/3.8 | 25 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1851, either 58 |
| docs | hosted-ubuntu 125.2, hosted-macos 11.3 | 3287 | 338 | 0.6/31.7 | 7 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 4, GitHub 74, either 57 |
| .github | hosted-ubuntu 22.4 | 3080 | 179 | 0.4/61.0 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 22 |
| remora | hosted-ubuntu 350.0 | 2331 | 130 | 6.1/47.4 | 15 | 89/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 340, either 9 |
| tuna-mail | hosted-ubuntu 822.9 | 2037 | 121 | 0.1/33.1 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 822 |
| iso-builder | hosted-ubuntu 128.0, hosted-windows 58.5, hosted-macos 22.0 | 1542 | 198 | 0.3/42.0 | 23 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 190, either 17 |
| tuna-auth | hosted-ubuntu 361.9 | 1513 | 244 | 0.3/6.8 | 13 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 311 |
| tacklebox | hosted-ubuntu 292.7, hosted-ubuntu-arm 1.1, hosted-macos 1.0 | 1471 | 89 | 2.3/29.4 | 29 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 234, either 61 |
| tuna-remote | hosted-ubuntu 440.4 | 1468 | 126 | 2.0/22.7 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 396, either 44 |
| blueshell | hosted-ubuntu 299.8, hosted-ubuntu-arm 29.9 | 1276 | 68 | 0.1/48.0 | 0 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 84, either 245 |
| hive-lite | hosted-ubuntu 982.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1115 | 175 | 0.2/1.5 | 51 | 94/6/0 | 0 | 126 | 2936.3/16.4 | 159.3 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 738, GitHub 0, either 245 |
| bluefin-cli | hosted-ubuntu 129.6, hosted-windows 34.0, hosted-macos 12.5 | 984 | 198 | 0.3/10.0 | 37 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 163, either 12 |
| homebrew-tap | hosted-ubuntu 52.0 | 941 | 61 | 1.6/43.5 | 0 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 48, either 3 |
| quickcast | hosted-ubuntu 75.3 | 875 | 33 | 3.7/70.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 75 |
| athens | hosted-ubuntu 267.1 | 701 | 59 | 5.7/17.7 | 0 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 267, either 0 |
| fisherman | hosted-ubuntu 372.2, hosted-ubuntu-arm 5.3 | 669 | 73 | 0.2/4.6 | 13 | 92/8/0 | 7 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 372, either 5 |
| bst-ci | hosted-ubuntu 45.8 | 647 | 51 | 1.7/30.4 | 25 | 87/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 41, either 4 |
| bst-image-template | hosted-ubuntu 343.4 | 575 | 59 | 0.1/8.6 | 0 | 96/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 342, either 0 |
| tuta-unofficial-sdk | hosted-ubuntu 177.1 | 435 | 61 | 0.1/4.6 | 0 | 97/3/0 | 8 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 173, either 3 |
| ci | hosted-ubuntu 180.1, self:runs-on=51137026052/runner=konflux-amd64 34.3, self:runs-on=51434699741/runner=konflux-amd64 34.2 | 423 | 25 | 0.3/1.9 | 0 | 85/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 381, either 25 |
| ccleft | hosted-ubuntu 21.9 | 214 | 38 | 0.1/9.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 21 |
| Tavern | hosted-ubuntu 92.1 | 208 | 128 | 0.1/1.0 | 11 | 88/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 70, either 21 |
| tuna-system | hosted-ubuntu 68.9, hosted-ubuntu-arm 7.2 | 196 | 73 | 0.1/7.4 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 73, either 2 |
| mandelbrot | hosted-ubuntu 72.9 | 150 | 13 | 1.2/13.3 | 12 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 59, either 13 |
| bootc-vdi | hosted-ubuntu 121.7 | 126 | 12 | 0.1/0.7 | 0 | 69/27/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 106, either 15 |
| proton-unofficial-sdk | hosted-ubuntu 35.4, hosted-ubuntu-arm 13.0 | 116 | 42 | 0.1/1.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 48 |
| scoop-bucket | hosted-ubuntu 2.2 | 69 | 12 | 0.2/10.3 | 0 | 75/25/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
| gnome-extensions-store | hosted-ubuntu 39.8, hosted-ubuntu-arm 4.0 | 68 | 26 | 0.1/2.8 | 0 | 98/2/0 | 6 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 28, either 15 |
