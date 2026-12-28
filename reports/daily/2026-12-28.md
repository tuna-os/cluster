# Cluster report

Generated 2026-12-28T01:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-27T01:07:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 6 | 0.1 | 0.1 | 0.1 |
| last 24 h | 104 | 0.1 | 0.1 | 0.1 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-27T01:07:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 1 | 0.0/0.0/0.0 | 13 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 4 | 0.0/0.0/0.0 | 38 | 0.0/0.0/0.0 |
| tuna-os/installer | 0 | 0 | - | 1 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 0 | - | 34 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 0 | - | 7 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 35 | 97 | 3 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 34 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 13 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 7 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 1 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 1.7 (7%) | 5% | 4% (90 min) | 62.6 | 5.3 (9%) | 6.2 (10%) |
| karnataka | 28.0 | 7.3 (26%) | 9% | 10% (90 min) | 111.0 | 30.6 (28%) | 44.4 (40%) |

CPU requests by namespace (cores): bihar: `hive-lite` 1.2, `registry-cache` 0.3, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `flux-system` 0.4, `default-tenant` 0.3, `tekton-pipelines` 0.2, `arc-systems` 0.2, `konflux-operator` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 3 | 24 | 12 |
| hive-lite/hive-lite | requests.cpu | 1250m | 8 | 16 |
| hive-lite/hive-lite | requests.memory | 2.2 GiB | 16.0 GiB | 14 |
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
| default-tenant/konflux-zot-data | karnataka | 532.6 | 915.8 | 58 | 16 |
| build-cache/sccache | bihar | 824.7 | 1903.7 | 43 | 0 |
| registry-cache/zot-build-cache | bihar | 824.7 | 1903.7 | 43 | 0 |
| registry-cache/zot-data | bihar | 824.7 | 1903.7 | 43 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 432.0 | 1861.9 | 23 | 1 |
| hive-lite/reef-data-bihar | bihar | 432.0 | 1861.9 | 23 | 1 |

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

karnataka, from `headroom.log` at 2026-12-28T00:58:33Z.

| metric | value |
|---|---|
| disk_containerd_gib | 99.6 |
| disk_du_measured_at | 2026-12-28T00:27:19Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 11.2 |
| disk_kubelet_gib | 14.8 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 188.3 |
| disk_other_2_gib | 117.3 |
| disk_other_3_gib | 66.5 |
| disk_other_4_gib | 16.9 |
| disk_other_5_gib | 10.9 |
| disk_other_gib | 401.4 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 532.8 |
| mem_available_gib | 69.9 |
| node_bihar | cpu 4%, mem 10% |
| node_karnataka | cpu 7%, mem 40% |
| psi_io_some_avg10 | 0.21 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8190 |
| tmp_used_pct | 41 |
| var_free_gib | 187 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-28T01:00:07Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 133023.3, self:tuna-ci-24.04 274.7, self:tuna-iso-gpu 4.2 | 153048 | 16004 | 0.1/4.2 | 4 | 79/12/0 | 0 | 394 | 13303.8/443.5 | 287.0 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 131902, either 1399 |
| tunaOS | hosted-ubuntu 64568.8, hosted-ubuntu-arm 1730.4, self:tuna-iso-gpu 724.1 | 95963 | 6724 | 0.1/5.1 | 4 | 95/4/0 | 0 | 1299 | 10877.0/865.2 | 71.2 | 0.1/2.9 | 0.3/11.0 | 88/6/2/4 | 1020 | GitHub | job-min/d PaC 84, GitHub 60571, either 8369 |
| gtk-office-suite | hosted-ubuntu 16515.1, hosted-ubuntu-arm 217.1 | 33752 | 2737 | 0.1/13.8 | 0 | 89/7/0 | 0 | 1471 | 11946.0/821.7 | 69.0 | 0.1/0.4 | 0.9/8.5 | 89/9/0/2 | 100 | split | job-min/d PaC 0, GitHub 7846, either 8885 |
| iso-builder | hosted-ubuntu 2239.0, hosted-windows 14.6, hosted-macos 9.0 | 25971 | 244 | 0.1/397.5 | 15 | 87/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2252, either 10 |
| escape-hatch | hosted-ubuntu 10850.7, hosted-windows 1891.6, hosted-ubuntu-arm 369.5 | 17528 | 3074 | 0.2/9.3 | 5 | 93/4/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 19, GitHub 12265, either 1127 |
| tunaos-packages | hosted-ubuntu 6017.6, hosted-ubuntu-arm 4129.9, self:runs-on=51063689513/runner=chain-amd64 669.0 | 14565 | 2721 | 0.1/1.3 | 2 | 92/8/0 | 0 | 284 | 64.2/110.9 | 1.9 | 0.1/0.5 | 0.5/5.2 | 86/12/1/1 | 10 | split | job-min/d PaC 5, GitHub 3032, either 8008 |
| installer | hosted-ubuntu 2233.2, hosted-ubuntu-arm 190.2, self:tuna-iso-gpu 0.0 | 8145 | 1425 | 0.2/13.9 | 29 | 97/2/0 | 0 | 395 | 504.2/116.7 | 10.8 | 2.0/14.8 | 3.9/31.6 | 61/4/5/30 | 100 | split | job-min/d PaC 194, GitHub 902, either 1326 |
| spindle | hosted-ubuntu 2322.0, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 4669 | 602 | 0.6/12.5 | 13 | 96/2/0 | 0 | 51 | 76.5/45.7 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 159, GitHub 6, either 2160 |
| compass | hosted-ubuntu 3442.0, hosted-ubuntu-arm 162.4 | 4629 | 775 | 0.2/3.6 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 374, either 3229 |
| tromso | hosted-ubuntu 2036.7, hosted-ubuntu-arm 628.0, self:runs-on=51060224235/runner=bst-amd64 22.5 | 3765 | 275 | 0.5/10.0 | 30 | 90/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2708, either 11 |
| bootables | hosted-ubuntu 2295.1 | 3245 | 192 | 3.3/11.2 | 0 | 81/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 292, either 2002 |
| [private] | hosted-ubuntu 2064.5, hosted-macos 15.0, hosted-ubuntu-arm 13.4 | 3049 | 735 | 0.2/3.0 | 25 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2056, either 36 |
| ohio | hosted-ubuntu 1587.0, hosted-ubuntu-arm 266.2 | 2338 | 356 | 0.1/1.2 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1645, either 207 |
| brussels | hosted-ubuntu 995.5, hosted-ubuntu-arm 128.7, self:runs-on=51102895058/runner=bst-amd64/image=ubuntu26-full-x64 12.8 | 2310 | 235 | 1.0/15.1 | 24 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1148, either 12; BuildStream base rebuild suspected: WRONG |
| hive-lite | hosted-ubuntu 1020.1, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1157 | 189 | 0.2/1.4 | 53 | 94/6/0 | 0 | 126 | 3052.2/13.2 | 205.9 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | PaC | job-min/d PaC 766, GitHub 0, either 253 |
| tuna-remote | hosted-ubuntu 364.6 | 1096 | 109 | 1.7/18.3 | 0 | 91/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 320, either 44 |
| docs | hosted-ubuntu 130.5, hosted-macos 14.4 | 1070 | 346 | 0.2/7.6 | 7 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 4, GitHub 79, either 61 |
| athens | hosted-ubuntu 354.7 | 868 | 72 | 2.1/17.1 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 354, either 0 |
| tuna-auth | hosted-ubuntu 339.7 | 625 | 219 | 0.2/5.1 | 13 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 289 |
| tuna-mail | hosted-ubuntu 523.0 | 569 | 64 | 0.1/1.9 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 522 |
| fisherman | hosted-ubuntu 424.1, hosted-ubuntu-arm 7.7 | 558 | 94 | 0.1/3.6 | 15 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 423, either 8 |
| remora | hosted-ubuntu 333.4 | 485 | 94 | 0.2/8.8 | 13 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 326, either 6 |
| ci | hosted-ubuntu 113.3, self:runs-on=51137026052/runner=konflux-amd64 44.6, self:runs-on=51434699741/runner=konflux-amd64 44.5 | 466 | 27 | 0.3/1.4 | 0 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 397, either 16 |
| bst-image-template | hosted-ubuntu 343.1 | 420 | 61 | 0.1/4.4 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 342, either 0 |
| blueshell | hosted-ubuntu 222.1, hosted-ubuntu-arm 17.2 | 305 | 42 | 0.1/2.7 | 0 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 45, either 193 |
| Tavern | hosted-ubuntu 85.6 | 281 | 113 | 0.1/5.0 | 11 | 91/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 65, either 19 |
| tuna-system | hosted-ubuntu 78.2, hosted-ubuntu-arm 8.1 | 227 | 83 | 0.1/8.1 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 83, either 2 |
| tacklebox | hosted-ubuntu 156.2, hosted-macos 0.7, hosted-ubuntu-arm 0.6 | 218 | 62 | 0.1/1.2 | 19 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 104, either 53 |
| tuta-unofficial-sdk | hosted-ubuntu 147.4 | 214 | 30 | 0.3/8.6 | 0 | 99/1/0 | 19 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 144, either 2 |
| bootc-vdi | hosted-ubuntu 201.6 | 209 | 22 | 0.1/0.5 | 0 | 68/28/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 198, either 3 |
| bst-ci | hosted-ubuntu 42.4 | 187 | 40 | 1.6/8.4 | 23 | 85/15/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 38, either 3 |
| bluefin-cli | hosted-ubuntu 99.6, hosted-windows 31.0, hosted-macos 8.7 | 160 | 152 | 0.1/0.2 | 36 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 129, either 9 |
| .github | hosted-ubuntu 24.5 | 144 | 185 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 24 |
| quickcast | hosted-ubuntu 65.4 | 132 | 32 | 0.1/7.2 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 65 |
| proton-unofficial-sdk | hosted-ubuntu 35.2, hosted-ubuntu-arm 16.1 | 113 | 37 | 0.6/4.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 51 |
| gnome-extensions-store | hosted-ubuntu 51.9, hosted-ubuntu-arm 5.0 | 81 | 33 | 0.1/2.5 | 0 | 99/1/0 | 4 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 37, either 19 |
| mandelbrot | hosted-ubuntu 46.3 | 66 | 8 | 0.8/7.6 | 11 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 35, either 10 |
| homebrew-tap | hosted-ubuntu 24.7 | 51 | 31 | 0.1/2.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 22, either 1 |
| ccleft | hosted-ubuntu 16.6 | 50 | 27 | 0.1/4.8 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 16 |
| scoop-bucket | hosted-ubuntu 2.4 | 21 | 14 | 0.1/5.4 | 0 | 80/20/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
