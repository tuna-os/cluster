# Cluster report

Generated 2026-12-29T02:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 87% full | [tuna-os/cluster#228](https://github.com/tuna-os/cluster/issues/228) | [Nodes](#nodes) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 1 waiting now; history since 2026-12-28T05:02:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 21 | 0.1 | 1.2 | 1.7 |
| last 24 h | 173 | 0.1 | 0.1 | 1.7 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-28T05:02:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 5 | 0.0/0.0/0.0 | 22 | 0.0/0.0/0.6 |
| tuna-os/gtk-office-suite | 1 | 10 | 0.0/0.0/0.4 | 77 | 0.0/0.0/0.4 |
| tuna-os/installer | 0 | 0 | - | 6 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 3 | 0.0/0.0/0.0 | 29 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 0 | - | 8 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 73 | 92 | 8 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 29 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 22 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 8 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 6 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

| namespace | reason | pods | oldest min |
|---|---|---|---|
| pac-tuna-os | scheduled, starting | 1 | 2 |

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 2.4 (10%) | 5% | 6% (90 min) | 62.6 | 7.1 (11%) | 11.3 (18%) |
| karnataka | 28.0 | 4.0 (14%) | 26% | 41% (90 min) | 111.0 | 31.3 (28%) | 67.8 (61%) |

CPU requests by namespace (cores): bihar: `pac-tuna-os` 1.1, `(other namespaces)` 0.6, `registry-cache` 0.3, `hive-lite` 0.2, `build-cache` 0.1; karnataka: `(other namespaces)` 2.4, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1, `namespace-lister` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 1 | 24 | 4 |
| hive-lite/hive-lite | requests.cpu | 250m | 8 | 3 |
| hive-lite/hive-lite | requests.memory | 0.2 GiB | 16.0 GiB | 2 |
| pac-tuna-os/pac-tuna-os | pods | 3 | 60 | 5 |
| pac-tuna-os/pac-tuna-os | requests.cpu | 1150m | 44 | 3 |
| pac-tuna-os/pac-tuna-os | requests.memory | 2.4 GiB | 96.0 GiB | 2 |
| tuna-ci/runner-ceiling | pods | 0 | 14 | 0 |
| tuna-ci/runner-ceiling | requests.cpu | 0 | 28 | 0 |
| tuna-ci/runner-ceiling | requests.memory | 0.0 GiB | 82.0 GiB | 0 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 796.8 | 915.8 | 87 | 14 |
| build-cache/sccache | bihar | 833.7 | 1903.7 | 44 | 0 |
| registry-cache/zot-build-cache | bihar | 833.8 | 1903.7 | 44 | 0 |
| registry-cache/zot-data | bihar | 833.7 | 1903.7 | 44 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 383.6 | 1861.9 | 21 | 1 |
| hive-lite/reef-data-bihar | bihar | 383.6 | 1861.9 | 21 | 1 |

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

karnataka, from `headroom.log` at 2026-12-29T01:57:05Z.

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
| mem_available_gib | 41.5 |
| node_bihar | cpu 1%, mem 11% |
| node_karnataka | cpu 43%, mem 56% |
| psi_io_some_avg10 | 12.54 |
| psi_mem_some_avg10 | 0.72 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 47 |
| var_free_gib | 102 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-29T02:00:49Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 110195.1, self:tuna-ci-24.04 249.5, self:tuna-iso-gpu 4.2 | 137121 | 13980 | 0.3/5.6 | 5 | 81/12/0 | 0 | 363 | 12448.2/394.2 | 308.5 | 0.6/6.2 | 17.6/37.2 | 34/48/0/18 | 200 | GitHub | job-min/d PaC 0, GitHub 109122, either 1326 |
| tunaOS | hosted-ubuntu 51145.4, self:runs-on=51600864414/runner=kvm-amd64 3060.4, hosted-ubuntu-arm 1763.3 | 96274 | 6307 | 0.1/5.6 | 4 | 94/4/0 | 0 | 1274 | 697.6/802.5 | 4.9 | 0.1/1.8 | 0.3/9.7 | 89/6/1/4 | 1020 | GitHub | job-min/d PaC 187, GitHub 49974, either 8229 |
| gtk-office-suite | hosted-ubuntu 20358.4, hosted-ubuntu-arm 229.7 | 41087 | 2907 | 0.1/15.1 | 0 | 88/5/0 | 0 | 1503 | 13331.5/784.4 | 79.8 | 0.1/0.3 | 0.8/8.0 | 90/9/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 10430, either 10157 |
| escape-hatch | hosted-ubuntu 11432.8, hosted-windows 1742.5, hosted-macos 439.8 | 20072 | 3093 | 0.3/11.5 | 5 | 95/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 20, GitHub 12862, either 985 |
| installer | hosted-ubuntu 1488.7, hosted-ubuntu-arm 143.5, self:tuna-iso-gpu 0.7 | 13422 | 908 | 7.8/28.1 | 29 | 98/2/0 | 0 | 308 | 366.3/78.3 | 10.7 | 1.6/12.1 | 3.2/30.8 | 56/2/4/37 | 100 | split | job-min/d PaC 126, GitHub 600, either 906 |
| tunaos-packages | hosted-ubuntu 4830.1, hosted-ubuntu-arm 3393.4, self:runs-on=51063689513/runner=chain-amd64 641.7 | 13291 | 1476 | 0.5/7.5 | 3 | 89/9/0 | 0 | 269 | 50.9/93.6 | 1.7 | 0.1/0.4 | 0.3/5.1 | 90/9/0/1 | 10 | GitHub | job-min/d PaC 4, GitHub 4561, either 4530 |
| spindle | hosted-ubuntu 2691.4, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 5715 | 698 | 1.2/12.7 | 13 | 96/2/0 | 0 | 41 | 54.3/34.7 | 11.9 | 3.2/9.3 | 15.8/35.4 | 51/22/0/27 | 250 | split | job-min/d PaC 186, GitHub 8, either 2500 |
| compass | hosted-ubuntu 3407.6, hosted-ubuntu-arm 163.8 | 5043 | 762 | 0.3/4.8 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 365, either 3205 |
| tromso | hosted-ubuntu 1936.8, hosted-ubuntu-arm 628.0, self:runs-on=51060224235/runner=bst-amd64 20.9 | 3904 | 269 | 0.7/13.3 | 33 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2642, either 9 |
| bootables | hosted-ubuntu 2303.5 | 3290 | 193 | 3.6/11.2 | 0 | 81/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 292, either 2010 |
| [private] | hosted-ubuntu 2033.2, hosted-macos 15.6, hosted-ubuntu-arm 14.0 | 3126 | 744 | 0.2/3.1 | 24 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2024, either 37 |
| ohio | hosted-ubuntu 2088.8, hosted-ubuntu-arm 291.3 | 3051 | 407 | 0.1/1.3 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2153, either 226 |
| brussels | hosted-ubuntu 935.2, hosted-ubuntu-arm 128.7, self:runs-on=51102895058/runner=bst-amd64/image=ubuntu26-full-x64 12.3 | 2417 | 192 | 2.4/18.8 | 22 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1113, either 8; BuildStream base rebuild suspected: WRONG |
| tuna-remote | hosted-ubuntu 444.8 | 1213 | 115 | 1.6/18.2 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 397, either 47 |
| hive-lite | hosted-ubuntu 875.3, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1174 | 159 | 0.2/4.2 | 47 | 94/6/0 | 0 | 115 | 3288.2/11.8 | 257.2 | 0.2/4.6 | 5.6/26.4 | 65/13/1/21 | - | PaC | job-min/d PaC 616, GitHub 0, either 259 |
| docs | hosted-ubuntu 110.1, hosted-macos 19.0 | 1046 | 290 | 0.7/8.8 | 7 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 73, either 51 |
| athens | hosted-ubuntu 383.2 | 914 | 74 | 2.0/17.0 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 383, either 0 |
| tuna-auth | hosted-ubuntu 408.4 | 763 | 211 | 0.2/5.8 | 13 | 98/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 284 |
| bst-image-template | hosted-ubuntu 492.8 | 578 | 46 | 0.1/5.3 | 0 | 93/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 492, either 0 |
| fisherman | hosted-ubuntu 398.7, hosted-ubuntu-arm 8.3 | 555 | 97 | 0.4/3.6 | 16 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 396, either 10 |
| tuna-mail | hosted-ubuntu 413.0 | 504 | 51 | 0.1/6.2 | 0 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 412 |
| ci | hosted-ubuntu 103.2, self:runs-on=51137026052/runner=konflux-amd64 48.0, self:runs-on=51434699741/runner=konflux-amd64 47.9 | 480 | 25 | 0.1/1.5 | 0 | 91/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 347, either 76 |
| remora | hosted-ubuntu 303.4 | 467 | 91 | 0.5/8.4 | 13 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 297, either 6 |
| blueshell | hosted-ubuntu 244.6, hosted-ubuntu-arm 21.0 | 344 | 45 | 0.1/4.0 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 57, either 208 |
| iso-builder | hosted-ubuntu 178.4 | 295 | 71 | 0.3/5.6 | 17 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 173, either 5 |
| tuna-system | hosted-ubuntu 56.3, hosted-ubuntu-arm 6.6 | 273 | 56 | 1.8/14.4 | 0 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 60, either 2 |
| tacklebox | hosted-ubuntu 146.4, hosted-ubuntu-arm 0.6, hosted-macos 0.4 | 260 | 55 | 0.2/7.0 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 97, either 50 |
| Tavern | hosted-ubuntu 66.3 | 246 | 76 | 0.1/10.3 | 9 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 13 |
| .github | hosted-ubuntu 10.7 | 229 | 83 | 0.1/10.2 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 10 |
| tuta-unofficial-sdk | hosted-ubuntu 140.4 | 221 | 29 | 0.8/8.8 | 0 | 100/0/0 | 21 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 138, either 2 |
| bst-ci | hosted-ubuntu 38.1 | 214 | 36 | 2.8/11.0 | 22 | 91/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 35, either 2 |
| bootc-vdi | hosted-ubuntu 202.9 | 210 | 22 | 0.1/0.5 | 0 | 68/27/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 199, either 3 |
| quickcast | hosted-ubuntu 61.1 | 159 | 31 | 0.2/9.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 61 |
| bluefin-cli | hosted-ubuntu 66.2, hosted-windows 20.4, hosted-macos 6.2 | 157 | 104 | 0.2/1.5 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 86, either 6 |
| proton-unofficial-sdk | hosted-ubuntu 36.8, hosted-ubuntu-arm 16.9 | 120 | 39 | 0.8/4.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 53 |
| mandelbrot | hosted-ubuntu 84.7 | 106 | 12 | 0.2/5.9 | 11 | 94/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 70, either 14 |
| homebrew-tap | hosted-ubuntu 24.7 | 90 | 27 | 0.5/6.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 22, either 1 |
| gnome-extensions-store | hosted-ubuntu 57.6, hosted-ubuntu-arm 3.8 | 89 | 35 | 0.1/2.5 | 0 | 98/2/0 | 4 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 40, either 21 |
| ccleft | hosted-ubuntu 12.6 | 49 | 21 | 0.2/6.5 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
| scoop-bucket | hosted-ubuntu 2.7 | 27 | 17 | 0.2/5.7 | 0 | 84/16/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
