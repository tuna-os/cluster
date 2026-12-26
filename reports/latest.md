# Cluster report

Generated 2026-12-26T01:37:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

| finding | issue | section |
|---|---|---|
| ResourceQuota hive-lite/hive-lite at its ceiling (persistentvolumeclaims) | [tuna-os/cluster#145](https://github.com/tuna-os/cluster/issues/145) | [Quota](#quota) |
| Disk root on karnataka 70% full | [tuna-os/cluster#148](https://github.com/tuna-os/cluster/issues/148) | [Nodes](#nodes) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-25T01:42:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 16 | 0.1 | 0.2 | 1.2 |
| last 24 h | 551 | 0.1 | 0.1 | 2.7 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-25T01:53:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 5 | 0.0/0.0/0.0 | 24 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 4 | 0.0/0.0/0.0 | 177 | 0.0/0.0/0.6 |
| tuna-os/installer | 0 | 0 | - | 4 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 5 | 0.0/0.0/0.0 | 133 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 0 | - | 41 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 195 | 95 | 5 | 0 | 1 | 0.1/0.1 |
| tuna-os/tunaOS | 155 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 41 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 24 | 100 | 0 | 0 | 2 | 0.1/0.2 |
| tuna-os/installer | 4 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 3.7 (16%) | 41% | 24% (90 min) | 62.6 | 9.3 (15%) | 15.0 (24%) |
| karnataka | 28.0 | 7.2 (26%) | 22% | 33% (90 min) | 111.0 | 30.5 (27%) | 52.1 (47%) |

CPU requests by namespace (cores): bihar: `hive-lite` 3.2, `registry-cache` 0.3, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1, `namespace-lister` 0.1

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
| tuna-ci/runner-ceiling | pods | 0 | 14 | 0 |
| tuna-ci/runner-ceiling | requests.cpu | 0 | 28 | 0 |
| tuna-ci/runner-ceiling | requests.memory | 0.0 GiB | 82.0 GiB | 0 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 643.7 | 915.8 | 70 | 14 |
| build-cache/sccache | bihar | 817.4 | 1903.7 | 43 | 0 |
| registry-cache/zot-build-cache | bihar | 817.4 | 1903.7 | 43 | 0 |
| registry-cache/zot-data | bihar | 817.4 | 1903.7 | 43 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 399.2 | 1861.9 | 21 | 1 |
| hive-lite/reef-data-bihar | bihar | 399.2 | 1861.9 | 21 | 1 |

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

karnataka, from `headroom.log` at 2026-12-26T01:31:59Z.

| metric | value |
|---|---|
| mem_available_gib | 60.4 |
| node_bihar | cpu 24%, mem 18% |
| node_karnataka | cpu 30%, mem 43% |
| psi_io_some_avg10 | 0.00 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 54 |
| var_free_gib | 183 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-26T01:00:45Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 124768.5, self:tuna-ci-24.04 256.1, self:tuna-iso-gpu 3.7 | 143021 | 14075 | 0.1/5.1 | 5 | 85/10/0 | 0 | 394 | 13210.3/579.9 | 218.0 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 123947, either 1080 |
| tunaOS | hosted-ubuntu 50779.8, hosted-ubuntu-arm 1382.7, self:tuna-iso-gpu 627.9 | 91502 | 5620 | 0.2/13.9 | 4 | 89/9/0 | 0 | 1084 | 10915.8/974.3 | 65.5 | 0.2/4.0 | 0.5/13.0 | 85/7/3/5 | 1020 | GitHub | job-min/d PaC 479, GitHub 46504, either 6627 |
| gtk-office-suite | hosted-ubuntu 14175.4, hosted-ubuntu-arm 335.1 | 61080 | 2581 | 0.4/39.8 | 0 | 81/17/0 | 0 | 1217 | 9990.1/906.6 | 53.4 | 0.1/0.6 | 1.1/9.6 | 88/10/0/2 | 100 | GitHub | job-min/d PaC 0, GitHub 7734, either 6776 |
| installer | hosted-ubuntu 2867.2, hosted-ubuntu-arm 227.8, self:tuna-iso-gpu 0.0 | 41513 | 1767 | 1.5/53.3 | 31 | 99/1/0 | 1 | 391 | 659.2/151.1 | 11.0 | 2.0/14.8 | 4.1/31.7 | 61/4/5/30 | 100 | split | job-min/d PaC 245, GitHub 1422, either 1426 |
| tunaos-packages | hosted-ubuntu 6653.8, hosted-ubuntu-arm 5275.1, self:runs-on=50964551098/runner=chain-arm64 69.7 | 25488 | 3287 | 0.1/2.2 | 3 | 87/10/0 | 0 | 260 | 83.8/133.9 | 2.1 | 0.1/0.6 | 0.7/5.3 | 85/13/1/2 | 10 | split | job-min/d PaC 6, GitHub 2096, either 10032 |
| escape-hatch | hosted-ubuntu 10906.3, hosted-windows 2131.7, hosted-ubuntu-arm 626.6 | 17798 | 3306 | 0.2/9.0 | 4 | 92/5/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 13, GitHub 13143, either 830 |
| compass | hosted-ubuntu 3611.3, hosted-ubuntu-arm 142.5 | 10854 | 795 | 0.5/43.8 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 379, either 3374 |
| tromso | hosted-ubuntu 6587.5, hosted-ubuntu-arm 628.0 | 10721 | 278 | 0.5/25.1 | 30 | 86/12/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 7204, either 10 |
| .github | hosted-ubuntu 23.0 | 9358 | 185 | 63.5/98.6 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 23 |
| ohio | hosted-ubuntu 1358.3, hosted-ubuntu-arm 266.2 | 6668 | 416 | 0.1/3.9 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1455, either 169 |
| brussels | hosted-ubuntu 1681.6, hosted-ubuntu-arm 128.1, self:runs-on=51039172911/runner=bst-amd64 7.8 | 6411 | 312 | 1.3/35.4 | 32 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1737, either 80 |
| spindle | hosted-ubuntu 2603.6, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 6335 | 605 | 0.6/19.4 | 14 | 94/4/0 | 0 | 51 | 100.0/59.8 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 441, GitHub 19, either 2147 |
| docs | hosted-ubuntu 109.2, hosted-macos 4.0 | 5106 | 294 | 0.7/66.2 | 7 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 3, GitHub 53, either 56 |
| bootables | hosted-ubuntu 3197.2 | 4121 | 257 | 0.7/10.3 | 0 | 86/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 3071 |
| remora | hosted-ubuntu 323.0 | 3542 | 133 | 12.1/95.1 | 15 | 89/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 312, either 10 |
| iso-builder | hosted-ubuntu 135.1, hosted-windows 74.3, hosted-macos 24.8 | 2736 | 201 | 0.8/77.4 | 23 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 214, either 19 |
| [private] | hosted-ubuntu 1632.2, hosted-macos 31.3, hosted-ubuntu-arm 24.8 | 2654 | 627 | 0.2/3.5 | 25 | 93/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1453, either 234 |
| bluefin-cli | hosted-ubuntu 172.5, hosted-windows 42.3, hosted-macos 16.8 | 1824 | 254 | 0.5/12.6 | 38 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 218, either 12 |
| hive-lite | hosted-ubuntu 327.1, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1736 | 163 | 0.1/9.5 | 0 | 100/0/0 | 0 | 126 | 2905.9/17.2 | 149.9 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | split | job-min/d PaC 0, GitHub 0, either 327 |
| blueshell | hosted-ubuntu 291.1, hosted-ubuntu-arm 33.6 | 1664 | 76 | 0.1/68.5 | 0 | 87/12/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 95, either 228 |
| quickcast | hosted-ubuntu 80.6 | 1619 | 33 | 34.2/81.3 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 80 |
| tacklebox | hosted-ubuntu 315.6, hosted-macos 1.3, hosted-ubuntu-arm 1.1 | 1616 | 95 | 1.8/50.1 | 30 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 251, either 67 |
| tuna-mail | hosted-ubuntu 870.1 | 1574 | 127 | 0.1/12.0 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 870 |
| bst-ci | hosted-ubuntu 56.2 | 1411 | 74 | 0.9/68.6 | 19 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 51, either 4 |
| homebrew-tap | hosted-ubuntu 53.4 | 1329 | 64 | 6.0/55.2 | 0 | 87/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 49, either 3 |
| bst-image-template | hosted-ubuntu 199.7 | 1085 | 63 | 0.2/56.9 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 198, either 0 |
| tuna-remote | hosted-ubuntu 479.3 | 977 | 147 | 0.6/11.4 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 440, either 38 |
| tuna-auth | hosted-ubuntu 335.0 | 918 | 233 | 0.0/3.6 | 16 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 284 |
| ccleft | hosted-ubuntu 25.3 | 830 | 44 | 0.1/75.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 25 |
| fisherman | hosted-ubuntu 334.5, hosted-ubuntu-arm 5.5 | 789 | 71 | 0.1/7.6 | 14 | 92/8/0 | 7 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 334, either 5 |
| tuta-unofficial-sdk | hosted-ubuntu 121.6 | 713 | 70 | 0.2/24.7 | 0 | 98/2/0 | 6 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 117, either 4 |
| tuna-system | hosted-ubuntu 66.8, hosted-ubuntu-arm 7.9 | 484 | 74 | 0.1/20.9 | 0 | 91/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 71, either 2 |
| branding | hosted-ubuntu 2.0 | 464 | 14 | 5.9/94.6 | 17 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 1 |
| flatpak-index | hosted-ubuntu 3.6 | 418 | 28 | 1.0/69.2 | 18 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 3 |
| athens | hosted-ubuntu 67.1 | 418 | 46 | 8.2/19.2 | 0 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 67, either 0 |
| ci | hosted-ubuntu 180.0, self:runs-on=51137026052/runner=konflux-amd64 34.3, self:runs-on=51434699741/runner=konflux-amd64 34.2 | 403 | 25 | 0.3/1.9 | 0 | 84/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 361, either 25 |
| proton-unofficial-sdk | hosted-ubuntu 29.7, hosted-ubuntu-arm 11.0 | 358 | 37 | 0.3/5.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 40 |
| Tavern | hosted-ubuntu 92.0 | 282 | 128 | 0.1/3.2 | 11 | 88/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 70, either 21 |
| scoop-bucket | hosted-ubuntu 2.6 | 192 | 15 | 2.2/55.0 | 0 | 79/21/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
| mandelbrot | hosted-ubuntu 72.9 | 150 | 13 | 1.2/13.3 | 12 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 59, either 13 |
