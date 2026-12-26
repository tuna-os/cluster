# Cluster report

Generated 2026-12-26T12:37:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 80% full | [tuna-os/cluster#198](https://github.com/tuna-os/cluster/issues/198) | [Nodes](#nodes) |
| Disk tuna-ci-scratch on karnataka 80% full | [tuna-os/cluster#199](https://github.com/tuna-os/cluster/issues/199) | [Nodes](#nodes) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-25T12:40:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 27 | 0.1 | 0.1 | 0.9 |
| last 24 h | 581 | 0.1 | 0.1 | 3.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-25T12:40:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 60 | 0.0/0.0/0.8 |
| tuna-os/gtk-office-suite | 0 | 12 | 0.0/1.6/2.9 | 221 | 0.0/0.0/2.9 |
| tuna-os/installer | 0 | 1 | 0.0/0.0/0.0 | 4 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 6 | 0.0/0.0/0.0 | 147 | 0.0/0.0/0.1 |
| tuna-os/tunaos-packages | 0 | 1 | 0.0/0.0/0.0 | 27 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 222 | 95 | 5 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 146 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 60 | 100 | 0 | 0 | 2 | 0.1/0.1 |
| tuna-os/tunaos-packages | 27 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 4 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| aws-utah | 15.0 | 0.0 (0%) | 4% | 4% (90 min) | 119.8 | 0.0 (0%) | 4.7 (4%) |
| bihar | 24.0 | 4.4 (18%) | 33% | 25% (90 min) | 62.6 | 10.8 (17%) | 7.6 (12%) |
| karnataka | 28.0 | 11.3 (40%) | 14% | 22% (90 min) | 111.0 | 46.6 (42%) | 56.0 (50%) |

CPU requests by namespace (cores): aws-utah: `konflux-scratch` 0.0; bihar: `hive-lite` 3.2, `default-tenant` 0.7, `registry-cache` 0.3, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `tuna-ci` 4.0, `flux-system` 0.4, `default-tenant` 0.3, `tekton-pipelines` 0.2, `arc-systems` 0.2

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 7 | 24 | 29 |
| hive-lite/hive-lite | requests.cpu | 3250m | 8 | 41 |
| hive-lite/hive-lite | requests.memory | 6.2 GiB | 16.0 GiB | 39 |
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
| default-tenant/konflux-zot-data | karnataka | 732.9 | 915.8 | 80 | 16 |
| tuna-ci/tuna-iso-gpu-runner-qxn7h-containers-root | karnataka | 735.0 | 915.8 | 80 | 16 |
| tuna-ci/tuna-iso-gpu-runner-qxn7h-containers-runner | karnataka | 735.0 | 915.8 | 80 | 16 |
| tuna-ci/tuna-iso-gpu-runner-qxn7h-work | karnataka | 735.0 | 915.8 | 80 | 16 |
| build-cache/sccache | bihar | 829.6 | 1903.7 | 44 | 0 |
| registry-cache/zot-build-cache | bihar | 829.6 | 1903.7 | 44 | 0 |
| registry-cache/zot-data | bihar | 829.6 | 1903.7 | 44 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 422.9 | 1861.9 | 23 | 1 |
| hive-lite/reef-data-bihar | bihar | 422.9 | 1861.9 | 23 | 1 |

## Pods

None.

## Flux

12 Ready, 0 not Ready, 1 suspended (private-repository objects not counted).

## k3s restarts

k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.

| node | starts 24 h | last start | bad conditions |
|---|---|---|---|
| aws-utah | 1 | 2026-12-26T12:08:00Z | - |
| bihar | 0 | - | - |
| karnataka | 0 | - | - |

## Host

karnataka, from `headroom.log` at 2026-12-26T12:28:54Z.

| metric | value |
|---|---|
| disk_containerd_gib | 98.5 |
| disk_du_measured_at | 2026-12-26T12:25:31Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 38.8 |
| disk_kubelet_gib | 14.7 |
| disk_local_path_gib | 1.9 |
| disk_other_gib | 547.6 |
| disk_pool_gib | 33.2 |
| disk_used_gib | 738.5 |
| mem_available_gib | 59.8 |
| node_aws-utah | cpu 26%, mem 4% |
| node_bihar | cpu 14%, mem 8% |
| node_karnataka | cpu 27%, mem 43% |
| psi_io_some_avg10 | 1.00 |
| psi_mem_some_avg10 | 0.02 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 54 |
| var_free_gib | 185 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-26T12:00:00Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 125665.4, self:tuna-ci-24.04 272.5, self:tuna-iso-gpu 4.0 | 157998 | 14465 | 0.2/5.7 | 4 | 84/10/0 | 0 | 394 | 13236.4/541.8 | 233.8 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 124663, either 1278 |
| tunaOS | hosted-ubuntu 57967.3, hosted-ubuntu-arm 1465.1, self:tuna-iso-gpu 670.2 | 114738 | 5915 | 0.2/12.6 | 4 | 93/5/0 | 0 | 1157 | 10899.0/963.3 | 65.5 | 0.1/3.6 | 0.4/12.2 | 86/7/2/5 | 1020 | GitHub | job-min/d PaC 521, GitHub 53668, either 6742 |
| gtk-office-suite | hosted-ubuntu 12512.8, hosted-ubuntu-arm 349.4 | 52916 | 2688 | 0.1/34.1 | 0 | 83/15/0 | 0 | 1326 | 10585.3/925.5 | 55.5 | 0.1/0.5 | 1.0/9.2 | 88/10/0/2 | 100 | GitHub | job-min/d PaC 0, GitHub 6651, either 6210 |
| installer | hosted-ubuntu 2505.2, hosted-ubuntu-arm 228.0, self:tuna-iso-gpu 0.0 | 21961 | 1625 | 1.3/34.1 | 30 | 99/1/0 | 1 | 392 | 615.9/141.5 | 10.9 | 2.0/14.8 | 4.1/31.6 | 61/4/5/30 | 100 | split | job-min/d PaC 236, GitHub 1077, either 1418 |
| tunaos-packages | hosted-ubuntu 6299.7, hosted-ubuntu-arm 5063.1, self:runs-on=50964551098/runner=chain-arm64 69.7 | 20496 | 3222 | 0.1/1.7 | 3 | 88/9/0 | 0 | 267 | 78.4/128.5 | 2.0 | 0.1/0.6 | 0.6/5.3 | 85/13/1/2 | 10 | split | job-min/d PaC 6, GitHub 2415, either 9148 |
| escape-hatch | hosted-ubuntu 10450.9, hosted-windows 1925.9, hosted-ubuntu-arm 372.6 | 16854 | 3016 | 0.2/8.6 | 5 | 91/7/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 17, GitHub 12230, either 821 |
| tromso | hosted-ubuntu 5915.2, hosted-ubuntu-arm 628.0 | 7987 | 280 | 0.5/12.5 | 29 | 86/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 6531, either 11 |
| compass | hosted-ubuntu 3650.0, hosted-ubuntu-arm 151.5 | 7040 | 772 | 0.3/6.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 348, either 3452 |
| spindle | hosted-ubuntu 2635.1, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 6973 | 670 | 1.4/19.8 | 14 | 95/2/0 | 0 | 51 | 93.5/55.8 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 258, GitHub 6, either 2374 |
| bootables | hosted-ubuntu 3195.0 | 4089 | 258 | 0.6/10.2 | 0 | 86/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 3069 |
| brussels | hosted-ubuntu 1369.1, hosted-ubuntu-arm 128.1, self:runs-on=51039172911/runner=bst-amd64 7.8 | 3691 | 266 | 1.1/16.4 | 26 | 91/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1491, either 13; BuildStream base rebuild suspected: WRONG |
| ohio | hosted-ubuntu 1344.8, hosted-ubuntu-arm 266.2 | 3056 | 372 | 0.1/1.6 | 0 | 91/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1421, either 189 |
| [private] | hosted-ubuntu 1778.9, hosted-macos 14.2, hosted-ubuntu-arm 12.7 | 2681 | 669 | 0.2/3.1 | 23 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1733, either 72 |
| remora | hosted-ubuntu 357.9 | 1666 | 128 | 3.9/42.8 | 12 | 86/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 347, either 9 |
| tuna-mail | hosted-ubuntu 811.8 | 1651 | 119 | 0.1/27.9 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 811 |
| .github | hosted-ubuntu 22.4 | 1537 | 176 | 0.1/41.2 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 22 |
| docs | hosted-ubuntu 109.4, hosted-macos 11.3 | 1303 | 298 | 0.4/12.1 | 6 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 2, GitHub 65, either 51 |
| tuna-remote | hosted-ubuntu 425.4 | 1263 | 124 | 1.6/18.1 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 381, either 44 |
| tacklebox | hosted-ubuntu 259.3, hosted-ubuntu-arm 1.1, hosted-macos 1.0 | 1145 | 86 | 1.7/24.2 | 29 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 200, either 60 |
| hive-lite | hosted-ubuntu 972.3, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1104 | 174 | 0.2/1.5 | 51 | 94/6/0 | 0 | 126 | 2946.8/16.1 | 162.7 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 724, GitHub 0, either 247 |
| tuna-auth | hosted-ubuntu 357.0 | 825 | 238 | 0.3/6.3 | 13 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 306 |
| homebrew-tap | hosted-ubuntu 50.2 | 815 | 59 | 2.2/40.0 | 0 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 46, either 3 |
| iso-builder | hosted-ubuntu 123.7, hosted-windows 42.8, hosted-macos 17.8 | 801 | 199 | 0.1/10.7 | 22 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 166, either 17 |
| athens | hosted-ubuntu 285.5 | 725 | 61 | 4.5/17.6 | 0 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 285, either 0 |
| bluefin-cli | hosted-ubuntu 138.1, hosted-windows 35.8, hosted-macos 13.0 | 699 | 208 | 0.2/6.0 | 37 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 174, either 12 |
| blueshell | hosted-ubuntu 261.7, hosted-ubuntu-arm 27.6 | 677 | 63 | 0.1/30.0 | 0 | 85/15/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 78, either 210 |
| bst-image-template | hosted-ubuntu 337.2 | 461 | 59 | 0.1/7.4 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 336, either 0 |
| fisherman | hosted-ubuntu 342.4, hosted-ubuntu-arm 5.2 | 438 | 70 | 0.1/3.1 | 14 | 92/8/0 | 7 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 342, either 5 |
| ci | hosted-ubuntu 180.1, self:runs-on=51137026052/runner=konflux-amd64 34.3, self:runs-on=51434699741/runner=konflux-amd64 34.2 | 432 | 26 | 0.3/1.9 | 0 | 85/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 390, either 25 |
| bst-ci | hosted-ubuntu 53.8 | 428 | 51 | 2.3/20.5 | 23 | 84/16/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 50, either 3 |
| tuta-unofficial-sdk | hosted-ubuntu 172.0 | 309 | 59 | 0.1/5.0 | 0 | 97/3/0 | 9 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 168, either 3 |
| Tavern | hosted-ubuntu 95.6 | 213 | 133 | 0.1/0.9 | 11 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 72, either 22 |
| tuna-system | hosted-ubuntu 70.3, hosted-ubuntu-arm 7.4 | 200 | 75 | 0.1/7.4 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 74, either 2 |
| quickcast | hosted-ubuntu 64.4 | 193 | 32 | 0.1/12.9 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 64 |
| bootc-vdi | hosted-ubuntu 153.1 | 159 | 16 | 0.1/0.6 | 0 | 69/27/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 122, either 30 |
| mandelbrot | hosted-ubuntu 73.0 | 145 | 13 | 1.2/12.5 | 12 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 59, either 13 |
| ccleft | hosted-ubuntu 20.9 | 102 | 36 | 0.1/6.5 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 20 |
| gnome-extensions-store | hosted-ubuntu 39.8, hosted-ubuntu-arm 4.0 | 68 | 26 | 0.1/2.8 | 0 | 98/2/0 | 6 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 28, either 15 |
| proton-unofficial-sdk | hosted-ubuntu 35.5, hosted-ubuntu-arm 13.0 | 66 | 42 | 0.1/1.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 48 |
| scoop-bucket | hosted-ubuntu 2.2 | 62 | 12 | 0.2/8.8 | 0 | 76/24/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
