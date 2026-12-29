# Cluster report

Generated 2026-12-29T07:37:02Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 83% full | [tuna-os/cluster#241](https://github.com/tuna-os/cluster/issues/241) | [Nodes](#nodes) |
| Disk tuna-ci-scratch on karnataka 83% full | [tuna-os/cluster#242](https://github.com/tuna-os/cluster/issues/242) | [Nodes](#nodes) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-28T10:22:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 7 | 0.1 | 0.1 | 0.1 |
| last 24 h | 211 | 0.1 | 0.1 | 2.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-28T10:22:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 4 | 0.0/0.1/0.1 | 31 | 0.0/0.0/0.6 |
| tuna-os/gtk-office-suite | 0 | 2 | 0.0/0.0/0.0 | 91 | 0.0/0.0/0.8 |
| tuna-os/installer | 0 | 0 | - | 7 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 0 | - | 29 | 0.0/0.0/2.7 |
| tuna-os/tunaos-packages | 0 | 0 | - | 11 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 91 | 93 | 7 | 0 | 2 | 0.1/0.1 |
| tuna-os/cluster | 31 | 100 | 0 | 0 | 0 | 0.1/0.4 |
| tuna-os/tunaOS | 29 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 11 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 7 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 1.8 (8%) | 14% | 22% (90 min) | 62.6 | 5.8 (9%) | 7.6 (12%) |
| karnataka | 28.0 | 7.1 (25%) | 113% | 114% (90 min) | 111.0 | 30.5 (27%) | 50.4 (45%) |

CPU requests by namespace (cores): bihar: `hive-lite` 0.8, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `tuna-ci` 4.0, `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 2 | 24 | 8 |
| hive-lite/hive-lite | requests.cpu | 750m | 8 | 9 |
| hive-lite/hive-lite | requests.memory | 1.2 GiB | 16.0 GiB | 8 |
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
| default-tenant/konflux-zot-data | karnataka | 760.2 | 915.8 | 83 | 14 |
| tuna-ci/tuna-iso-gpu-runner-2px6v-containers-root | karnataka | 760.5 | 915.8 | 83 | 14 |
| tuna-ci/tuna-iso-gpu-runner-2px6v-containers-runner | karnataka | 760.5 | 915.8 | 83 | 14 |
| tuna-ci/tuna-iso-gpu-runner-2px6v-work | karnataka | 760.5 | 915.8 | 83 | 14 |
| build-cache/sccache | bihar | 860.3 | 1903.7 | 45 | 0 |
| registry-cache/zot-build-cache | bihar | 860.3 | 1903.7 | 45 | 0 |
| registry-cache/zot-data | bihar | 860.3 | 1903.7 | 45 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 410.1 | 1861.9 | 22 | 1 |
| hive-lite/reef-data-bihar | bihar | 410.1 | 1861.9 | 22 | 1 |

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

karnataka, from `headroom.log` at 2026-12-29T07:28:26Z.

| metric | value |
|---|---|
| disk_containerd_gib | 59.9 |
| disk_du_measured_at | 2026-12-29T06:25:30Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 0.0 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 217.8 |
| disk_other_2_gib | 158.2 |
| disk_other_3_gib | 97.8 |
| disk_other_4_gib | 65.0 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 609.0 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 674.8 |
| mem_available_gib | 57.1 |
| node_bihar | cpu 6%, mem 9% |
| node_karnataka | cpu 36%, mem 43% |
| psi_io_some_avg10 | 29.49 |
| psi_mem_some_avg10 | 0.68 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 48 |
| var_free_gib | 131 |
| warnings | swap>=80%, io-pressure>20% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-29T07:00:48Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 103809.1, self:tuna-ci-24.04 244.8, self:tuna-iso-gpu 4.2 | 130906 | 13727 | 0.3/5.2 | 5 | 77/12/0 | 0 | 329 | 12577.7/342.3 | 344.1 | 0.7/6.5 | 17.4/37.5 | 34/48/0/18 | 200 | GitHub | job-min/d PaC 0, GitHub 102721, either 1336 |
| tunaOS | hosted-ubuntu 49054.5, self:runs-on=51600864414/runner=kvm-amd64 2956.7, hosted-ubuntu-arm 1783.4 | 91181 | 6270 | 0.1/5.0 | 4 | 94/4/0 | 0 | 1196 | 622.0/732.0 | 4.7 | 0.1/1.8 | 0.3/8.6 | 91/5/2/3 | 1020 | GitHub | job-min/d PaC 192, GitHub 48855, either 8287 |
| gtk-office-suite | hosted-ubuntu 19364.3, hosted-ubuntu-arm 229.7 | 35923 | 2923 | 0.1/13.1 | 0 | 91/5/0 | 0 | 1505 | 13740.5/799.7 | 82.2 | 0.1/0.3 | 0.8/7.9 | 90/8/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 10655, either 8938 |
| escape-hatch | hosted-ubuntu 11639.9, hosted-windows 1675.5, hosted-macos 419.9 | 18533 | 2968 | 0.3/9.8 | 5 | 94/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 18, GitHub 13026, either 988 |
| tunaos-packages | hosted-ubuntu 7584.3, hosted-ubuntu-arm 6591.1, self:runs-on=51063689513/runner=chain-amd64 628.0 | 17243 | 1285 | 0.3/4.8 | 4 | 85/13/0 | 0 | 243 | 42.4/69.3 | 1.6 | 0.1/0.4 | 0.2/5.1 | 94/5/0/1 | 10 | GitHub | job-min/d PaC 3, GitHub 11053, either 3851 |
| installer | hosted-ubuntu 1435.9, hosted-ubuntu-arm 139.4, self:tuna-iso-gpu 0.7 | 12509 | 897 | 7.5/27.0 | 28 | 98/2/0 | 0 | 273 | 346.8/65.5 | 11.4 | 1.9/13.2 | 3.2/34.1 | 51/2/5/42 | 100 | split | job-min/d PaC 120, GitHub 551, either 904 |
| spindle | hosted-ubuntu 2691.4, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 5716 | 699 | 1.2/12.7 | 13 | 96/2/0 | 0 | 41 | 54.3/34.7 | 11.9 | 3.2/9.3 | 15.8/35.4 | 51/22/0/27 | 250 | split | job-min/d PaC 186, GitHub 8, either 2500 |
| compass | hosted-ubuntu 3455.5, hosted-ubuntu-arm 163.8 | 5113 | 774 | 0.3/4.8 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 375, either 3243 |
| tromso | hosted-ubuntu 2181.6, hosted-ubuntu-arm 628.0, self:runs-on=51060224235/runner=bst-amd64 19.4 | 4080 | 244 | 0.5/12.7 | 32 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2895, either 10 |
| [private] | hosted-ubuntu 2163.3, hosted-macos 25.1, hosted-ubuntu-arm 23.9 | 3491 | 790 | 0.2/3.6 | 24 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2174, either 38 |
| ohio | hosted-ubuntu 2195.0, hosted-ubuntu-arm 378.8 | 3318 | 440 | 0.1/1.3 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2331, either 242 |
| bootables | hosted-ubuntu 2303.5 | 3290 | 193 | 3.6/11.2 | 0 | 81/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 292, either 2010 |
| brussels | hosted-ubuntu 801.1, hosted-ubuntu-arm 128.7, self:runs-on=51102895058/runner=bst-amd64/image=ubuntu26-full-x64 11.8 | 2036 | 170 | 1.9/17.2 | 21 | 90/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 978, either 7; BuildStream base rebuild suspected: WRONG |
| tuna-remote | hosted-ubuntu 444.8 | 1213 | 115 | 1.6/18.2 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 397, either 47 |
| hive-lite | hosted-ubuntu 890.2, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1060 | 162 | 0.2/1.9 | 45 | 94/6/0 | 0 | 84 | 1623.6/8.8 | 174.0 | 0.2/6.0 | 7.5/27.3 | 60/15/1/24 | - | PaC | job-min/d PaC 610, GitHub 0, either 279 |
| athens | hosted-ubuntu 383.2 | 914 | 74 | 2.0/17.0 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 383, either 0 |
| docs | hosted-ubuntu 109.0, hosted-macos 19.1 | 826 | 269 | 0.5/6.0 | 7 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 75, either 49 |
| tuna-auth | hosted-ubuntu 404.4 | 705 | 205 | 0.2/4.5 | 13 | 98/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 280 |
| fisherman | hosted-ubuntu 465.2, hosted-ubuntu-arm 9.7 | 643 | 113 | 0.3/3.4 | 16 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 463, either 11 |
| bst-image-template | hosted-ubuntu 502.0 | 588 | 47 | 0.1/5.3 | 0 | 93/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 501, either 0 |
| tuna-mail | hosted-ubuntu 413.0 | 504 | 51 | 0.1/6.2 | 0 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 412 |
| ci | hosted-ubuntu 116.3, self:runs-on=51137026052/runner=konflux-amd64 48.0, self:runs-on=51434699741/runner=konflux-amd64 47.9 | 496 | 25 | 0.1/1.5 | 0 | 91/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 347, either 89 |
| blueshell | hosted-ubuntu 244.7, hosted-ubuntu-arm 21.0 | 344 | 45 | 0.1/4.0 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 57, either 208 |
| tuna-system | hosted-ubuntu 70.2, hosted-ubuntu-arm 8.2 | 334 | 70 | 1.8/14.4 | 0 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 75, either 2 |
| remora | hosted-ubuntu 277.8 | 327 | 86 | 0.2/1.5 | 13 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 271, either 6 |
| iso-builder | hosted-ubuntu 168.6 | 271 | 66 | 0.3/5.2 | 15 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 163, either 5 |
| .github | hosted-ubuntu 11.8 | 255 | 92 | 0.1/10.2 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 11 |
| Tavern | hosted-ubuntu 63.6 | 240 | 73 | 0.1/9.7 | 9 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 50, either 13 |
| tuta-unofficial-sdk | hosted-ubuntu 138.8 | 213 | 27 | 0.8/8.2 | 0 | 100/0/0 | 23 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 136, either 2 |
| bootc-vdi | hosted-ubuntu 202.9 | 210 | 22 | 0.1/0.5 | 0 | 68/27/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 199, either 3 |
| bst-ci | hosted-ubuntu 44.9 | 196 | 38 | 1.5/10.7 | 20 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 42, either 2 |
| tacklebox | hosted-ubuntu 125.5, hosted-ubuntu-arm 0.6, hosted-macos 0.4 | 184 | 52 | 0.1/1.3 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 78, either 48 |
| quickcast | hosted-ubuntu 61.1 | 159 | 31 | 0.2/9.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 61 |
| bluefin-cli | hosted-ubuntu 66.2, hosted-windows 20.4, hosted-macos 6.2 | 157 | 104 | 0.2/1.5 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 86, either 6 |
| proton-unofficial-sdk | hosted-ubuntu 36.8, hosted-ubuntu-arm 16.9 | 120 | 39 | 0.8/4.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 53 |
| mandelbrot | hosted-ubuntu 84.7 | 106 | 12 | 0.2/5.9 | 11 | 94/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 70, either 14 |
| gnome-extensions-store | hosted-ubuntu 57.6, hosted-ubuntu-arm 3.8 | 89 | 35 | 0.1/2.5 | 0 | 98/2/0 | 4 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 40, either 21 |
| homebrew-tap | hosted-ubuntu 23.2 | 73 | 26 | 0.4/6.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 21, either 1 |
| ccleft | hosted-ubuntu 12.6 | 49 | 21 | 0.2/6.5 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
| agents | hosted-ubuntu 8.4 | 12 | 5 | 0.2/3.0 | 0 | 93/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 8 |
