# Cluster report

Generated 2026-12-29T01:41:39Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 90% full | [tuna-os/cluster#228](https://github.com/tuna-os/cluster/issues/228) | [Nodes](#nodes) |
| Disk tuna-ci-scratch on karnataka 90% full | [tuna-os/cluster#230](https://github.com/tuna-os/cluster/issues/230) | [Nodes](#nodes) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 1 waiting now; history since 2026-12-28T05:02:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 13 | 0.1 | 0.2 | 0.6 |
| last 24 h | 164 | 0.1 | 0.1 | 0.6 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-28T05:02:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 2 | 0.0/0.0/0.0 | 19 | 0.0/0.0/0.6 |
| tuna-os/gtk-office-suite | 0 | 6 | 0.0/0.0/0.0 | 73 | 0.0/0.0/0.1 |
| tuna-os/installer | 0 | 0 | - | 6 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 3 | 0.0/0.0/0.0 | 28 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 0 | - | 8 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 71 | 92 | 8 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 28 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 19 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 8 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 6 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

| namespace | reason | pods | oldest min |
|---|---|---|---|
| default-tenant | scheduled, starting | 2 | 5 |
| pac-tuna-os | scheduled, starting | 2 | 1 |

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 1.4 (6%) | 2% | 7% (90 min) | 62.6 | 5.0 (8%) | 4.9 (8%) |
| karnataka | 28.0 | 7.3 (26%) | 102% | 46% (90 min) | 111.0 | 30.8 (28%) | 64.9 (59%) |

CPU requests by namespace (cores): bihar: `(other namespaces)` 0.6, `registry-cache` 0.3, `hive-lite` 0.2, `build-cache` 0.1, `pac-tuna-os` 0.1; karnataka: `tuna-ci` 4.0, `(other namespaces)` 1.6, `default-tenant` 0.4, `flux-system` 0.4, `arc-systems` 0.2, `konflux-operator` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 1 | 24 | 4 |
| hive-lite/hive-lite | requests.cpu | 250m | 8 | 3 |
| hive-lite/hive-lite | requests.memory | 0.2 GiB | 16.0 GiB | 2 |
| pac-tuna-os/pac-tuna-os | pods | 3 | 60 | 5 |
| pac-tuna-os/pac-tuna-os | requests.cpu | 150m | 44 | 0 |
| pac-tuna-os/pac-tuna-os | requests.memory | 0.3 GiB | 96.0 GiB | 0 |
| tuna-ci/runner-ceiling | pods | 1 | 14 | 7 |
| tuna-ci/runner-ceiling | requests.cpu | 4 | 28 | 14 |
| tuna-ci/runner-ceiling | requests.memory | 16.0 GiB | 82.0 GiB | 20 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 826.6 | 915.8 | 90 | 14 |
| tuna-ci/tuna-iso-gpu-runner-ggrtz-containers-root | karnataka | 826.6 | 915.8 | 90 | 14 |
| tuna-ci/tuna-iso-gpu-runner-ggrtz-containers-runner | karnataka | 826.6 | 915.8 | 90 | 14 |
| tuna-ci/tuna-iso-gpu-runner-ggrtz-work | karnataka | 826.6 | 915.8 | 90 | 14 |
| build-cache/sccache | bihar | 830.7 | 1903.7 | 44 | 0 |
| registry-cache/zot-build-cache | bihar | 830.7 | 1903.7 | 44 | 0 |
| registry-cache/zot-data | bihar | 830.7 | 1903.7 | 44 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 407.5 | 1861.9 | 22 | 1 |
| hive-lite/reef-data-bihar | bihar | 407.5 | 1861.9 | 22 | 1 |

## Pods

None.

## Flux

13 Ready, 0 not Ready, 1 suspended (private-repository objects not counted).

## k3s restarts

k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.

| node | starts 24 h | last start | bad conditions |
|---|---|---|---|
| bihar | 0 | - | - |
| karnataka | 1 | 2026-12-28T23:32:00Z | - |

## Host

karnataka, from `headroom.log` at 2026-12-29T01:27:03Z.

| metric | value |
|---|---|
| disk_containerd_gib | 106.8 |
| disk_du_measured_at | 2026-12-29T00:22:57Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 0.0 |
| disk_kubelet_gib | 14.8 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 158.2 |
| disk_other_2_gib | 88.7 |
| disk_other_3_gib | 80.9 |
| disk_other_4_gib | 65.0 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 494.9 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 622.3 |
| mem_available_gib | 55.3 |
| node_bihar | cpu 11%, mem 10% |
| node_karnataka | cpu 47%, mem 44% |
| psi_io_some_avg10 | 18.25 |
| psi_mem_some_avg10 | 0.34 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 46 |
| var_free_gib | 100 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-29T01:01:32Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 87597.7, self:tuna-ci-24.04 216.1, self:tuna-iso-gpu 4.2 | 108630 | 11784 | 0.3/5.2 | 5 | 82/11/0 | 0 | 365 | 12394.0/394.4 | 305.5 | 0.6/6.2 | 17.5/37.2 | 34/48/0/18 | 200 | GitHub | job-min/d PaC 0, GitHub 86482, either 1335 |
| tunaOS | hosted-ubuntu 49541.0, self:runs-on=51600864414/runner=kvm-amd64 3138.2, hosted-ubuntu-arm 1765.6 | 92248 | 6390 | 0.1/5.3 | 4 | 92/4/0 | 0 | 1272 | 703.5/806.3 | 5.0 | 0.1/1.8 | 0.3/9.9 | 89/6/1/4 | 1020 | GitHub | job-min/d PaC 213, GitHub 48429, either 8284 |
| gtk-office-suite | hosted-ubuntu 18688.3, hosted-ubuntu-arm 229.7 | 36590 | 2840 | 0.1/14.4 | 0 | 89/7/0 | 0 | 1499 | 13245.2/784.1 | 79.5 | 0.1/0.3 | 0.8/8.0 | 90/9/0/1 | 100 | split | job-min/d PaC 0, GitHub 9064, either 9853 |
| escape-hatch | hosted-ubuntu 11401.3, hosted-windows 1770.0, hosted-macos 552.2 | 19185 | 3112 | 0.3/11.3 | 5 | 95/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 18, GitHub 12971, either 987 |
| iso-builder | hosted-ubuntu 1631.8, hosted-windows 1.2, hosted-macos 0.7 | 18399 | 133 | 2.6/407.3 | 10 | 84/14/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1628, either 5 |
| tunaos-packages | hosted-ubuntu 4907.3, hosted-ubuntu-arm 3513.4, self:runs-on=51063689513/runner=chain-amd64 641.7 | 13237 | 1507 | 0.5/7.2 | 3 | 89/10/0 | 0 | 275 | 52.0/99.2 | 1.7 | 0.1/0.4 | 0.3/5.1 | 89/10/0/1 | 10 | split | job-min/d PaC 4, GitHub 4616, either 4671 |
| installer | hosted-ubuntu 1549.7, hosted-ubuntu-arm 149.0, self:tuna-iso-gpu 0.7 | 13215 | 960 | 6.9/27.7 | 29 | 98/2/0 | 0 | 308 | 366.2/78.3 | 10.7 | 1.6/12.1 | 3.2/30.8 | 56/2/4/37 | 100 | split | job-min/d PaC 130, GitHub 614, either 954 |
| spindle | hosted-ubuntu 2691.4, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 5715 | 698 | 1.2/12.7 | 13 | 96/2/0 | 0 | 41 | 54.3/34.7 | 11.9 | 3.2/9.3 | 15.8/35.4 | 51/22/0/27 | 250 | split | job-min/d PaC 186, GitHub 8, either 2500 |
| compass | hosted-ubuntu 3405.1, hosted-ubuntu-arm 163.8 | 5037 | 761 | 0.3/4.8 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 365, either 3203 |
| tromso | hosted-ubuntu 1926.5, hosted-ubuntu-arm 628.0, self:runs-on=51060224235/runner=bst-amd64 20.9 | 3847 | 270 | 0.7/12.5 | 33 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2632, either 9 |
| bootables | hosted-ubuntu 2303.5 | 3290 | 193 | 3.6/11.2 | 0 | 81/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 292, either 2010 |
| [private] | hosted-ubuntu 2030.1, hosted-macos 15.5, hosted-ubuntu-arm 13.9 | 3120 | 743 | 0.2/3.1 | 24 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2021, either 37 |
| ohio | hosted-ubuntu 2074.4, hosted-ubuntu-arm 268.2 | 2970 | 406 | 0.1/1.2 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2114, either 227 |
| brussels | hosted-ubuntu 1135.4, hosted-ubuntu-arm 128.7, self:runs-on=51102895058/runner=bst-amd64/image=ubuntu26-full-x64 12.8 | 2614 | 220 | 1.8/17.9 | 24 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1303, either 9; BuildStream base rebuild suspected: WRONG |
| tuna-remote | hosted-ubuntu 444.8 | 1213 | 115 | 1.6/18.2 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 397, either 47 |
| hive-lite | hosted-ubuntu 889.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1056 | 160 | 0.2/1.9 | 47 | 94/6/0 | 0 | 115 | 3271.2/11.8 | 255.9 | 0.2/4.6 | 5.6/26.4 | 65/13/1/21 | - | PaC | job-min/d PaC 614, GitHub 0, either 275 |
| docs | hosted-ubuntu 110.1, hosted-macos 19.0 | 1046 | 290 | 0.7/8.8 | 7 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 73, either 51 |
| athens | hosted-ubuntu 383.2 | 914 | 74 | 2.0/17.0 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 383, either 0 |
| tuna-auth | hosted-ubuntu 411.8 | 702 | 213 | 0.2/4.5 | 13 | 98/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 287 |
| bst-image-template | hosted-ubuntu 483.6 | 568 | 45 | 0.1/5.3 | 0 | 93/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 483, either 0 |
| fisherman | hosted-ubuntu 398.7, hosted-ubuntu-arm 8.3 | 555 | 97 | 0.4/3.6 | 16 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 396, either 10 |
| tuna-mail | hosted-ubuntu 429.8 | 505 | 53 | 0.1/2.8 | 0 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 429 |
| ci | hosted-ubuntu 112.8, self:runs-on=51137026052/runner=konflux-amd64 48.0, self:runs-on=51434699741/runner=konflux-amd64 47.9 | 492 | 25 | 0.2/1.5 | 0 | 91/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 356, either 76 |
| remora | hosted-ubuntu 303.4 | 467 | 91 | 0.5/8.4 | 13 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 297, either 6 |
| blueshell | hosted-ubuntu 244.6, hosted-ubuntu-arm 21.0 | 344 | 45 | 0.1/4.0 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 57, either 208 |
| tuna-system | hosted-ubuntu 54.9, hosted-ubuntu-arm 6.4 | 267 | 55 | 1.8/14.4 | 0 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 58, either 2 |
| tacklebox | hosted-ubuntu 146.4, hosted-ubuntu-arm 0.6, hosted-macos 0.4 | 260 | 55 | 0.2/7.0 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 97, either 50 |
| Tavern | hosted-ubuntu 69.2 | 245 | 80 | 0.1/6.5 | 9 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 54, either 14 |
| tuta-unofficial-sdk | hosted-ubuntu 140.4 | 221 | 29 | 0.8/8.8 | 0 | 100/0/0 | 21 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 138, either 2 |
| bst-ci | hosted-ubuntu 33.9 | 220 | 34 | 3.5/11.1 | 24 | 87/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 31, either 2 |
| bootc-vdi | hosted-ubuntu 202.9 | 210 | 22 | 0.1/0.5 | 0 | 68/27/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 199, either 3 |
| .github | hosted-ubuntu 10.8 | 162 | 85 | 0.2/4.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 10 |
| quickcast | hosted-ubuntu 61.1 | 159 | 31 | 0.2/9.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 61 |
| bluefin-cli | hosted-ubuntu 66.2, hosted-windows 20.4, hosted-macos 6.2 | 157 | 104 | 0.2/1.5 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 86, either 6 |
| proton-unofficial-sdk | hosted-ubuntu 36.8, hosted-ubuntu-arm 16.9 | 120 | 39 | 0.8/4.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 53 |
| mandelbrot | hosted-ubuntu 84.7 | 106 | 12 | 0.2/5.9 | 11 | 94/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 70, either 14 |
| homebrew-tap | hosted-ubuntu 24.7 | 90 | 27 | 0.5/6.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 22, either 1 |
| gnome-extensions-store | hosted-ubuntu 57.6, hosted-ubuntu-arm 3.8 | 89 | 35 | 0.1/2.5 | 0 | 98/2/0 | 4 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 40, either 21 |
| ccleft | hosted-ubuntu 12.6 | 49 | 21 | 0.2/6.5 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
| scoop-bucket | hosted-ubuntu 2.7 | 27 | 17 | 0.2/5.7 | 0 | 84/16/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
