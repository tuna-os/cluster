# Cluster report

Generated 2026-12-26T09:07:03Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 87% full | [tuna-os/cluster#176](https://github.com/tuna-os/cluster/issues/176) | [Nodes](#nodes) |
| Disk tuna-ci-scratch on karnataka 87% full | [tuna-os/cluster#177](https://github.com/tuna-os/cluster/issues/177) | [Nodes](#nodes) |
| PVC default-tenant/konflux-zot-data 87% full | [tuna-os/cluster#178](https://github.com/tuna-os/cluster/issues/178) | [PVCs](#pvcs) |
| PVC tuna-ci/tuna-iso-gpu-runner-bzcft-containers-root 87% full | [tuna-os/cluster#179](https://github.com/tuna-os/cluster/issues/179) | [PVCs](#pvcs) |
| PVC tuna-ci/tuna-iso-gpu-runner-bzcft-containers-runner 87% full | [tuna-os/cluster#180](https://github.com/tuna-os/cluster/issues/180) | [PVCs](#pvcs) |
| PVC tuna-ci/tuna-iso-gpu-runner-bzcft-work 87% full | not filed yet | [PVCs](#pvcs) |
| k3s on aws-utah restarted 2 times in 24h | not filed yet | [k3s restarts](#k3s-restarts) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-25T09:08:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 17 | 0.1 | 0.1 | 0.1 |
| last 24 h | 571 | 0.1 | 0.1 | 3.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-25T09:08:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 44 | 0.0/0.0/0.8 |
| tuna-os/gtk-office-suite | 0 | 7 | 0.0/0.0/0.0 | 228 | 0.0/0.0/0.6 |
| tuna-os/installer | 0 | 0 | - | 2 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 6 | 0.0/0.0/0.1 | 140 | 0.0/0.0/0.1 |
| tuna-os/tunaos-packages | 0 | 0 | - | 30 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 229 | 96 | 4 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 139 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 44 | 100 | 0 | 0 | 2 | 0.1/0.1 |
| tuna-os/tunaos-packages | 30 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 2 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

| namespace | reason | pods | oldest min |
|---|---|---|---|
| default-tenant | pvc-missing | 2 | 0 |
| default-tenant | scheduled, starting | 6 | 5 |

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| aws-utah | 15.0 | 5.3 (35%) | 56% | 56% (90 min) | 119.1 | 11.5 (10%) | 8.2 (7%) |
| bihar | 24.0 | 3.6 (15%) | 51% | 26% (90 min) | 62.6 | 9.3 (15%) | 13.8 (22%) |
| karnataka | 28.0 | 12.1 (43%) | 20% | 27% (90 min) | 111.0 | 48.4 (44%) | 51.9 (47%) |

CPU requests by namespace (cores): aws-utah: `default-tenant` 5.3, `konflux-scratch` 0.0; bihar: `hive-lite` 2.2, `default-tenant` 0.9, `registry-cache` 0.3, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `tuna-ci` 4.0, `default-tenant` 1.2, `flux-system` 0.4, `tekton-pipelines` 0.2, `arc-systems` 0.2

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
| tuna-ci/runner-ceiling | pods | 1 | 14 | 7 |
| tuna-ci/runner-ceiling | requests.cpu | 4 | 28 | 14 |
| tuna-ci/runner-ceiling | requests.memory | 16.0 GiB | 82.0 GiB | 20 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 796.1 | 915.8 | 87 | 20 |
| tuna-ci/tuna-iso-gpu-runner-bzcft-containers-root | karnataka | 795.6 | 915.8 | 87 | 20 |
| tuna-ci/tuna-iso-gpu-runner-bzcft-containers-runner | karnataka | 795.6 | 915.8 | 87 | 20 |
| tuna-ci/tuna-iso-gpu-runner-bzcft-work | karnataka | 795.6 | 915.8 | 87 | 20 |
| build-cache/sccache | bihar | 830.3 | 1903.7 | 44 | 0 |
| registry-cache/zot-build-cache | bihar | 830.6 | 1903.7 | 44 | 0 |
| registry-cache/zot-data | bihar | 830.6 | 1903.7 | 44 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 419.5 | 1861.9 | 23 | 1 |
| hive-lite/reef-data-bihar | bihar | 419.5 | 1861.9 | 23 | 1 |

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

karnataka, from `headroom.log` at 2026-12-26T08:58:16Z.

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
| mem_available_gib | 58.9 |
| node_aws-utah | cpu 73%, mem 15% |
| node_bihar | cpu 52%, mem 17% |
| node_karnataka | cpu 18%, mem 59% |
| psi_io_some_avg10 | 6.39 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8190 |
| tmp_used_pct | 54 |
| var_free_gib | 185 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-26T08:01:05Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 108648.6, self:tuna-ci-24.04 266.1, self:tuna-iso-gpu 3.9 | 144194 | 13018 | 0.2/6.4 | 5 | 84/10/0 | 0 | 394 | 13227.3/555.0 | 228.0 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 107691, either 1226 |
| tunaOS | hosted-ubuntu 58212.1, hosted-ubuntu-arm 1445.7, self:tuna-iso-gpu 655.6 | 117435 | 5799 | 0.2/15.2 | 4 | 94/5/0 | 0 | 1122 | 10904.8/961.0 | 66.0 | 0.1/3.7 | 0.4/12.7 | 86/7/2/5 | 1020 | GitHub | job-min/d PaC 498, GitHub 54000, either 6635 |
| gtk-office-suite | hosted-ubuntu 13734.6, hosted-ubuntu-arm 345.8 | 62643 | 2742 | 0.1/36.8 | 0 | 79/19/0 | 0 | 1297 | 10395.1/928.1 | 54.4 | 0.1/0.5 | 1.0/9.3 | 88/10/0/2 | 100 | split | job-min/d PaC 0, GitHub 7032, either 7047 |
| installer | hosted-ubuntu 2711.3, hosted-ubuntu-arm 227.1, self:tuna-iso-gpu 0.0 | 38008 | 1738 | 1.6/51.7 | 31 | 99/1/0 | 1 | 391 | 630.9/144.6 | 11.0 | 2.0/14.8 | 4.1/31.7 | 61/4/5/30 | 100 | split | job-min/d PaC 239, GitHub 1251, either 1446 |
| tunaos-packages | hosted-ubuntu 6331.5, hosted-ubuntu-arm 5067.9, self:runs-on=50964551098/runner=chain-arm64 69.7 | 24593 | 3186 | 0.1/2.2 | 3 | 88/9/0 | 0 | 263 | 80.3/129.6 | 2.1 | 0.1/0.6 | 0.7/5.3 | 85/13/1/2 | 10 | split | job-min/d PaC 6, GitHub 2421, either 9179 |
| escape-hatch | hosted-ubuntu 10551.6, hosted-windows 1932.2, hosted-ubuntu-arm 372.6 | 20303 | 3079 | 0.2/10.4 | 5 | 91/7/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 17, GitHub 12330, either 829 |
| compass | hosted-ubuntu 3686.6, hosted-ubuntu-arm 155.1 | 10965 | 784 | 0.5/40.3 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 376, either 3465 |
| spindle | hosted-ubuntu 2758.3, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 9784 | 677 | 1.9/25.7 | 13 | 93/5/0 | 0 | 51 | 95.7/57.2 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 174, GitHub 6, either 2581 |
| tromso | hosted-ubuntu 6312.9, hosted-ubuntu-arm 628.0 | 9131 | 280 | 0.5/14.9 | 30 | 86/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 6929, either 11 |
| ohio | hosted-ubuntu 1407.0, hosted-ubuntu-arm 266.2 | 6877 | 422 | 0.1/3.0 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1481, either 192 |
| brussels | hosted-ubuntu 1550.7, hosted-ubuntu-arm 128.1, self:runs-on=51039172911/runner=bst-amd64 7.8 | 5441 | 298 | 1.1/23.6 | 30 | 93/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1672, either 14; BuildStream base rebuild suspected: WRONG |
| bootables | hosted-ubuntu 3180.8 | 4116 | 257 | 0.7/10.3 | 0 | 86/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 3055 |
| [private] | hosted-ubuntu 1854.4, hosted-macos 20.1, hosted-ubuntu-arm 18.5 | 3813 | 696 | 0.2/3.8 | 25 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1834, either 58 |
| .github | hosted-ubuntu 22.4 | 3254 | 180 | 0.4/61.5 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 22 |
| remora | hosted-ubuntu 351.0 | 2546 | 131 | 6.2/52.0 | 13 | 89/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 340, either 10 |
| docs | hosted-ubuntu 115.5, hosted-macos 7.0 | 2475 | 308 | 0.5/26.3 | 7 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 61, either 56 |
| tuna-mail | hosted-ubuntu 836.6 | 2148 | 122 | 0.1/36.1 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 836 |
| iso-builder | hosted-ubuntu 128.6, hosted-windows 58.9, hosted-macos 22.1 | 1550 | 199 | 0.3/42.0 | 23 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 191, either 17 |
| tacklebox | hosted-ubuntu 259.0, hosted-macos 1.1, hosted-ubuntu-arm 1.1 | 1538 | 85 | 2.8/37.6 | 29 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 200, either 61 |
| tuna-remote | hosted-ubuntu 440.4 | 1468 | 126 | 2.0/22.7 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 396, either 44 |
| blueshell | hosted-ubuntu 299.8, hosted-ubuntu-arm 29.9 | 1286 | 68 | 0.1/48.0 | 0 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 84, either 245 |
| bluefin-cli | hosted-ubuntu 145.7, hosted-windows 37.0, hosted-macos 14.1 | 1269 | 220 | 0.4/10.4 | 37 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 184, either 12 |
| tuna-auth | hosted-ubuntu 361.7 | 1155 | 245 | 0.3/7.2 | 13 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 311 |
| hive-lite | hosted-ubuntu 981.9, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1114 | 175 | 0.2/1.5 | 51 | 94/6/0 | 0 | 126 | 2932.6/16.5 | 158.1 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 739, GitHub 0, either 243 |
| homebrew-tap | hosted-ubuntu 52.6 | 1034 | 62 | 2.2/45.9 | 0 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 49, either 3 |
| bst-image-template | hosted-ubuntu 342.1 | 1023 | 62 | 0.1/29.6 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 341, either 0 |
| bst-ci | hosted-ubuntu 49.4 | 892 | 53 | 3.1/61.4 | 24 | 86/14/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 45, either 3 |
| quickcast | hosted-ubuntu 75.3 | 875 | 33 | 3.7/70.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 75 |
| athens | hosted-ubuntu 255.8 | 672 | 56 | 6.2/18.0 | 0 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 255, either 0 |
| fisherman | hosted-ubuntu 372.2, hosted-ubuntu-arm 5.3 | 669 | 73 | 0.2/4.6 | 13 | 92/8/0 | 7 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 372, either 5 |
| tuta-unofficial-sdk | hosted-ubuntu 155.6 | 650 | 62 | 0.1/11.3 | 0 | 99/1/0 | 8 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 152, either 3 |
| ci | hosted-ubuntu 180.1, self:runs-on=51137026052/runner=konflux-amd64 34.3, self:runs-on=51434699741/runner=konflux-amd64 34.2 | 423 | 25 | 0.3/1.9 | 0 | 85/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 381, either 25 |
| proton-unofficial-sdk | hosted-ubuntu 35.3, hosted-ubuntu-arm 13.1 | 421 | 43 | 0.3/5.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 48 |
| ccleft | hosted-ubuntu 23.9 | 379 | 42 | 0.1/24.4 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 23 |
| Tavern | hosted-ubuntu 91.4 | 206 | 127 | 0.1/1.0 | 11 | 88/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 70, either 21 |
| tuna-system | hosted-ubuntu 68.9, hosted-ubuntu-arm 7.2 | 196 | 73 | 0.1/7.4 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 73, either 2 |
| mandelbrot | hosted-ubuntu 72.9 | 150 | 13 | 1.2/13.3 | 12 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 59, either 13 |
| bootc-vdi | hosted-ubuntu 101.4 | 105 | 9 | 0.2/1.0 | 0 | 68/27/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 93, either 7 |
| branding | hosted-ubuntu 1.6 | 79 | 11 | 0.3/12.1 | 16 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 1 |
| scoop-bucket | hosted-ubuntu 2.2 | 69 | 12 | 0.2/10.3 | 0 | 75/25/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
