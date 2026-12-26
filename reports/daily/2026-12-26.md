# Cluster report

Generated 2026-12-26T07:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-25T07:07:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 29 | 0.1 | 0.6 | 3.8 |
| last 24 h | 588 | 0.1 | 0.1 | 3.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-25T07:07:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 3 | 0.0/0.0/0.0 | 40 | 0.0/0.0/0.8 |
| tuna-os/gtk-office-suite | 0 | 18 | 0.0/0.0/0.0 | 230 | 0.0/0.0/0.6 |
| tuna-os/installer | 0 | 0 | - | 2 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 2 | 0.0/0.0/0.0 | 143 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 0 | - | 37 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 229 | 96 | 4 | 0 | 1 | 0.1/0.1 |
| tuna-os/tunaOS | 141 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 39 | 100 | 0 | 0 | 2 | 0.1/0.1 |
| tuna-os/tunaos-packages | 37 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 2 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| aws-utah | 15.0 | 2.8 (19%) | 81% | 95% (90 min) | 119.8 | 6.0 (5%) | 20.6 (17%) |
| bihar | 24.0 | 10.0 (42%) | 28% | 30% (90 min) | 62.6 | 17.0 (27%) | 15.8 (25%) |
| karnataka | 28.0 | 9.2 (33%) | 32% | 43% (90 min) | 111.0 | 34.3 (31%) | 48.5 (44%) |

CPU requests by namespace (cores): aws-utah: `default-tenant` 2.8; bihar: `pac-tuna-os` 6.0, `hive-lite` 2.8, `default-tenant` 0.7, `registry-cache` 0.3, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `default-tenant` 1.8, `pac-tuna-os` 0.6, `flux-system` 0.4, `arc-systems` 0.2, `konflux-operator` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 6 | 24 | 25 |
| hive-lite/hive-lite | requests.cpu | 2750m | 8 | 34 |
| hive-lite/hive-lite | requests.memory | 5.2 GiB | 16.0 GiB | 33 |
| pac-tuna-os/pac-tuna-os | pods | 2 | 60 | 3 |
| pac-tuna-os/pac-tuna-os | requests.cpu | 6650m | 44 | 15 |
| pac-tuna-os/pac-tuna-os | requests.memory | 7.9 GiB | 96.0 GiB | 8 |
| tuna-ci/runner-ceiling | pods | 0 | 14 | 0 |
| tuna-ci/runner-ceiling | requests.cpu | 0 | 28 | 0 |
| tuna-ci/runner-ceiling | requests.memory | 0.0 GiB | 82.0 GiB | 0 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 704.8 | 915.8 | 77 | 15 |
| build-cache/sccache | bihar | 830.3 | 1903.7 | 44 | 0 |
| registry-cache/zot-build-cache | bihar | 830.3 | 1903.7 | 44 | 0 |
| registry-cache/zot-data | bihar | 830.3 | 1903.7 | 44 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 405.2 | 1861.9 | 22 | 1 |
| hive-lite/reef-data-bihar | bihar | 405.2 | 1861.9 | 22 | 1 |

## Pods

None.

## Flux

12 Ready, 0 not Ready, 1 suspended (private-repository objects not counted).

## k3s restarts

k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.

| node | starts 24 h | last start | bad conditions |
|---|---|---|---|
| aws-utah | 1 | 2026-12-26T05:09:00Z | - |
| bihar | 0 | - | - |
| karnataka | 0 | - | - |

## Host

karnataka, from `headroom.log` at 2026-12-26T06:57:28Z.

| metric | value |
|---|---|
| mem_available_gib | 61.4 |
| node_aws-utah | cpu 84%, mem 33% |
| node_bihar | cpu 70%, mem 24% |
| node_karnataka | cpu 52%, mem 45% |
| psi_io_some_avg10 | 2.03 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 54 |
| var_free_gib | 181 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-26T07:00:24Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 142361.7, self:tuna-ci-24.04 264.7, self:tuna-iso-gpu 3.8 | 196701 | 15419 | 0.3/7.7 | 4 | 84/11/0 | 0 | 394 | 13225.0/558.5 | 226.6 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 141410, either 1219 |
| tunaOS | hosted-ubuntu 58032.5, hosted-ubuntu-arm 1432.9, self:tuna-iso-gpu 652.7 | 117084 | 5781 | 0.2/15.2 | 4 | 94/5/0 | 0 | 1116 | 10906.3/963.9 | 66.0 | 0.1/3.7 | 0.4/12.7 | 86/7/2/5 | 1020 | GitHub | job-min/d PaC 495, GitHub 53819, either 6624 |
| gtk-office-suite | hosted-ubuntu 12315.3, hosted-ubuntu-arm 353.2 | 60592 | 2650 | 0.2/37.8 | 0 | 82/15/0 | 0 | 1287 | 10339.2/926.7 | 54.2 | 0.1/0.5 | 1.0/9.4 | 88/10/0/2 | 100 | GitHub | job-min/d PaC 0, GitHub 6555, either 6112 |
| installer | hosted-ubuntu 2711.3, hosted-ubuntu-arm 227.1, self:tuna-iso-gpu 0.0 | 38008 | 1738 | 1.6/51.7 | 31 | 99/1/0 | 1 | 391 | 634.9/145.5 | 11.0 | 2.0/14.8 | 4.1/31.7 | 61/4/5/30 | 100 | split | job-min/d PaC 239, GitHub 1251, either 1446 |
| tunaos-packages | hosted-ubuntu 6326.4, hosted-ubuntu-arm 5102.5, self:runs-on=50964551098/runner=chain-arm64 69.7 | 23846 | 3206 | 0.1/2.2 | 3 | 88/9/0 | 0 | 263 | 80.8/130.4 | 2.1 | 0.1/0.6 | 0.7/5.3 | 85/13/1/2 | 10 | split | job-min/d PaC 6, GitHub 2421, either 9208 |
| escape-hatch | hosted-ubuntu 10552.1, hosted-windows 1932.2, hosted-ubuntu-arm 372.6 | 20343 | 3080 | 0.2/10.7 | 5 | 91/7/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 17, GitHub 12330, either 829 |
| compass | hosted-ubuntu 3756.6, hosted-ubuntu-arm 153.6 | 13129 | 794 | 0.7/56.3 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 382, either 3528 |
| tromso | hosted-ubuntu 6267.1, hosted-ubuntu-arm 628.0 | 9080 | 279 | 0.5/14.9 | 30 | 86/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 6883, either 11 |
| spindle | hosted-ubuntu 2337.8, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 8103 | 606 | 1.8/20.9 | 13 | 95/3/0 | 0 | 51 | 96.3/57.5 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 147, GitHub 6, either 2188 |
| ohio | hosted-ubuntu 1357.7, hosted-ubuntu-arm 266.2 | 7087 | 422 | 0.1/3.1 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1443, either 179 |
| brussels | hosted-ubuntu 1550.7, hosted-ubuntu-arm 128.1, self:runs-on=51039172911/runner=bst-amd64 7.8 | 5441 | 298 | 1.1/23.6 | 30 | 93/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1672, either 14; BuildStream base rebuild suspected: WRONG |
| .github | hosted-ubuntu 21.1 | 5101 | 171 | 2.1/91.6 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 21 |
| bootables | hosted-ubuntu 3180.8 | 4116 | 257 | 0.7/10.3 | 0 | 86/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 3055 |
| [private] | hosted-ubuntu 1825.5, hosted-macos 19.8, hosted-ubuntu-arm 18.3 | 3756 | 684 | 0.2/3.9 | 25 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1805, either 57 |
| remora | hosted-ubuntu 354.4 | 2978 | 135 | 7.0/74.0 | 15 | 89/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 344, either 9 |
| docs | hosted-ubuntu 115.5, hosted-macos 7.0 | 2475 | 308 | 0.5/26.3 | 7 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 61, either 56 |
| tuna-mail | hosted-ubuntu 836.6 | 2148 | 122 | 0.1/36.1 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 836 |
| tuna-remote | hosted-ubuntu 446.9 | 2027 | 129 | 1.8/24.0 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 402, either 44 |
| hive-lite | hosted-ubuntu 901.8, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1956 | 175 | 0.2/2.5 | 45 | 94/6/0 | 0 | 126 | 2928.9/16.6 | 156.9 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 653, GitHub 0, either 248 |
| blueshell | hosted-ubuntu 295.5, hosted-ubuntu-arm 33.2 | 1590 | 72 | 0.2/69.9 | 0 | 90/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 93, either 235 |
| iso-builder | hosted-ubuntu 128.6, hosted-windows 58.9, hosted-macos 22.1 | 1550 | 199 | 0.3/42.0 | 23 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 191, either 17 |
| tacklebox | hosted-ubuntu 259.0, hosted-macos 1.1, hosted-ubuntu-arm 1.1 | 1537 | 85 | 2.8/37.6 | 29 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 200, either 61 |
| quickcast | hosted-ubuntu 81.7 | 1397 | 34 | 16.7/80.5 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 81 |
| tuna-auth | hosted-ubuntu 365.5 | 1323 | 246 | 0.3/6.3 | 13 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 315 |
| bluefin-cli | hosted-ubuntu 145.7, hosted-windows 37.0, hosted-macos 14.1 | 1269 | 220 | 0.4/10.4 | 37 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 184, either 12 |
| bst-image-template | hosted-ubuntu 342.1 | 1023 | 62 | 0.1/29.6 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 341, either 0 |
| homebrew-tap | hosted-ubuntu 52.6 | 973 | 62 | 3.0/43.5 | 0 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 49, either 3 |
| fisherman | hosted-ubuntu 334.5, hosted-ubuntu-arm 5.5 | 789 | 71 | 0.1/7.6 | 14 | 92/8/0 | 7 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 334, either 5 |
| bst-ci | hosted-ubuntu 41.8 | 783 | 51 | 3.1/55.4 | 25 | 86/14/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 37, either 4 |
| athens | hosted-ubuntu 255.8 | 672 | 56 | 6.2/18.0 | 0 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 255, either 0 |
| tuta-unofficial-sdk | hosted-ubuntu 158.2 | 651 | 63 | 0.1/23.2 | 0 | 99/1/0 | 8 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 154, either 3 |
| proton-unofficial-sdk | hosted-ubuntu 35.3, hosted-ubuntu-arm 13.1 | 421 | 43 | 0.3/5.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 48 |
| ci | hosted-ubuntu 180.1, self:runs-on=51137026052/runner=konflux-amd64 34.3, self:runs-on=51434699741/runner=konflux-amd64 34.2 | 403 | 25 | 0.3/1.9 | 0 | 85/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 361, either 25 |
| ccleft | hosted-ubuntu 23.9 | 379 | 42 | 0.1/24.4 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 23 |
| flatpak-index | hosted-ubuntu 3.8 | 232 | 28 | 0.3/10.2 | 18 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 3 |
| Tavern | hosted-ubuntu 90.6 | 204 | 125 | 0.1/1.0 | 11 | 88/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 69, either 20 |
| tuna-system | hosted-ubuntu 67.5, hosted-ubuntu-arm 7.1 | 193 | 72 | 0.1/7.4 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 71, either 2 |
| branding | hosted-ubuntu 1.8 | 190 | 12 | 0.6/60.6 | 16 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 1 |
| mandelbrot | hosted-ubuntu 72.9 | 150 | 13 | 1.2/13.3 | 12 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 59, either 13 |
| scoop-bucket | hosted-ubuntu 2.5 | 135 | 14 | 0.3/28.7 | 0 | 77/23/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
