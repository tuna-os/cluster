# Cluster report

Generated 2026-12-29T04:37:02Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 88% full | [tuna-os/cluster#228](https://github.com/tuna-os/cluster/issues/228) | [Nodes](#nodes) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-28T05:02:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 12 | 0.1 | 1.3 | 1.7 |
| last 24 h | 198 | 0.1 | 0.1 | 1.7 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-28T05:02:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 27 | 0.0/0.0/0.6 |
| tuna-os/gtk-office-suite | 0 | 4 | 0.0/0.0/0.0 | 81 | 0.0/0.0/0.8 |
| tuna-os/installer | 0 | 0 | - | 6 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 5 | 0.0/2.7/2.7 | 36 | 0.0/0.0/2.7 |
| tuna-os/tunaos-packages | 0 | 1 | 0.0/0.0/0.0 | 11 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 81 | 92 | 8 | 0 | 2 | 0.1/0.1 |
| tuna-os/tunaOS | 36 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 27 | 100 | 0 | 0 | 0 | 0.1/0.2 |
| tuna-os/tunaos-packages | 11 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 6 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 3.8 (16%) | 12% | 9% (90 min) | 62.6 | 9.8 (16%) | 16.6 (26%) |
| karnataka | 28.0 | 3.1 (11%) | 114% | 88% (90 min) | 111.0 | 14.5 (13%) | 50.8 (46%) |

CPU requests by namespace (cores): bihar: `hive-lite` 2.8, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1, `namespace-lister` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 6 | 24 | 25 |
| hive-lite/hive-lite | requests.cpu | 2750m | 8 | 34 |
| hive-lite/hive-lite | requests.memory | 5.2 GiB | 16.0 GiB | 33 |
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
| default-tenant/konflux-zot-data | karnataka | 802.0 | 915.8 | 88 | 14 |
| build-cache/sccache | bihar | 847.9 | 1903.7 | 45 | 0 |
| registry-cache/zot-build-cache | bihar | 847.9 | 1903.7 | 45 | 0 |
| registry-cache/zot-data | bihar | 848.0 | 1903.7 | 45 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 403.4 | 1861.9 | 22 | 1 |
| hive-lite/reef-data-bihar | bihar | 403.4 | 1861.9 | 22 | 1 |

## Pods

Containers waiting in a bad state now, OOMKilled in the last 24 h, or restarted in the last hour.

| namespace | workload | container | pods | waiting | restarts 1 h | restarts total | last OOMKill |
|---|---|---|---|---|---|---|---|
| build-service | deployment/build-service-controller-manager | manager | 1 | - | 5 | 5 | - |

## Flux

13 Ready, 0 not Ready, 1 suspended (private-repository objects not counted).

## k3s restarts

k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.

| node | starts 24 h | last start | bad conditions |
|---|---|---|---|
| bihar | 0 | - | - |
| karnataka | 1 | 2026-12-28T23:32:00Z | - |

## Host

karnataka, from `headroom.log` at 2026-12-29T04:28:04Z.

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
| mem_available_gib | 56.8 |
| node_bihar | cpu 17%, mem 26% |
| node_karnataka | cpu 24%, mem 46% |
| psi_io_some_avg10 | 0.32 |
| psi_mem_some_avg10 | 0.03 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 49 |
| var_free_gib | 129 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-29T04:00:40Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 110637.6, self:tuna-ci-24.04 247.5, self:tuna-iso-gpu 4.2 | 137485 | 13978 | 0.3/5.6 | 5 | 79/11/0 | 0 | 354 | 12513.0/378.2 | 317.7 | 0.6/6.2 | 17.3/37.2 | 35/48/0/17 | 200 | GitHub | job-min/d PaC 0, GitHub 109640, either 1248 |
| tunaOS | hosted-ubuntu 47897.7, self:runs-on=51600864414/runner=kvm-amd64 3060.4, hosted-ubuntu-arm 1763.3 | 90376 | 6121 | 0.1/5.5 | 4 | 94/4/0 | 0 | 1265 | 693.1/803.6 | 4.9 | 0.1/1.8 | 0.3/9.6 | 89/5/1/4 | 1020 | GitHub | job-min/d PaC 181, GitHub 46801, either 8154 |
| gtk-office-suite | hosted-ubuntu 21110.9, hosted-ubuntu-arm 229.7 | 39239 | 2876 | 0.1/13.1 | 0 | 90/6/0 | 0 | 1505 | 13507.4/786.3 | 80.7 | 0.1/0.3 | 0.8/8.0 | 90/9/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 11172, either 10168 |
| escape-hatch | hosted-ubuntu 10929.7, hosted-windows 1797.4, hosted-macos 516.2 | 19293 | 3181 | 0.3/10.8 | 4 | 93/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 18, GitHub 12536, either 981 |
| installer | hosted-ubuntu 1488.7, hosted-ubuntu-arm 149.8, self:tuna-iso-gpu 0.7 | 12945 | 913 | 7.7/25.3 | 28 | 98/2/0 | 0 | 278 | 351.1/68.4 | 11.4 | 1.8/13.0 | 3.4/33.8 | 52/2/5/41 | 100 | split | job-min/d PaC 119, GitHub 588, either 931 |
| tunaos-packages | hosted-ubuntu 4856.9, hosted-ubuntu-arm 3274.9, self:runs-on=51063689513/runner=chain-amd64 641.7 | 12346 | 1568 | 0.4/5.7 | 3 | 90/8/0 | 0 | 268 | 50.1/92.2 | 1.7 | 0.1/0.4 | 0.3/5.1 | 90/9/0/1 | 10 | split | job-min/d PaC 3, GitHub 4196, either 4678 |
| spindle | hosted-ubuntu 2691.4, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 5715 | 698 | 1.2/12.7 | 13 | 96/2/0 | 0 | 41 | 54.4/34.7 | 11.9 | 3.2/9.3 | 15.8/35.4 | 51/22/0/27 | 250 | split | job-min/d PaC 186, GitHub 8, either 2500 |
| compass | hosted-ubuntu 3438.2, hosted-ubuntu-arm 163.8 | 5087 | 769 | 0.3/4.8 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 372, either 3229 |
| tromso | hosted-ubuntu 1779.2, hosted-ubuntu-arm 628.0, self:runs-on=51060224235/runner=bst-amd64 20.9 | 3694 | 254 | 0.7/13.9 | 32 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2485, either 9 |
| bootables | hosted-ubuntu 2303.5 | 3290 | 193 | 3.6/11.2 | 0 | 81/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 292, either 2010 |
| [private] | hosted-ubuntu 2043.7, hosted-macos 15.7, hosted-ubuntu-arm 14.1 | 3144 | 749 | 0.2/3.1 | 24 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2035, either 37 |
| ohio | hosted-ubuntu 2100.9, hosted-ubuntu-arm 291.3 | 3105 | 424 | 0.1/1.3 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2161, either 230 |
| brussels | hosted-ubuntu 811.5, hosted-ubuntu-arm 128.7, self:runs-on=51102895058/runner=bst-amd64/image=ubuntu26-full-x64 11.8 | 2175 | 168 | 2.0/20.0 | 19 | 90/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 988, either 8; BuildStream base rebuild suspected: WRONG |
| tuna-remote | hosted-ubuntu 444.8 | 1213 | 115 | 1.6/18.2 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 397, either 47 |
| docs | hosted-ubuntu 111.4, hosted-macos 19.2 | 1056 | 292 | 0.7/8.8 | 7 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 74, either 52 |
| hive-lite | hosted-ubuntu 872.1, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1038 | 157 | 0.2/1.9 | 47 | 94/6/0 | 0 | 104 | 3319.2/10.9 | 286.9 | 0.2/5.0 | 5.9/26.7 | 63/14/1/22 | - | PaC | job-min/d PaC 612, GitHub 0, either 260 |
| athens | hosted-ubuntu 383.2 | 914 | 74 | 2.0/17.0 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 383, either 0 |
| tuna-auth | hosted-ubuntu 407.3 | 727 | 209 | 0.2/5.8 | 13 | 98/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 283 |
| bst-image-template | hosted-ubuntu 502.0 | 588 | 47 | 0.1/5.3 | 0 | 93/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 501, either 0 |
| fisherman | hosted-ubuntu 421.3, hosted-ubuntu-arm 8.8 | 582 | 103 | 0.3/3.4 | 16 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 418, either 11 |
| tuna-mail | hosted-ubuntu 413.0 | 504 | 51 | 0.1/6.2 | 0 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 412 |
| ci | hosted-ubuntu 113.0, self:runs-on=51137026052/runner=konflux-amd64 48.0, self:runs-on=51434699741/runner=konflux-amd64 47.9 | 498 | 25 | 0.1/1.8 | 0 | 91/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 347, either 86 |
| remora | hosted-ubuntu 303.4 | 467 | 91 | 0.5/8.4 | 13 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 297, either 6 |
| blueshell | hosted-ubuntu 244.6, hosted-ubuntu-arm 21.0 | 344 | 45 | 0.1/4.0 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 57, either 208 |
| tuna-system | hosted-ubuntu 63.2, hosted-ubuntu-arm 7.4 | 303 | 63 | 1.8/14.4 | 0 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 67, either 2 |
| iso-builder | hosted-ubuntu 178.4 | 295 | 71 | 0.3/5.6 | 17 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 173, either 5 |
| tacklebox | hosted-ubuntu 146.4, hosted-ubuntu-arm 0.6, hosted-macos 0.4 | 260 | 55 | 0.2/7.0 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 97, either 50 |
| .github | hosted-ubuntu 11.8 | 255 | 92 | 0.1/10.2 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 11 |
| Tavern | hosted-ubuntu 63.6 | 240 | 73 | 0.1/9.7 | 9 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 50, either 13 |
| tuta-unofficial-sdk | hosted-ubuntu 140.4 | 221 | 29 | 0.8/8.8 | 0 | 100/0/0 | 21 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 138, either 2 |
| bootc-vdi | hosted-ubuntu 202.9 | 210 | 22 | 0.1/0.5 | 0 | 68/27/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 199, either 3 |
| bst-ci | hosted-ubuntu 44.9 | 196 | 38 | 1.5/10.7 | 20 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 42, either 2 |
| quickcast | hosted-ubuntu 61.1 | 159 | 31 | 0.2/9.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 61 |
| bluefin-cli | hosted-ubuntu 66.2, hosted-windows 20.4, hosted-macos 6.2 | 157 | 104 | 0.2/1.5 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 86, either 6 |
| proton-unofficial-sdk | hosted-ubuntu 36.8, hosted-ubuntu-arm 16.9 | 120 | 39 | 0.8/4.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 53 |
| mandelbrot | hosted-ubuntu 84.7 | 106 | 12 | 0.2/5.9 | 11 | 94/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 70, either 14 |
| homebrew-tap | hosted-ubuntu 24.7 | 90 | 27 | 0.5/6.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 22, either 1 |
| gnome-extensions-store | hosted-ubuntu 57.6, hosted-ubuntu-arm 3.8 | 89 | 35 | 0.1/2.5 | 0 | 98/2/0 | 4 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 40, either 21 |
| ccleft | hosted-ubuntu 12.6 | 49 | 21 | 0.2/6.5 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
| scoop-bucket | hosted-ubuntu 2.7 | 27 | 17 | 0.2/5.7 | 0 | 84/16/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
