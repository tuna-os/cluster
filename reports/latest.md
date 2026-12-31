# Cluster report

Generated 2026-12-31T17:37:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

Collectors that failed this run (their sections may be missing): `cache` (RuntimeError: host data has no cache_tuna_desktop_gib, cache_gtk_office_suite_g…)

## Open findings

| finding | issue | section |
|---|---|---|
| /var on karnataka has 27 GiB free | [tuna-os/cluster#313](https://github.com/tuna-os/cluster/issues/313) | [Host](#host) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-30T17:37:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 31 | 0.1 | 0.1 | 0.1 |
| last 24 h | 496 | 0.1 | 0.1 | 1.6 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-30T17:37:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 42 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 11 | 0.0/0.0/0.0 | 101 | 0.0/0.0/1.0 |
| tuna-os/installer | 0 | 4 | 0.0/0.0/0.0 | 127 | 0.0/0.0/0.1 |
| tuna-os/tunaOS | 0 | 5 | 0.0/0.0/0.0 | 120 | 0.0/0.0/0.1 |
| tuna-os/tunaos-packages | 0 | 3 | 0.0/0.0/0.0 | 33 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/installer | 126 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 121 | 99 | 1 | 0 | 2 | 0.1/0.1 |
| tuna-os/gtk-office-suite | 100 | 100 | 0 | 0 | 2 | 0.1/0.1 |
| tuna-os/cluster | 43 | 84 | 16 | 0 | 0 | 0.1/0.2 |
| tuna-os/tunaos-packages | 33 | 94 | 6 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 4.3 (18%) | 30% | 14% (90 min) | 62.6 | 10.8 (17%) | 12.4 (20%) |
| karnataka | 28.0 | 3.1 (11%) | 23% | 37% (90 min) | 111.0 | 14.5 (13%) | 59.3 (53%) |

CPU requests by namespace (cores): bihar: `hive-lite` 3.2, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1, `namespace-lister` 0.1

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
| default-tenant/konflux-zot-data | karnataka | 644.0 | 915.8 | 70 | 15 |
| build-cache/sccache | bihar | 1048.8 | 1903.7 | 55 | 0 |
| registry-cache/zot-build-cache | bihar | 1048.8 | 1903.7 | 55 | 0 |
| registry-cache/zot-data | bihar | 1048.8 | 1903.7 | 55 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 348.5 | 1861.9 | 19 | 1 |
| hive-lite/reef-data-bihar | bihar | 348.5 | 1861.9 | 19 | 1 |

## Pods

None.

## Flux

13 Ready, 0 not Ready, 1 suspended (private-repository objects not counted).

## k3s restarts

k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.

| node | starts 24 h | last start | bad conditions |
|---|---|---|---|
| bihar | 0 | - | - |
| karnataka | 0 | - | - |

## Host

karnataka, from `headroom.log` at 2026-12-31T17:30:12Z.

| metric | value |
|---|---|
| disk_containerd_gib | 62.8 |
| disk_du_measured_at | 2026-12-31T12:23:34Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 16.2 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 174.4 |
| disk_other_2_gib | 170.1 |
| disk_other_3_gib | 96.0 |
| disk_other_4_gib | 72.0 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 578.8 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 663.8 |
| mem_available_gib | 46.8 |
| node_bihar | cpu 31%, mem 14% |
| node_karnataka | cpu 31%, mem 57% |
| psi_io_some_avg10 | 1.48 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 59 |
| var_free_gib | 27 |
| warnings | swap>=80%, /var<80G |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-31T17:01:25Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 47769.7, self:tuna-iso-gpu 14.5, self:tuna-ci-24.04 1.1 | 52268 | 7375 | 0.1/2.1 | 12 | 87/12/0 | 0 | - | -/- | - | -/- | -/- | - | 200 | GitHub | job-min/d PaC 109, GitHub 46218, either 1457 |
| tunaOS | hosted-ubuntu 26544.7, hosted-ubuntu-arm 1885.6, self:runs-on=51672315666/runner=kvm-amd64 1093.8 | 32737 | 4772 | 0.1/1.0 | 8 | 90/2/0 | 0 | 992 | 91.7/3.6 | 0.8 | 0.1/0.1 | 0.3/0.4 | 99/1/0/1 | 1020 | GitHub | job-min/d PaC 155, GitHub 22251, either 7663 |
| installer | hosted-ubuntu 18639.0, hosted-ubuntu-arm 593.1, self:tuna-iso-gpu 1.7 | 30610 | 8328 | 0.1/10.2 | 29 | 97/2/0 | 0 | 248 | 0.5/0.3 | 0.0 | 0.1/0.1 | 0.2/0.2 | 100/0/0/0 | 100 | split | job-min/d PaC 1198, GitHub 5318, either 12717 |
| gtk-office-suite | hosted-ubuntu 13740.0, hosted-ubuntu-arm 127.0 | 15052 | 2540 | 0.0/0.5 | 0 | 91/2/0 | 0 | 1396 | 18315.0/514.5 | 118.0 | 0.1/0.1 | 0.6/4.4 | 95/4/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 8911, either 4955 |
| tunaos-packages | hosted-ubuntu 6028.0, hosted-ubuntu-arm 5260.6, self:runs-on=52440329886/runner=chain-amd64 135.1 | 12146 | 994 | 0.1/0.7 | 3 | 93/4/0 | 0 | 226 | 1.1/0.9 | 0.0 | 0.1/0.1 | 0.2/0.5 | 99/1/0/0 | 10 | GitHub | job-min/d PaC 2, GitHub 9073, either 2587 |
| escape-hatch | hosted-ubuntu 7705.3, hosted-windows 884.2, hosted-macos 684.4 | 11136 | 2346 | 0.1/2.4 | 6 | 93/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 19, GitHub 8698, either 839 |
| ohio | hosted-ubuntu 4534.5, hosted-ubuntu-arm 840.6 | 5635 | 689 | 0.1/0.6 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 4949, either 425 |
| compass | hosted-ubuntu 3767.0, hosted-ubuntu-arm 202.1 | 4563 | 872 | 0.1/2.2 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 505, either 3463 |
| [private] | hosted-ubuntu 2646.3, hosted-macos 20.5, hosted-ubuntu-arm 19.1 | 2954 | 768 | 0.1/0.9 | 30 | 93/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 6, GitHub 2661, either 17 |
| tromso | hosted-ubuntu 1575.0, hosted-ubuntu-arm 545.8, self:runs-on=52558417555/runner=bst-amd64 13.3 | 2260 | 180 | 0.1/0.8 | 30 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2166, either 18 |
| spindle | hosted-ubuntu 1366.6, hosted-ubuntu-arm 2.1, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 1487 | 403 | 0.1/0.9 | 14 | 95/1/0 | 0 | - | -/- | - | -/- | -/- | - | 250 | split | job-min/d PaC 87, GitHub 8, either 1273 |
| hive-lite | hosted-ubuntu 1087.7 | 1124 | 155 | 0.1/0.7 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 1087 |
| fisherman | hosted-ubuntu 660.0, hosted-ubuntu-arm 19.3 | 850 | 210 | 0.2/2.5 | 17 | 93/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 655, either 24 |
| bootables | hosted-ubuntu 669.7 | 704 | 71 | 0.1/1.4 | 0 | 93/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 544 |
| tuna-auth | hosted-ubuntu 601.9 | 671 | 186 | 0.1/1.0 | 10 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 478 |
| bst-image-template | hosted-ubuntu 569.3 | 580 | 51 | 0.1/0.7 | 0 | 91/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 568, either 0 |
| athens | hosted-ubuntu 498.4 | 507 | 85 | 0.1/0.2 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 498, either 0 |
| bootc-vdi | hosted-ubuntu 452.9 | 478 | 51 | 0.1/1.2 | 0 | 64/30/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 448, either 4 |
| remora | hosted-ubuntu 362.8 | 431 | 115 | 0.2/1.4 | 13 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 353, either 8 |
| brussels | hosted-ubuntu 131.9, hosted-ubuntu-arm 123.4, self:runs-on=52416711297/runner=bst-amd64/image=ubuntu26-full-x64 3.7 | 316 | 94 | 0.2/1.3 | 29 | 96/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 274, either 4; BuildStream base rebuild suspected: WRONG |
| tuta-unofficial-sdk | hosted-ubuntu 258.5 | 266 | 33 | 0.1/0.5 | 0 | 100/0/0 | 14 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 256, either 2 |
| tacklebox | hosted-ubuntu 227.6, hosted-ubuntu-arm 0.7, hosted-macos 0.0 | 242 | 69 | 0.1/0.6 | 24 | 93/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 187, either 40 |
| docs | hosted-ubuntu 92.4, hosted-macos 5.2 | 226 | 231 | 0.1/1.4 | 7 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 45, either 49 |
| ci | hosted-ubuntu 143.3, self:runs-on=51900817509/runner=konflux-amd64 20.0, self:runs-on=51924081270/runner=konflux-amd64 8.6 | 204 | 26 | 0.1/0.3 | 0 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 60, either 139 |
| bluefin-cli | hosted-ubuntu 90.5, hosted-windows 24.9, hosted-macos 8.7 | 172 | 135 | 0.1/0.8 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 115, either 8 |
| tuna-remote | hosted-ubuntu 153.1 | 165 | 40 | 0.1/0.7 | 0 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 112, either 40 |
| mandelbrot | hosted-ubuntu 111.2 | 125 | 18 | 0.1/2.7 | 13 | 81/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 92, either 19 |
| blueshell | hosted-ubuntu 106.9, hosted-ubuntu-arm 12.5 | 123 | 25 | 0.1/0.3 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 37, either 82 |
| iso-builder | hosted-ubuntu 58.3, self:tuna-iso-gpu 21.0, hosted-windows 4.8 | 102 | 34 | 0.1/0.7 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 82, either 3 |
| tuna-mail | hosted-ubuntu 87.7 | 95 | 16 | 0.1/1.6 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 87 |
| tuna-system | hosted-ubuntu 76.3, hosted-ubuntu-arm 6.7 | 94 | 70 | 0.1/0.2 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 82, either 0 |
| gnome-extensions-store | hosted-ubuntu 74.0, hosted-ubuntu-arm 4.7 | 92 | 45 | 0.1/0.9 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 50, either 27 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| proton-unofficial-sdk | hosted-ubuntu 38.2, hosted-ubuntu-arm 19.1 | 77 | 38 | 0.3/1.2 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 57 |
| Tavern | hosted-ubuntu 26.2 | 39 | 32 | 0.1/1.3 | 9 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 20, either 6 |
| bst-ci | hosted-ubuntu 37.0 | 39 | 24 | 0.0/0.1 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 35, either 1 |
| .github | hosted-ubuntu 13.5 | 38 | 101 | 0.1/0.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 13 |
| homebrew-tap | hosted-ubuntu 31.0 | 38 | 41 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 27, either 3 |
| quickcast | hosted-ubuntu 30.9 | 36 | 18 | 0.1/0.7 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 30 |
| ccleft | hosted-ubuntu 12.5 | 19 | 20 | 0.1/0.8 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
