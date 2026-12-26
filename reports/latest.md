# Cluster report

Generated 2026-12-26T02:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

| finding | issue | section |
|---|---|---|
| ResourceQuota hive-lite/hive-lite at its ceiling (persistentvolumeclaims) | [tuna-os/cluster#145](https://github.com/tuna-os/cluster/issues/145) | [Quota](#quota) |
| Disk root on karnataka 71% full | [tuna-os/cluster#148](https://github.com/tuna-os/cluster/issues/148) | [Nodes](#nodes) |
| Disk tuna-ci-scratch on karnataka 71% full | [tuna-os/cluster#157](https://github.com/tuna-os/cluster/issues/157) | [Nodes](#nodes) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-25T02:07:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 23 | 0.1 | 0.1 | 1.2 |
| last 24 h | 550 | 0.1 | 0.1 | 2.7 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-25T02:07:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 5 | 0.0/0.0/0.0 | 26 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 10 | 0.0/0.0/0.0 | 186 | 0.0/0.0/0.6 |
| tuna-os/installer | 0 | 0 | - | 4 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 3 | 0.0/0.0/0.0 | 134 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 0 | - | 39 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 198 | 95 | 5 | 0 | 1 | 0.1/0.1 |
| tuna-os/tunaOS | 154 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 40 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 26 | 100 | 0 | 0 | 2 | 0.1/0.1 |
| tuna-os/installer | 4 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 3.7 (16%) | 23% | 27% (90 min) | 62.6 | 9.3 (15%) | 5.4 (9%) |
| karnataka | 28.0 | 11.2 (40%) | 28% | 27% (90 min) | 111.0 | 46.5 (42%) | 47.4 (43%) |

CPU requests by namespace (cores): bihar: `hive-lite` 3.2, `registry-cache` 0.3, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `tuna-ci` 4.0, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | persistentvolumeclaims | 4 | 4 | 100 |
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
| default-tenant/konflux-zot-data | karnataka | 653.2 | 915.8 | 71 | 15 |
| tuna-ci/tuna-iso-gpu-runner-8vdp6-containers-root | karnataka | 652.4 | 915.8 | 71 | 15 |
| tuna-ci/tuna-iso-gpu-runner-8vdp6-containers-runner | karnataka | 652.4 | 915.8 | 71 | 15 |
| tuna-ci/tuna-iso-gpu-runner-8vdp6-work | karnataka | 652.4 | 915.8 | 71 | 15 |
| build-cache/sccache | bihar | 818.0 | 1903.7 | 43 | 0 |
| registry-cache/zot-build-cache | bihar | 818.0 | 1903.7 | 43 | 0 |
| registry-cache/zot-data | bihar | 818.0 | 1903.7 | 43 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 395.8 | 1861.9 | 21 | 1 |
| hive-lite/reef-data-bihar | bihar | 395.8 | 1861.9 | 21 | 1 |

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

karnataka, from `headroom.log` at 2026-12-26T01:57:00Z.

| metric | value |
|---|---|
| mem_available_gib | 60.6 |
| node_bihar | cpu 22%, mem 7% |
| node_karnataka | cpu 15%, mem 47% |
| psi_io_some_avg10 | 0.01 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 54 |
| var_free_gib | 182 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-26T02:00:07Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 103949.0, self:tuna-ci-24.04 257.9, self:tuna-iso-gpu 3.7 | 122457 | 12327 | 0.2/5.6 | 5 | 83/10/0 | 0 | 394 | 13212.8/576.3 | 219.4 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 103079, either 1131 |
| tunaOS | hosted-ubuntu 50950.8, hosted-ubuntu-arm 1394.4, self:tuna-iso-gpu 632.3 | 91969 | 5626 | 0.2/14.1 | 4 | 89/9/0 | 0 | 1087 | 10914.2/970.8 | 65.7 | 0.1/4.0 | 0.5/13.0 | 85/7/3/5 | 1020 | GitHub | job-min/d PaC 479, GitHub 46686, either 6632 |
| gtk-office-suite | hosted-ubuntu 14233.6, hosted-ubuntu-arm 335.1 | 61344 | 2592 | 0.4/39.8 | 0 | 81/17/0 | 0 | 1227 | 10046.2/908.3 | 53.6 | 0.1/0.6 | 1.1/9.6 | 88/10/0/2 | 100 | GitHub | job-min/d PaC 0, GitHub 7764, either 6804 |
| installer | hosted-ubuntu 2867.2, hosted-ubuntu-arm 227.8, self:tuna-iso-gpu 0.0 | 41513 | 1767 | 1.5/53.3 | 31 | 99/1/0 | 1 | 391 | 655.1/150.1 | 11.0 | 2.0/14.8 | 4.1/31.7 | 61/4/5/30 | 100 | split | job-min/d PaC 245, GitHub 1422, either 1426 |
| tunaos-packages | hosted-ubuntu 6730.5, hosted-ubuntu-arm 5473.3, self:runs-on=50964551098/runner=chain-arm64 69.7 | 25977 | 3420 | 0.1/2.2 | 3 | 87/10/0 | 0 | 260 | 83.3/133.1 | 2.1 | 0.1/0.6 | 0.7/5.3 | 85/13/1/2 | 10 | split | job-min/d PaC 6, GitHub 1733, either 10671 |
| escape-hatch | hosted-ubuntu 10710.7, hosted-windows 1945.1, hosted-ubuntu-arm 558.4 | 17342 | 3120 | 0.2/9.1 | 4 | 93/5/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 13, GitHub 12692, either 830 |
| compass | hosted-ubuntu 3727.1, hosted-ubuntu-arm 142.5 | 12639 | 790 | 0.8/50.3 | 0 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 379, either 3490 |
| tromso | hosted-ubuntu 6587.5, hosted-ubuntu-arm 628.0 | 10721 | 278 | 0.5/25.1 | 30 | 86/12/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 7204, either 10 |
| .github | hosted-ubuntu 23.0 | 9358 | 185 | 63.5/98.6 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 23 |
| ohio | hosted-ubuntu 1358.3, hosted-ubuntu-arm 266.2 | 6668 | 416 | 0.1/3.9 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1455, either 169 |
| brussels | hosted-ubuntu 1681.6, hosted-ubuntu-arm 128.1, self:runs-on=51039172911/runner=bst-amd64 7.8 | 6411 | 312 | 1.3/35.4 | 32 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1737, either 80 |
| spindle | hosted-ubuntu 2535.1, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 6256 | 609 | 0.6/19.1 | 14 | 95/3/0 | 0 | 51 | 99.4/59.4 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 282, GitHub 19, either 2238 |
| docs | hosted-ubuntu 109.2, hosted-macos 4.0 | 5106 | 294 | 0.7/66.2 | 7 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 3, GitHub 53, either 56 |
| bootables | hosted-ubuntu 3161.7 | 4080 | 254 | 0.7/10.3 | 0 | 86/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 3036 |
| remora | hosted-ubuntu 323.0 | 3542 | 133 | 12.1/95.1 | 15 | 89/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 312, either 10 |
| iso-builder | hosted-ubuntu 135.1, hosted-windows 74.3, hosted-macos 24.8 | 2736 | 201 | 0.8/77.4 | 23 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 214, either 19 |
| [private] | hosted-ubuntu 1644.0, hosted-macos 31.4, hosted-ubuntu-arm 24.9 | 2670 | 630 | 0.1/3.5 | 25 | 93/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1462, either 238 |
| bluefin-cli | hosted-ubuntu 172.5, hosted-windows 42.3, hosted-macos 16.8 | 1824 | 254 | 0.5/12.6 | 38 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 218, either 12 |
| hive-lite | hosted-ubuntu 328.7, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1743 | 163 | 0.1/9.5 | 0 | 100/0/0 | 0 | 126 | 2909.8/17.1 | 151.1 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | split | job-min/d PaC 0, GitHub 0, either 329 |
| blueshell | hosted-ubuntu 291.1, hosted-ubuntu-arm 33.6 | 1664 | 76 | 0.1/68.5 | 0 | 87/12/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 95, either 228 |
| quickcast | hosted-ubuntu 80.6 | 1619 | 33 | 34.2/81.3 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 80 |
| tacklebox | hosted-ubuntu 307.5, hosted-macos 1.1, hosted-ubuntu-arm 1.1 | 1575 | 92 | 2.8/50.1 | 30 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 248, either 61 |
| tuna-mail | hosted-ubuntu 870.1 | 1574 | 127 | 0.1/12.0 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 870 |
| bst-ci | hosted-ubuntu 52.2 | 1486 | 60 | 8.8/69.9 | 23 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 47, either 4 |
| homebrew-tap | hosted-ubuntu 53.4 | 1329 | 64 | 6.0/55.2 | 0 | 87/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 49, either 3 |
| bst-image-template | hosted-ubuntu 343.0 | 1270 | 65 | 0.3/57.3 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 341, either 0 |
| tuna-remote | hosted-ubuntu 477.8 | 1072 | 144 | 1.0/12.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 438, either 38 |
| tuna-auth | hosted-ubuntu 351.4 | 994 | 243 | 0.1/4.7 | 15 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 301 |
| ccleft | hosted-ubuntu 25.3 | 830 | 44 | 0.1/75.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 25 |
| fisherman | hosted-ubuntu 334.5, hosted-ubuntu-arm 5.5 | 789 | 71 | 0.1/7.6 | 14 | 92/8/0 | 7 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 334, either 5 |
| tuta-unofficial-sdk | hosted-ubuntu 121.6 | 713 | 70 | 0.2/24.7 | 0 | 98/2/0 | 6 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 117, either 4 |
| athens | hosted-ubuntu 213.9 | 565 | 47 | 7.4/19.1 | 0 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 213, either 0 |
| tuna-system | hosted-ubuntu 66.8, hosted-ubuntu-arm 7.9 | 484 | 74 | 0.1/20.9 | 0 | 91/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 71, either 2 |
| branding | hosted-ubuntu 2.0 | 464 | 14 | 5.9/94.6 | 17 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 1 |
| flatpak-index | hosted-ubuntu 3.6 | 418 | 28 | 1.0/69.2 | 18 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 3 |
| ci | hosted-ubuntu 180.0, self:runs-on=51137026052/runner=konflux-amd64 34.3, self:runs-on=51434699741/runner=konflux-amd64 34.2 | 403 | 25 | 0.3/1.9 | 0 | 84/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 361, either 25 |
| proton-unofficial-sdk | hosted-ubuntu 29.7, hosted-ubuntu-arm 11.0 | 358 | 37 | 0.3/5.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 40 |
| Tavern | hosted-ubuntu 92.0 | 282 | 128 | 0.1/3.2 | 11 | 88/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 70, either 21 |
| scoop-bucket | hosted-ubuntu 2.6 | 192 | 15 | 2.2/55.0 | 0 | 79/21/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
| mandelbrot | hosted-ubuntu 72.9 | 150 | 13 | 1.2/13.3 | 12 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 59, either 13 |
