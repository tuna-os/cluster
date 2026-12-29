# Cluster report

Generated 2026-12-29T21:37:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

| finding | issue | section |
|---|---|---|
| k3s on karnataka restarted 2 times in 24h | [tuna-os/cluster#247](https://github.com/tuna-os/cluster/issues/247) | [k3s restarts](#k3s-restarts) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-28T21:39:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 7 | 0.1 | 0.1 | 0.2 |
| last 24 h | 326 | 0.1 | 0.1 | 2.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-28T21:39:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 25 | 0.0/0.0/0.6 |
| tuna-os/gtk-office-suite | 0 | 0 | - | 106 | 0.0/0.0/0.8 |
| tuna-os/installer | 0 | 2 | 0.0/0.0/0.0 | 31 | 0.0/0.0/0.8 |
| tuna-os/tunaOS | 0 | 3 | 0.0/0.0/0.0 | 70 | 0.0/0.0/2.7 |
| tuna-os/tunaos-packages | 0 | 1 | 0.0/0.0/0.0 | 24 | 0.0/0.0/0.4 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 106 | 96 | 4 | 0 | 2 | 0.1/0.1 |
| tuna-os/tunaOS | 69 | 97 | 3 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 31 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 25 | 100 | 0 | 0 | 0 | 0.1/1.0 |
| tuna-os/tunaos-packages | 24 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 4.3 (18%) | 39% | 38% (90 min) | 62.6 | 10.8 (17%) | 11.8 (19%) |
| karnataka | 28.0 | 3.3 (12%) | 37% | 37% (90 min) | 111.0 | 14.6 (13%) | 60.2 (54%) |

CPU requests by namespace (cores): bihar: `hive-lite` 3.2, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `tekton-pipelines` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1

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
| tuna-ci/runner-ceiling | pods | 0 | 14 | 0 |
| tuna-ci/runner-ceiling | requests.cpu | 0 | 28 | 0 |
| tuna-ci/runner-ceiling | requests.memory | 0.0 GiB | 82.0 GiB | 0 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 668.0 | 915.8 | 73 | 19 |
| build-cache/sccache | bihar | 913.1 | 1903.7 | 48 | 0 |
| registry-cache/zot-build-cache | bihar | 913.0 | 1903.7 | 48 | 0 |
| registry-cache/zot-data | bihar | 913.1 | 1903.7 | 48 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 448.5 | 1861.9 | 24 | 2 |
| hive-lite/reef-data-bihar | bihar | 448.5 | 1861.9 | 24 | 2 |

## Pods

Containers waiting in a bad state now, OOMKilled in the last 24 h, or restarted in the last hour.

| namespace | workload | container | pods | waiting | restarts 1 h | restarts total | last OOMKill |
|---|---|---|---|---|---|---|---|
| default-tenant | cronjob/konflux-superseded | superseded | 1 | - | 1 | 1 | - |
| flux-system | deployment/helm-controller | manager | 1 | - | 1 | 19 | - |
| flux-system | deployment/kustomize-controller | manager | 1 | - | 1 | 20 | - |
| flux-system | deployment/source-controller | manager | 1 | - | 1 | 19 | - |

## Flux

13 Ready, 0 not Ready, 1 suspended (private-repository objects not counted).

## k3s restarts

k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.

| node | starts 24 h | last start | bad conditions |
|---|---|---|---|
| bihar | 0 | - | - |
| karnataka | 2 | 2026-12-29T21:30:00Z | - |

## Host

karnataka, from `headroom.log` at 2026-12-29T21:27:40Z.

| metric | value |
|---|---|
| disk_containerd_gib | 61.8 |
| disk_du_measured_at | 2026-12-29T18:37:18Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 19.6 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 158.2 |
| disk_other_2_gib | 146.4 |
| disk_other_3_gib | 95.2 |
| disk_other_4_gib | 65.7 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 476.3 |
| disk_pool_gib | 58.3 |
| disk_used_gib | 621.9 |
| mem_available_gib | 0.6 |
| psi_io_some_avg10 | 24.54 |
| psi_mem_some_avg10 | 97.15 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 49 |
| var_free_gib | 50 |
| warnings | mem-avail<16G, swap>=80%, /var<80G, mem-pressure>10%, io-pressure>20% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-29T21:01:06Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 75476.3, self:tuna-ci-24.04 216.0, self:tuna-iso-gpu 4.4 | 95337 | 11130 | 0.2/3.9 | 6 | 92/8/0 | 0 | 161 | 408.8/197.2 | 22.9 | 1.0/10.5 | 16.2/30.7 | 52/38/0/10 | 200 | GitHub | job-min/d PaC 0, GitHub 74274, either 1422 |
| tunaOS | hosted-ubuntu 37057.1, self:runs-on=51600864414/runner=kvm-amd64 2697.3, hosted-ubuntu-arm 2085.0 | 64528 | 6006 | 0.1/1.4 | 4 | 92/3/0 | 0 | 886 | 159.4/334.5 | 1.6 | 0.1/0.1 | 0.3/0.7 | 96/2/0/1 | 1020 | GitHub | job-min/d PaC 75, GitHub 37031, either 7998 |
| gtk-office-suite | hosted-ubuntu 17379.8, hosted-ubuntu-arm 170.6 | 20094 | 2520 | 0.0/1.9 | 0 | 93/2/0 | 0 | 1550 | 14906.9/812.6 | 86.5 | 0.1/0.2 | 0.8/7.5 | 90/8/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 10229, either 7320 |
| escape-hatch | hosted-ubuntu 9537.2, hosted-windows 1405.1, hosted-macos 347.3 | 13911 | 2659 | 0.1/1.9 | 4 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 14, GitHub 10366, either 1123 |
| tunaos-packages | hosted-ubuntu 6408.6, hosted-ubuntu-arm 5766.6, self:runs-on=52440329886/runner=chain-amd64 135.1 | 13475 | 1024 | 0.1/1.7 | 4 | 86/11/0 | 0 | 227 | 29.1/60.9 | 1.2 | 0.1/0.2 | 0.2/4.9 | 97/2/0/1 | 10 | GitHub | job-min/d PaC 3, GitHub 9234, either 3312 |
| installer | hosted-ubuntu 3004.5, hosted-ubuntu-arm 231.3, self:tuna-iso-gpu 0.9 | 9039 | 1976 | 0.1/9.6 | 31 | 99/1/0 | 0 | 254 | 339.2/61.0 | 12.0 | 2.5/13.2 | 3.0/36.8 | 49/2/5/44 | 100 | split | job-min/d PaC 302, GitHub 1403, either 1530 |
| compass | hosted-ubuntu 4210.0, hosted-ubuntu-arm 211.8 | 5863 | 955 | 0.1/3.5 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 496, either 3924 |
| spindle | hosted-ubuntu 2540.2, hosted-ubuntu-arm 1.4, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 3907 | 700 | 0.1/7.6 | 13 | 99/1/0 | 0 | 41 | 54.3/34.7 | 11.9 | 3.2/9.3 | 15.8/35.4 | 51/22/0/27 | 250 | split | job-min/d PaC 161, GitHub 8, either 2371 |
| ohio | hosted-ubuntu 2680.9, hosted-ubuntu-arm 444.8 | 3414 | 490 | 0.1/0.7 | 0 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2867, either 258 |
| tromso | hosted-ubuntu 2280.2, hosted-ubuntu-arm 628.0, self:runs-on=51204909237/runner=bst-amd64 12.8 | 3359 | 212 | 0.1/2.7 | 33 | 93/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2988, either 6 |
| [private] | hosted-ubuntu 1858.7, hosted-macos 13.5, hosted-ubuntu-arm 12.3 | 2175 | 672 | 0.1/0.9 | 22 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1849, either 35 |
| bootables | hosted-ubuntu 1687.5 | 1866 | 128 | 0.1/5.0 | 0 | 88/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 189, either 1498 |
| hive-lite | hosted-ubuntu 973.9, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1150 | 156 | 0.2/2.3 | 48 | 89/11/0 | 0 | 48 | 1711.8/5.5 | 320.9 | 1.6/10.0 | 9.4/29.3 | 45/27/2/25 | - | PaC | job-min/d PaC 716, GitHub 0, either 258 |
| tuna-remote | hosted-ubuntu 301.6 | 840 | 83 | 1.7/13.2 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 258, either 43 |
| tuna-auth | hosted-ubuntu 501.4 | 678 | 208 | 0.1/2.8 | 11 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 377 |
| brussels | hosted-ubuntu 293.2, hosted-ubuntu-arm 128.7, self:runs-on=51398259535/runner=bst-amd64/image=ubuntu26-full-x64 5.1 | 563 | 103 | 0.2/3.4 | 23 | 94/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 452, either 4; BuildStream base rebuild suspected: WRONG |
| tuna-mail | hosted-ubuntu 438.2 | 532 | 55 | 0.1/4.3 | 0 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 438 |
| fisherman | hosted-ubuntu 391.2, hosted-ubuntu-arm 9.9 | 497 | 111 | 0.2/2.3 | 16 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 388, either 12 |
| bst-image-template | hosted-ubuntu 433.1 | 465 | 41 | 0.1/0.9 | 0 | 93/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 432, either 0 |
| athens | hosted-ubuntu 349.0 | 406 | 55 | 0.1/0.7 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 349, either 0 |
| ci | hosted-ubuntu 153.4, self:runs-on=51434699741/runner=konflux-amd64 41.1, self:runs-on=51522101743/runner=konflux-amd64 38.4 | 360 | 21 | 0.1/0.3 | 0 | 90/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 227, either 127 |
| remora | hosted-ubuntu 300.2 | 354 | 92 | 0.2/1.5 | 13 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 293, either 6 |
| blueshell | hosted-ubuntu 245.3, hosted-ubuntu-arm 20.1 | 300 | 43 | 0.1/1.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 54, either 211 |
| iso-builder | hosted-ubuntu 204.1, self:tuna-iso-gpu 29.5, hosted-windows 0.8 | 264 | 62 | 0.1/0.8 | 18 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 230, either 4 |
| bootc-vdi | hosted-ubuntu 242.0 | 250 | 26 | 0.1/0.5 | 0 | 67/28/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 238, either 3 |
| docs | hosted-ubuntu 74.7, hosted-macos 9.4 | 222 | 183 | 0.2/1.1 | 7 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 41, either 40 |
| .github | hosted-ubuntu 11.5 | 149 | 88 | 0.1/3.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 11 |
| tacklebox | hosted-ubuntu 134.8, hosted-ubuntu-arm 0.6, hosted-macos 0.4 | 148 | 50 | 0.1/0.4 | 20 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 95, either 41 |
| tuta-unofficial-sdk | hosted-ubuntu 122.5 | 140 | 20 | 0.1/1.3 | 0 | 100/0/0 | 30 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 120, either 1 |
| bluefin-cli | hosted-ubuntu 71.6, hosted-windows 21.1, hosted-macos 6.6 | 140 | 115 | 0.1/0.8 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 92, either 6 |
| gnome-extensions-store | hosted-ubuntu 61.8, hosted-ubuntu-arm 4.0 | 93 | 37 | 0.1/2.4 | 0 | 98/2/0 | 3 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 43, either 22 |
| proton-unofficial-sdk | hosted-ubuntu 35.4, hosted-ubuntu-arm 16.6 | 88 | 37 | 0.5/2.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 52 |
| Tavern | hosted-ubuntu 59.8 | 73 | 67 | 0.1/0.3 | 9 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 47, either 12 |
| mandelbrot | hosted-ubuntu 62.0 | 65 | 9 | 0.1/0.7 | 11 | 94/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 50, either 11 |
| bst-ci | hosted-ubuntu 41.4 | 62 | 28 | 0.1/1.1 | 15 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 40, either 1 |
| tuna-system | hosted-ubuntu 46.1, hosted-ubuntu-arm 4.4 | 60 | 45 | 0.1/0.3 | 0 | 91/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 49, either 1 |
| quickcast | hosted-ubuntu 43.7 | 57 | 24 | 0.1/1.0 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 43 |
| valent | hosted-ubuntu 37.0, hosted-ubuntu-arm 3.9 | 41 | 9 | 0.1/0.1 | 0 | 63/37/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 32, either 8 |
| homebrew-tap | hosted-ubuntu 20.6 | 25 | 26 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 18, either 1 |
| ccleft | hosted-ubuntu 10.2 | 16 | 17 | 0.1/0.8 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 10 |
