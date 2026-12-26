# Cluster report

Generated 2026-12-26T06:37:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 81% full | [tuna-os/cluster#170](https://github.com/tuna-os/cluster/issues/170) | [Nodes](#nodes) |
| Disk tuna-ci-scratch on karnataka 81% full | [tuna-os/cluster#171](https://github.com/tuna-os/cluster/issues/171) | [Nodes](#nodes) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-25T06:38:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 20 | 0.1 | 0.2 | 1.4 |
| last 24 h | 581 | 0.1 | 0.1 | 1.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-25T06:38:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 37 | 0.0/0.0/0.8 |
| tuna-os/gtk-office-suite | 0 | 10 | 0.0/0.0/0.0 | 222 | 0.0/0.0/0.6 |
| tuna-os/installer | 0 | 0 | - | 2 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 3 | 0.0/0.0/0.0 | 147 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 1 | 0.0/0.0/0.0 | 38 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 222 | 95 | 5 | 0 | 1 | 0.1/0.1 |
| tuna-os/tunaOS | 145 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 38 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 37 | 100 | 0 | 0 | 2 | 0.1/0.1 |
| tuna-os/installer | 2 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

| namespace | reason | pods | oldest min |
|---|---|---|---|
| default-tenant | scheduled, starting | 1 | 0 |

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| aws-utah | 15.0 | 10.0 (67%) | 85% | 99% (90 min) | 119.8 | 21.5 (18%) | 41.6 (35%) |
| bihar | 24.0 | 5.8 (24%) | 24% | 28% (90 min) | 62.6 | 13.8 (22%) | 6.3 (10%) |
| karnataka | 28.0 | 12.7 (45%) | 33% | 43% (90 min) | 111.0 | 49.8 (45%) | 57.7 (52%) |

CPU requests by namespace (cores): aws-utah: `default-tenant` 10.0; bihar: `hive-lite` 3.2, `default-tenant` 2.1, `registry-cache` 0.3, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `tuna-ci` 4.0, `default-tenant` 1.9, `flux-system` 0.4, `arc-systems` 0.2, `konflux-operator` 0.1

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
| default-tenant/konflux-zot-data | karnataka | 739.1 | 915.8 | 81 | 16 |
| tuna-ci/tuna-iso-gpu-runner-h4njs-containers-root | karnataka | 738.4 | 915.8 | 81 | 16 |
| tuna-ci/tuna-iso-gpu-runner-h4njs-containers-runner | karnataka | 738.4 | 915.8 | 81 | 16 |
| tuna-ci/tuna-iso-gpu-runner-h4njs-work | karnataka | 738.4 | 915.8 | 81 | 16 |
| build-cache/sccache | bihar | 828.9 | 1903.7 | 44 | 0 |
| registry-cache/zot-build-cache | bihar | 829.1 | 1903.7 | 44 | 0 |
| registry-cache/zot-data | bihar | 829.1 | 1903.7 | 44 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 405.7 | 1861.9 | 22 | 1 |
| hive-lite/reef-data-bihar | bihar | 405.7 | 1861.9 | 22 | 1 |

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

karnataka, from `headroom.log` at 2026-12-26T06:27:25Z.

| metric | value |
|---|---|
| mem_available_gib | 50.4 |
| node_aws-utah | cpu 106%, mem 36% |
| node_bihar | cpu 58%, mem 11% |
| node_karnataka | cpu 32%, mem 47% |
| psi_io_some_avg10 | 14.42 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 54 |
| var_free_gib | 177 |
| warnings | swap>=80%, aws-utah-hot |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-26T06:01:33Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 107888.9, self:tuna-ci-24.04 262.9, self:tuna-iso-gpu 3.8 | 148615 | 13162 | 0.2/6.9 | 5 | 84/10/0 | 0 | 394 | 13222.6/561.9 | 225.2 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 106953, either 1201 |
| tunaOS | hosted-ubuntu 57184.3, hosted-ubuntu-arm 1429.8, self:tuna-iso-gpu 648.3 | 124101 | 5848 | 0.2/16.6 | 4 | 92/6/0 | 0 | 1114 | 10907.9/968.0 | 65.7 | 0.1/3.7 | 0.4/12.7 | 86/7/2/5 | 1020 | GitHub | job-min/d PaC 491, GitHub 53041, either 6550 |
| gtk-office-suite | hosted-ubuntu 12097.5, hosted-ubuntu-arm 345.9 | 54620 | 2523 | 0.1/37.1 | 0 | 82/16/0 | 0 | 1271 | 10284.3/927.3 | 54.3 | 0.1/0.5 | 1.1/9.4 | 88/10/0/2 | 100 | GitHub | job-min/d PaC 0, GitHub 6331, either 6112 |
| installer | hosted-ubuntu 2814.1, hosted-ubuntu-arm 229.0, self:tuna-iso-gpu 0.0 | 45962 | 1754 | 1.6/64.0 | 31 | 99/1/0 | 1 | 391 | 638.7/146.4 | 11.0 | 2.0/14.8 | 4.1/31.7 | 61/4/5/30 | 100 | split | job-min/d PaC 233, GitHub 1351, either 1457 |
| escape-hatch | hosted-ubuntu 12195.4, hosted-windows 1938.0, hosted-ubuntu-arm 425.2 | 25789 | 3174 | 0.2/11.2 | 4 | 91/6/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 17, GitHub 14032, either 829 |
| tunaos-packages | hosted-ubuntu 6279.9, hosted-ubuntu-arm 5089.2, self:runs-on=50964551098/runner=chain-arm64 69.7 | 24559 | 3166 | 0.1/2.2 | 3 | 88/9/0 | 0 | 263 | 81.3/131.2 | 2.1 | 0.1/0.6 | 0.7/5.3 | 85/13/1/2 | 10 | split | job-min/d PaC 6, GitHub 2424, either 9145 |
| compass | hosted-ubuntu 3754.6, hosted-ubuntu-arm 153.6 | 13076 | 794 | 0.7/56.3 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 382, either 3526 |
| tromso | hosted-ubuntu 6650.3, hosted-ubuntu-arm 628.0 | 11979 | 275 | 0.7/25.6 | 31 | 83/15/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 7267, either 11 |
| .github | hosted-ubuntu 23.0 | 9254 | 183 | 61.2/98.6 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 22 |
| spindle | hosted-ubuntu 2340.1, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 7015 | 596 | 1.8/18.5 | 13 | 94/3/0 | 0 | 51 | 96.9/57.9 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 148, GitHub 6, either 2189 |
| ohio | hosted-ubuntu 1378.7, hosted-ubuntu-arm 266.2 | 6899 | 424 | 0.1/3.2 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1464, either 180 |
| brussels | hosted-ubuntu 1648.2, hosted-ubuntu-arm 128.1, self:runs-on=51039172911/runner=bst-amd64 7.8 | 6671 | 301 | 1.3/35.5 | 31 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1770, either 13; BuildStream base rebuild suspected: WRONG |
| docs | hosted-ubuntu 103.4 | 5795 | 283 | 1.6/70.4 | 7 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 3, GitHub 43, either 56 |
| remora | hosted-ubuntu 333.1 | 4221 | 138 | 12.2/95.4 | 15 | 89/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 322, either 10 |
| bootables | hosted-ubuntu 3180.8 | 4116 | 257 | 0.7/10.3 | 0 | 86/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 3055 |
| [private] | hosted-ubuntu 1804.1, hosted-macos 19.6, hosted-ubuntu-arm 18.1 | 3718 | 678 | 0.2/3.9 | 25 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1783, either 57 |
| iso-builder | hosted-ubuntu 140.2, hosted-windows 73.9, hosted-macos 24.7 | 3493 | 217 | 1.1/81.4 | 24 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 218, either 20 |
| bluefin-cli | hosted-ubuntu 165.0, hosted-windows 39.5, hosted-macos 15.9 | 2237 | 248 | 0.9/25.3 | 38 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 207, either 12 |
| tuna-mail | hosted-ubuntu 836.6 | 2148 | 122 | 0.1/36.1 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 836 |
| tacklebox | hosted-ubuntu 305.4, hosted-macos 1.1, hosted-ubuntu-arm 1.1 | 1890 | 91 | 3.3/56.5 | 30 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 246, either 61 |
| hive-lite | hosted-ubuntu 905.0, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1819 | 175 | 0.2/2.5 | 45 | 94/6/0 | 0 | 126 | 2925.2/16.7 | 155.8 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 655, GitHub 0, either 249 |
| blueshell | hosted-ubuntu 281.5, hosted-ubuntu-arm 33.2 | 1703 | 71 | 0.2/69.7 | 0 | 88/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 93, either 221 |
| tuna-remote | hosted-ubuntu 436.2 | 1651 | 125 | 2.5/23.9 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 397, either 38 |
| quickcast | hosted-ubuntu 80.6 | 1629 | 34 | 34.2/81.3 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 80 |
| bst-ci | hosted-ubuntu 37.4 | 1521 | 51 | 5.7/98.2 | 26 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 33, either 4 |
| tuna-auth | hosted-ubuntu 355.5 | 1510 | 242 | 0.3/7.3 | 14 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 305 |
| homebrew-tap | hosted-ubuntu 54.8 | 1367 | 66 | 6.0/55.2 | 0 | 87/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 51, either 3 |
| bst-image-template | hosted-ubuntu 344.7 | 1298 | 64 | 0.2/58.8 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 343, either 0 |
| tuta-unofficial-sdk | hosted-ubuntu 145.8 | 862 | 67 | 0.1/31.5 | 0 | 97/3/0 | 7 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 141, either 3 |
| ccleft | hosted-ubuntu 25.3 | 830 | 44 | 0.1/75.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 25 |
| fisherman | hosted-ubuntu 334.5, hosted-ubuntu-arm 5.5 | 789 | 71 | 0.1/7.6 | 14 | 92/8/0 | 7 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 334, either 5 |
| athens | hosted-ubuntu 249.8 | 648 | 53 | 6.5/18.4 | 0 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 249, either 0 |
| tuna-system | hosted-ubuntu 66.8, hosted-ubuntu-arm 7.9 | 484 | 74 | 0.1/20.9 | 0 | 91/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 71, either 2 |
| branding | hosted-ubuntu 2.0 | 464 | 14 | 5.9/94.6 | 17 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 1 |
| flatpak-index | hosted-ubuntu 3.8 | 442 | 30 | 1.0/69.2 | 18 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 3 |
| proton-unofficial-sdk | hosted-ubuntu 35.3, hosted-ubuntu-arm 13.1 | 421 | 43 | 0.3/5.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 48 |
| ci | hosted-ubuntu 180.0, self:runs-on=51137026052/runner=konflux-amd64 34.3, self:runs-on=51434699741/runner=konflux-amd64 34.2 | 403 | 25 | 0.3/1.9 | 0 | 84/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 361, either 25 |
| Tavern | hosted-ubuntu 90.6 | 204 | 125 | 0.1/1.0 | 11 | 88/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 69, either 20 |
| scoop-bucket | hosted-ubuntu 2.8 | 202 | 16 | 2.1/55.0 | 0 | 80/20/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
| mandelbrot | hosted-ubuntu 72.9 | 150 | 13 | 1.2/13.3 | 12 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 59, either 13 |
