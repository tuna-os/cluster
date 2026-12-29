# Cluster report

Generated 2026-12-29T14:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-28T14:39:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 13 | 0.1 | 1.1 | 1.6 |
| last 24 h | 285 | 0.1 | 0.1 | 2.8 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-28T14:38:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 33 | 0.0/0.0/0.6 |
| tuna-os/gtk-office-suite | 0 | 4 | 0.0/0.0/0.0 | 120 | 0.0/0.0/0.8 |
| tuna-os/installer | 0 | 3 | 0.0/0.0/0.0 | 16 | 0.0/0.0/0.8 |
| tuna-os/tunaOS | 0 | 2 | 0.0/0.0/0.0 | 37 | 0.0/0.0/2.7 |
| tuna-os/tunaos-packages | 0 | 1 | 0.0/0.0/0.0 | 17 | 0.0/0.0/0.4 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 120 | 93 | 7 | 0 | 2 | 0.1/0.1 |
| tuna-os/tunaOS | 37 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 33 | 100 | 0 | 0 | 0 | 0.1/0.4 |
| tuna-os/tunaos-packages | 17 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 16 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 2.9 (12%) | 10% | 11% (90 min) | 62.6 | 8.1 (13%) | 22.4 (36%) |
| karnataka | 28.0 | 3.1 (11%) | 13% | 40% (90 min) | 111.0 | 14.5 (13%) | 49.0 (44%) |

CPU requests by namespace (cores): bihar: `hive-lite` 1.8, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1, `default-tenant` 0.1; karnataka: `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1, `namespace-lister` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 4 | 24 | 17 |
| hive-lite/hive-lite | requests.cpu | 1750m | 8 | 22 |
| hive-lite/hive-lite | requests.memory | 3.2 GiB | 16.0 GiB | 20 |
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
| default-tenant/konflux-zot-data | karnataka | 653.9 | 915.8 | 71 | 17 |
| build-cache/sccache | bihar | 946.2 | 1903.7 | 50 | 0 |
| registry-cache/zot-build-cache | bihar | 932.4 | 1903.7 | 49 | 0 |
| registry-cache/zot-data | bihar | 932.4 | 1903.7 | 49 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 432.1 | 1861.9 | 23 | 2 |
| hive-lite/reef-data-bihar | bihar | 432.1 | 1861.9 | 23 | 2 |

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

karnataka, from `headroom.log` at 2026-12-29T14:00:11Z.

| metric | value |
|---|---|
| disk_containerd_gib | 61.6 |
| disk_du_measured_at | 2026-12-29T12:28:01Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 17.6 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 221.0 |
| disk_other_2_gib | 158.2 |
| disk_other_3_gib | 84.0 |
| disk_other_4_gib | 65.0 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 592.6 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 677.8 |
| mem_available_gib | 56.3 |
| node_bihar | cpu 10%, mem 17% |
| node_karnataka | cpu 113%, mem 45% |
| psi_io_some_avg10 | 0.00 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 48 |
| var_free_gib | 151 |
| warnings | swap>=80%, karnataka-hot |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-29T13:01:08Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 71966.0, self:tuna-ci-24.04 161.1, self:tuna-iso-gpu 4.2 | 87743 | 10193 | 0.2/3.4 | 6 | 91/9/0 | 0 | 246 | 9559.4/259.3 | 349.6 | 0.8/7.1 | 17.3/39.4 | 41/41/0/18 | 200 | GitHub | job-min/d PaC 0, GitHub 70861, either 1269 |
| tunaOS | hosted-ubuntu 45642.6, self:runs-on=51600864414/runner=kvm-amd64 2697.3, hosted-ubuntu-arm 1695.2 | 85898 | 6115 | 0.1/3.0 | 4 | 94/4/0 | 0 | 1035 | 407.4/527.3 | 3.5 | 0.1/0.6 | 0.3/4.9 | 93/3/1/3 | 1020 | GitHub | job-min/d PaC 141, GitHub 44616, either 8126 |
| gtk-office-suite | hosted-ubuntu 18721.0, hosted-ubuntu-arm 262.8 | 34451 | 2842 | 0.1/14.4 | 0 | 92/4/0 | 0 | 1526 | 14244.1/806.4 | 84.0 | 0.1/0.3 | 0.8/7.8 | 90/8/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 11112, either 7871 |
| escape-hatch | hosted-ubuntu 10130.7, hosted-windows 1465.6, hosted-macos 381.3 | 16145 | 2722 | 0.1/8.3 | 5 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 15, GitHub 11053, either 1133 |
| tunaos-packages | hosted-ubuntu 6900.1, hosted-ubuntu-arm 6162.6, self:runs-on=52440329886/runner=chain-amd64 135.1 | 15159 | 1083 | 0.2/3.0 | 4 | 86/11/0 | 0 | 237 | 38.6/69.1 | 1.5 | 0.1/0.3 | 0.2/5.1 | 95/3/0/1 | 10 | GitHub | job-min/d PaC 3, GitHub 9959, either 3474 |
| installer | hosted-ubuntu 1867.2, hosted-ubuntu-arm 161.9, self:tuna-iso-gpu 0.9 | 11914 | 1103 | 2.4/20.6 | 27 | 99/1/0 | 0 | 279 | 346.9/66.9 | 11.2 | 1.9/13.2 | 3.0/33.8 | 52/2/5/41 | 100 | split | job-min/d PaC 155, GitHub 679, either 1194 |
| spindle | hosted-ubuntu 2509.5, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 6883 | 648 | 1.7/19.0 | 14 | 96/2/0 | 0 | 41 | 54.3/34.7 | 11.9 | 3.2/9.3 | 15.8/35.4 | 51/22/0/27 | 250 | split | job-min/d PaC 215, GitHub 8, either 2289 |
| compass | hosted-ubuntu 3516.6, hosted-ubuntu-arm 165.2 | 5197 | 791 | 0.3/4.7 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 386, either 3294 |
| tromso | hosted-ubuntu 2109.6, hosted-ubuntu-arm 628.0, self:runs-on=51090358062/runner=bst-amd64 15.7 | 3935 | 236 | 0.4/10.0 | 32 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2814, either 9 |
| ohio | hosted-ubuntu 2438.3, hosted-ubuntu-arm 426.7 | 3401 | 462 | 0.1/1.1 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2622, either 242 |
| [private] | hosted-ubuntu 2174.9, hosted-ubuntu-arm 23.6, hosted-macos 21.6 | 3334 | 800 | 0.1/2.5 | 26 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2181, either 38 |
| bootables | hosted-ubuntu 2280.3 | 3238 | 190 | 3.6/11.2 | 0 | 81/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 292, either 1987 |
| brussels | hosted-ubuntu 765.4, hosted-ubuntu-arm 128.7, self:runs-on=51102895058/runner=bst-amd64/image=ubuntu26-full-x64 9.9 | 1782 | 145 | 1.3/18.6 | 20 | 93/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 927, either 6; BuildStream base rebuild suspected: WRONG |
| tuna-remote | hosted-ubuntu 444.8 | 1213 | 115 | 1.6/18.2 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 397, either 47 |
| hive-lite | hosted-ubuntu 884.4, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1151 | 159 | 0.2/3.9 | 45 | 94/6/0 | 0 | 71 | 1664.8/7.4 | 211.0 | 0.4/7.0 | 8.3/28.3 | 55/18/1/25 | - | PaC | job-min/d PaC 605, GitHub 0, either 279 |
| athens | hosted-ubuntu 410.9 | 949 | 76 | 2.0/16.9 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 410, either 0 |
| docs | hosted-ubuntu 95.8, hosted-macos 13.2 | 717 | 225 | 0.4/7.4 | 7 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 61, either 44 |
| tuna-auth | hosted-ubuntu 404.4 | 705 | 205 | 0.2/4.5 | 13 | 98/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 280 |
| tuna-mail | hosted-ubuntu 439.3 | 536 | 55 | 0.1/5.5 | 0 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 439 |
| bst-image-template | hosted-ubuntu 478.2 | 535 | 44 | 0.1/3.4 | 0 | 93/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 477, either 0 |
| fisherman | hosted-ubuntu 364.3, hosted-ubuntu-arm 9.2 | 471 | 104 | 0.2/2.3 | 16 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 361, either 11 |
| ci | hosted-ubuntu 124.4, self:runs-on=51137026052/runner=konflux-amd64 48.0, self:runs-on=51434699741/runner=konflux-amd64 47.9 | 429 | 19 | 0.1/0.3 | 0 | 92/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 300, either 98 |
| tuna-system | hosted-ubuntu 73.0, hosted-ubuntu-arm 8.5 | 345 | 72 | 1.8/14.4 | 0 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 78, either 2 |
| remora | hosted-ubuntu 288.2 | 339 | 88 | 0.2/1.5 | 13 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 282, either 6 |
| blueshell | hosted-ubuntu 236.8, hosted-ubuntu-arm 18.6 | 296 | 41 | 0.1/1.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 49, either 205 |
| iso-builder | hosted-ubuntu 198.9, self:tuna-iso-gpu 29.5, hosted-macos 1.3 | 279 | 57 | 0.2/2.8 | 16 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 226, either 4 |
| bootc-vdi | hosted-ubuntu 202.9 | 210 | 22 | 0.1/0.5 | 0 | 68/27/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 199, either 3 |
| tacklebox | hosted-ubuntu 139.7, hosted-ubuntu-arm 0.6, hosted-macos 0.4 | 202 | 52 | 0.1/1.3 | 19 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 96, either 44 |
| tuta-unofficial-sdk | hosted-ubuntu 129.7 | 184 | 25 | 0.4/7.6 | 0 | 100/0/0 | 25 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 127, either 1 |
| bluefin-cli | hosted-ubuntu 68.0, hosted-windows 21.0, hosted-macos 6.3 | 161 | 107 | 0.2/1.5 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 88, either 6 |
| quickcast | hosted-ubuntu 61.1 | 158 | 31 | 0.2/9.9 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 61 |
| bst-ci | hosted-ubuntu 48.8 | 139 | 39 | 0.4/6.7 | 14 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 46, either 1 |
| .github | hosted-ubuntu 11.0 | 137 | 86 | 0.1/2.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 11 |
| gnome-extensions-store | hosted-ubuntu 57.6, hosted-ubuntu-arm 3.8 | 89 | 35 | 0.1/2.5 | 0 | 98/2/0 | 4 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 40, either 21 |
| proton-unofficial-sdk | hosted-ubuntu 35.4, hosted-ubuntu-arm 16.6 | 87 | 36 | 0.5/2.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 51 |
| Tavern | hosted-ubuntu 59.8 | 73 | 67 | 0.1/0.3 | 9 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 47, either 12 |
| mandelbrot | hosted-ubuntu 62.0 | 65 | 9 | 0.1/0.7 | 11 | 94/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 50, either 11 |
| homebrew-tap | hosted-ubuntu 15.0 | 27 | 18 | 0.1/0.8 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 13, either 1 |
| ccleft | hosted-ubuntu 10.2 | 16 | 17 | 0.1/0.8 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 10 |
| agents | hosted-ubuntu 8.4 | 11 | 4 | 0.2/2.2 | 0 | 93/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 8 |
