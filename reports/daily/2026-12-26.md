# Cluster report

Generated 2026-12-26T04:37:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 77% full | [tuna-os/cluster#163](https://github.com/tuna-os/cluster/issues/163) | [Nodes](#nodes) |
| Disk tuna-ci-scratch on karnataka 77% full | [tuna-os/cluster#166](https://github.com/tuna-os/cluster/issues/166) | [Nodes](#nodes) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-25T04:45:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 29 | 0.1 | 0.1 | 0.3 |
| last 24 h | 575 | 0.1 | 0.1 | 1.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-25T04:46:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 4 | 0.0/0.0/0.0 | 34 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 11 | 0.0/0.0/0.6 | 210 | 0.0/0.0/0.6 |
| tuna-os/installer | 0 | 0 | - | 2 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 6 | 0.0/0.0/0.0 | 146 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 1 | 0.0/0.0/0.0 | 40 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 210 | 95 | 5 | 0 | 1 | 0.1/0.1 |
| tuna-os/tunaOS | 155 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 40 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 34 | 100 | 0 | 0 | 2 | 0.1/0.1 |
| tuna-os/installer | 2 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 3.8 (16%) | 34% | 24% (90 min) | 62.6 | 9.5 (15%) | 7.0 (11%) |
| karnataka | 28.0 | 11.2 (40%) | 29% | 18% (90 min) | 111.0 | 46.5 (42%) | 54.8 (49%) |

CPU requests by namespace (cores): bihar: `hive-lite` 3.2, `registry-cache` 0.3, `build-cache` 0.1, `pac-tuna-os` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `tuna-ci` 4.0, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 7 | 24 | 29 |
| hive-lite/hive-lite | requests.cpu | 3250m | 8 | 41 |
| hive-lite/hive-lite | requests.memory | 6.2 GiB | 16.0 GiB | 39 |
| pac-tuna-os/pac-tuna-os | pods | 1 | 60 | 2 |
| pac-tuna-os/pac-tuna-os | requests.cpu | 100m | 44 | 0 |
| pac-tuna-os/pac-tuna-os | requests.memory | 0.1 GiB | 96.0 GiB | 0 |
| tuna-ci/runner-ceiling | pods | 1 | 14 | 7 |
| tuna-ci/runner-ceiling | requests.cpu | 4 | 28 | 14 |
| tuna-ci/runner-ceiling | requests.memory | 16.0 GiB | 82.0 GiB | 20 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 701.8 | 915.8 | 77 | 16 |
| tuna-ci/tuna-iso-gpu-runner-2hlhd-containers-root | karnataka | 708.5 | 915.8 | 77 | 17 |
| tuna-ci/tuna-iso-gpu-runner-2hlhd-containers-runner | karnataka | 708.5 | 915.8 | 77 | 17 |
| tuna-ci/tuna-iso-gpu-runner-2hlhd-work | karnataka | 708.5 | 915.8 | 77 | 17 |
| build-cache/sccache | bihar | 820.1 | 1903.7 | 43 | 0 |
| registry-cache/zot-build-cache | bihar | 819.8 | 1903.7 | 43 | 0 |
| registry-cache/zot-data | bihar | 820.2 | 1903.7 | 43 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 373.9 | 1861.9 | 20 | 1 |
| hive-lite/reef-data-bihar | bihar | 373.9 | 1861.9 | 20 | 1 |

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

karnataka, from `headroom.log` at 2026-12-26T04:27:17Z.

| metric | value |
|---|---|
| mem_available_gib | 50.6 |
| node_bihar | cpu 22%, mem 21% |
| node_karnataka | cpu 57%, mem 51% |
| psi_io_some_avg10 | 16.72 |
| psi_mem_some_avg10 | 0.01 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 54 |
| var_free_gib | 182 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-26T04:01:42Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 120910.4, self:tuna-ci-24.04 260.4, self:tuna-iso-gpu 3.8 | 164685 | 13650 | 0.2/8.1 | 5 | 85/10/0 | 0 | 394 | 13217.8/568.9 | 222.3 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 119996, either 1177 |
| tunaOS | hosted-ubuntu 51974.1, hosted-ubuntu-arm 1400.4, self:tuna-iso-gpu 638.1 | 105686 | 5615 | 0.2/15.2 | 4 | 91/7/0 | 0 | 1093 | 10910.9/961.7 | 66.1 | 0.1/4.0 | 0.4/12.9 | 86/7/2/5 | 1020 | GitHub | job-min/d PaC 480, GitHub 47858, either 6494 |
| gtk-office-suite | hosted-ubuntu 14480.7, hosted-ubuntu-arm 335.1 | 62367 | 2645 | 0.2/37.8 | 0 | 81/17/0 | 0 | 1251 | 10162.2/914.3 | 53.8 | 0.1/0.6 | 1.1/9.5 | 88/10/0/2 | 100 | GitHub | job-min/d PaC 0, GitHub 7866, either 6949 |
| installer | hosted-ubuntu 2867.5, hosted-ubuntu-arm 227.8, self:tuna-iso-gpu 0.0 | 44869 | 1768 | 1.6/54.1 | 31 | 99/1/0 | 1 | 391 | 646.7/148.2 | 11.0 | 2.0/14.8 | 4.1/31.7 | 61/4/5/30 | 100 | split | job-min/d PaC 245, GitHub 1422, either 1427 |
| tunaos-packages | hosted-ubuntu 6483.1, hosted-ubuntu-arm 5320.3, self:runs-on=50964551098/runner=chain-arm64 69.7 | 26961 | 3289 | 0.1/2.3 | 3 | 87/10/0 | 0 | 262 | 82.3/132.4 | 2.1 | 0.1/0.6 | 0.7/5.3 | 85/13/1/2 | 10 | split | job-min/d PaC 6, GitHub 2167, either 9837 |
| escape-hatch | hosted-ubuntu 12205.6, hosted-windows 1939.2, hosted-ubuntu-arm 425.2 | 25461 | 3173 | 0.2/10.8 | 4 | 91/6/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 17, GitHub 14044, either 829 |
| compass | hosted-ubuntu 3773.0, hosted-ubuntu-arm 145.1 | 12809 | 801 | 0.8/50.3 | 0 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 383, either 3535 |
| tromso | hosted-ubuntu 6744.2, hosted-ubuntu-arm 628.0 | 12184 | 273 | 0.8/32.5 | 31 | 85/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 7361, either 11 |
| .github | hosted-ubuntu 23.0 | 9358 | 185 | 63.5/98.6 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 23 |
| spindle | hosted-ubuntu 2617.2, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 7259 | 657 | 2.2/18.0 | 13 | 94/4/0 | 0 | 51 | 98.1/58.6 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 164, GitHub 19, either 2437 |
| ohio | hosted-ubuntu 1407.6, hosted-ubuntu-arm 266.2 | 6747 | 419 | 0.1/3.6 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1493, either 180 |
| brussels | hosted-ubuntu 1681.5, hosted-ubuntu-arm 128.1, self:runs-on=51039172911/runner=bst-amd64 7.8 | 6414 | 312 | 1.4/35.4 | 32 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1803, either 13; BuildStream base rebuild suspected: WRONG |
| docs | hosted-ubuntu 103.4 | 5795 | 283 | 1.6/70.4 | 7 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 3, GitHub 43, either 56 |
| bootables | hosted-ubuntu 3180.8 | 4116 | 257 | 0.7/10.3 | 0 | 86/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 3055 |
| [private] | hosted-ubuntu 1723.5, hosted-macos 18.9, hosted-ubuntu-arm 17.5 | 3575 | 652 | 0.2/4.0 | 25 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1715, either 44 |
| remora | hosted-ubuntu 323.0 | 3542 | 133 | 12.1/95.1 | 15 | 89/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 312, either 10 |
| iso-builder | hosted-ubuntu 135.1, hosted-windows 74.3, hosted-macos 24.8 | 2736 | 201 | 0.8/77.4 | 23 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 214, either 19 |
| bluefin-cli | hosted-ubuntu 165.0, hosted-windows 39.5, hosted-macos 15.9 | 2237 | 248 | 0.9/25.3 | 38 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 207, either 12 |
| hive-lite | hosted-ubuntu 723.6, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 2069 | 186 | 0.2/3.5 | 31 | 94/6/0 | 0 | 126 | 2917.7/16.9 | 153.4 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 443, GitHub 0, either 280 |
| tacklebox | hosted-ubuntu 310.0, hosted-macos 1.1, hosted-ubuntu-arm 1.1 | 1901 | 92 | 3.4/52.0 | 30 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 251, either 61 |
| blueshell | hosted-ubuntu 285.7, hosted-ubuntu-arm 33.2 | 1811 | 74 | 0.3/69.3 | 0 | 87/12/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 93, either 225 |
| tuna-mail | hosted-ubuntu 850.9 | 1652 | 125 | 0.1/15.5 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 850 |
| quickcast | hosted-ubuntu 80.6 | 1619 | 33 | 34.2/81.3 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 80 |
| bst-ci | hosted-ubuntu 52.2 | 1486 | 60 | 8.8/69.9 | 23 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 47, either 4 |
| homebrew-tap | hosted-ubuntu 53.4 | 1329 | 64 | 6.0/55.2 | 0 | 87/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 49, either 3 |
| bst-image-template | hosted-ubuntu 343.0 | 1270 | 65 | 0.3/57.3 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 341, either 0 |
| tuna-remote | hosted-ubuntu 441.2 | 1263 | 129 | 2.1/18.1 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 402, either 38 |
| tuna-auth | hosted-ubuntu 359.9 | 1176 | 244 | 0.3/6.9 | 13 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 309 |
| ccleft | hosted-ubuntu 25.3 | 830 | 44 | 0.1/75.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 25 |
| fisherman | hosted-ubuntu 334.5, hosted-ubuntu-arm 5.5 | 787 | 71 | 0.1/7.6 | 14 | 92/8/0 | 7 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 334, either 5 |
| tuta-unofficial-sdk | hosted-ubuntu 119.1 | 705 | 69 | 0.1/24.7 | 0 | 97/3/0 | 7 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 114, either 4 |
| athens | hosted-ubuntu 214.8 | 579 | 49 | 7.1/19.1 | 0 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 214, either 0 |
| tuna-system | hosted-ubuntu 66.8, hosted-ubuntu-arm 7.9 | 484 | 74 | 0.1/20.9 | 0 | 91/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 71, either 2 |
| branding | hosted-ubuntu 2.0 | 464 | 14 | 5.9/94.6 | 17 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 1 |
| flatpak-index | hosted-ubuntu 3.6 | 418 | 28 | 1.0/69.2 | 18 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 3 |
| ci | hosted-ubuntu 180.0, self:runs-on=51137026052/runner=konflux-amd64 34.3, self:runs-on=51434699741/runner=konflux-amd64 34.2 | 403 | 25 | 0.3/1.9 | 0 | 84/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 361, either 25 |
| proton-unofficial-sdk | hosted-ubuntu 31.9, hosted-ubuntu-arm 11.8 | 383 | 39 | 0.3/5.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 43 |
| Tavern | hosted-ubuntu 92.0 | 282 | 128 | 0.1/3.2 | 11 | 88/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 70, either 21 |
| scoop-bucket | hosted-ubuntu 2.6 | 192 | 15 | 2.2/55.0 | 0 | 79/21/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
| mandelbrot | hosted-ubuntu 72.9 | 150 | 13 | 1.2/13.3 | 12 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 59, either 13 |
