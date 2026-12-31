# Cluster report

Generated 2026-12-31T11:07:03Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

Collectors that failed this run (their sections may be missing): `cache` (RuntimeError: host data has no cache_tuna_desktop_gib, cache_gtk_office_suite_g…)

## Open findings

| finding | issue | section |
|---|---|---|
| /var on karnataka has 24 GiB free | [tuna-os/cluster#313](https://github.com/tuna-os/cluster/issues/313) | [Host](#host) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-30T11:11:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 5 | 0.1 | 0.1 | 0.1 |
| last 24 h | 473 | 0.1 | 0.1 | 1.7 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-30T11:11:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 54 | 0.0/0.0/0.5 |
| tuna-os/gtk-office-suite | 0 | 2 | 0.0/0.0/0.0 | 107 | 0.0/0.0/1.0 |
| tuna-os/installer | 0 | 1 | 0.0/0.0/0.0 | 99 | 0.0/0.0/0.1 |
| tuna-os/tunaOS | 0 | 1 | 0.0/0.0/0.0 | 140 | 0.0/0.0/0.8 |
| tuna-os/tunaos-packages | 0 | 0 | - | 16 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/tunaOS | 140 | 99 | 1 | 0 | 2 | 0.1/0.1 |
| tuna-os/gtk-office-suite | 106 | 100 | 0 | 0 | 2 | 0.1/0.1 |
| tuna-os/installer | 98 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 54 | 87 | 13 | 0 | 0 | 0.1/0.2 |
| tuna-os/tunaos-packages | 16 | 88 | 12 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 2.3 (10%) | 11% | 5% (90 min) | 62.6 | 6.8 (11%) | 12.9 (21%) |
| karnataka | 28.0 | 7.1 (25%) | 50% | 45% (90 min) | 111.0 | 30.5 (27%) | 63.7 (57%) |

CPU requests by namespace (cores): bihar: `hive-lite` 1.2, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `tuna-ci` 4.0, `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1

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
| tuna-ci/runner-ceiling | pods | 1 | 14 | 7 |
| tuna-ci/runner-ceiling | requests.cpu | 4 | 28 | 14 |
| tuna-ci/runner-ceiling | requests.memory | 16.0 GiB | 82.0 GiB | 20 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| tuna-ci/tuna-iso-gpu-runner-7bfkm-containers-root | karnataka | 722.1 | 915.8 | 79 | 19 |
| tuna-ci/tuna-iso-gpu-runner-7bfkm-containers-runner | karnataka | 722.1 | 915.8 | 79 | 19 |
| tuna-ci/tuna-iso-gpu-runner-7bfkm-work | karnataka | 722.1 | 915.8 | 79 | 19 |
| default-tenant/konflux-zot-data | karnataka | 713.0 | 915.8 | 78 | 19 |
| build-cache/sccache | bihar | 1051.1 | 1903.7 | 55 | 0 |
| registry-cache/zot-build-cache | bihar | 1051.1 | 1903.7 | 55 | 0 |
| registry-cache/zot-data | bihar | 1051.1 | 1903.7 | 55 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 345.8 | 1861.9 | 19 | 2 |
| hive-lite/reef-data-bihar | bihar | 345.8 | 1861.9 | 19 | 2 |

## Pods

Containers waiting in a bad state now, OOMKilled in the last 24 h, or restarted in the last hour.

| namespace | workload | container | pods | waiting | restarts 1 h | restarts total | last OOMKill |
|---|---|---|---|---|---|---|---|
| arc-systems | deployment/arc-gha-rs-controller | manager | 1 | - | 0 | 1 | 2026-12-30T13:41:57Z |
| build-service | deployment/build-service-controller-manager | manager | 1 | - | 0 | 6 | 2026-12-30T13:40:49Z |
| cert-manager | deployment/cert-manager-webhook | cert-manager-webhook | 1 | - | 0 | 1 | 2026-12-30T13:44:44Z |
| pipelines-as-code | deployment/cloudflared-konflux | cloudflared | 1 | - | 0 | 1 | 2026-12-30T13:44:44Z |
| pipelines-as-code | deployment/pipelines-as-code-controller | pac-controller | 1 | - | 0 | 1 | 2026-12-30T13:41:57Z |
| pipelines-as-code | deployment/pipelines-as-code-watcher | pac-watcher | 1 | - | 0 | 1 | 2026-12-30T13:40:49Z |
| pipelines-as-code | deployment/smee-client | smee | 1 | - | 0 | 1 | 2026-12-30T13:43:05Z |
| tekton-chains | deployment/tekton-chains-controller | tekton-chains-controller | 1 | - | 0 | 3 | 2026-12-30T13:39:11Z |
| tekton-pipelines | deployment/tekton-pipelines-controller | tekton-pipelines-controller | 1 | - | 0 | 3 | 2026-12-30T13:38:20Z |
| tekton-pipelines | deployment/tekton-pipelines-webhook | webhook | 1 | - | 0 | 1 | 2026-12-30T13:44:45Z |
| tuna-ci-storage | daemonset/tuna-ci-scratch-provisioner | provisioner | 1 | - | 0 | 1 | 2026-12-30T13:43:05Z |

## Flux

13 Ready, 0 not Ready, 1 suspended (private-repository objects not counted).

## k3s restarts

k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.

| node | starts 24 h | last start | bad conditions |
|---|---|---|---|
| bihar | 0 | - | - |
| karnataka | 1 | 2026-12-30T13:59:00Z | - |

## Host

karnataka, from `headroom.log` at 2026-12-31T10:59:12Z.

| metric | value |
|---|---|
| disk_containerd_gib | 63.2 |
| disk_du_measured_at | 2026-12-31T06:24:13Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 36.9 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 174.4 |
| disk_other_2_gib | 170.1 |
| disk_other_3_gib | 90.7 |
| disk_other_4_gib | 72.0 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 569.9 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 675.9 |
| mem_available_gib | 39.3 |
| node_bihar | cpu 5%, mem 17% |
| node_karnataka | cpu 20%, mem 64% |
| psi_io_some_avg10 | 0.72 |
| psi_mem_some_avg10 | 1.40 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 59 |
| var_free_gib | 24 |
| warnings | swap>=80%, /var<80G |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-31T10:01:56Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 51551.4, self:tuna-iso-gpu 16.5, self:tuna-ci-24.04 1.1 | 56072 | 7857 | 0.1/1.5 | 12 | 87/12/0 | 0 | - | -/- | - | -/- | -/- | - | 200 | GitHub | job-min/d PaC 106, GitHub 49978, either 1484 |
| tunaOS | hosted-ubuntu 32173.0, self:runs-on=51600864414/runner=kvm-amd64 3267.9, hosted-ubuntu-arm 1710.0 | 55894 | 5180 | 0.1/1.4 | 7 | 91/3/0 | 0 | 977 | 82.3/3.5 | 0.8 | 0.1/0.1 | 0.3/0.4 | 99/1/0/1 | 1020 | GitHub | job-min/d PaC 150, GitHub 29979, either 8099 |
| installer | hosted-ubuntu 15369.5, hosted-ubuntu-arm 469.1, self:tuna-iso-gpu 1.7 | 24099 | 7026 | 0.1/10.0 | 29 | 98/2/0 | 0 | 209 | 0.5/0.3 | 0.0 | 0.1/0.1 | 0.2/0.2 | 100/0/0/0 | 100 | split | job-min/d PaC 1027, GitHub 4505, either 10307 |
| gtk-office-suite | hosted-ubuntu 16999.6, hosted-ubuntu-arm 127.2 | 18413 | 2626 | 0.0/0.7 | 0 | 94/2/0 | 0 | 1548 | 17938.3/721.2 | 104.3 | 0.1/0.1 | 0.6/5.1 | 93/5/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 10527, either 6599 |
| escape-hatch | hosted-ubuntu 8076.8, hosted-windows 570.2, hosted-macos 461.9 | 10659 | 2006 | 0.1/2.5 | 7 | 91/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 21, GitHub 8401, either 848 |
| ohio | hosted-ubuntu 4284.1, hosted-ubuntu-arm 850.2 | 5438 | 694 | 0.1/0.8 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 4705, either 429 |
| compass | hosted-ubuntu 3771.3, hosted-ubuntu-arm 202.9 | 4658 | 878 | 0.1/2.4 | 0 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 487, either 3486 |
| tunaos-packages | hosted-ubuntu 2149.3, hosted-ubuntu-arm 1623.5, self:runs-on=52440329886/runner=chain-amd64 135.1 | 4603 | 786 | 0.1/0.6 | 4 | 92/6/0 | 0 | 211 | 1.0/0.4 | 0.0 | 0.1/0.1 | 0.2/0.6 | 99/1/0/0 | 10 | GitHub | job-min/d PaC 2, GitHub 2097, either 2047 |
| [private] | hosted-ubuntu 2736.5, hosted-macos 23.5, hosted-ubuntu-arm 21.4 | 3058 | 791 | 0.1/0.9 | 30 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 7, GitHub 2744, either 29 |
| tromso | hosted-ubuntu 1614.0, hosted-ubuntu-arm 628.0, self:runs-on=52558417555/runner=bst-amd64 13.3 | 2389 | 181 | 0.1/0.9 | 30 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2288, either 17 |
| spindle | hosted-ubuntu 1602.1, hosted-ubuntu-arm 2.1, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 1725 | 411 | 0.1/0.8 | 13 | 96/1/0 | 0 | - | -/- | - | -/- | -/- | - | 250 | split | job-min/d PaC 92, GitHub 72, either 1439 |
| hive-lite | hosted-ubuntu 1172.0 | 1206 | 154 | 0.1/0.6 | 38 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 1172 |
| bootables | hosted-ubuntu 1099.3 | 1164 | 94 | 0.1/1.9 | 0 | 91/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 1099 |
| fisherman | hosted-ubuntu 820.8, hosted-ubuntu-arm 20.7 | 1038 | 228 | 0.3/2.5 | 17 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 818, either 23 |
| tuna-auth | hosted-ubuntu 606.7 | 690 | 194 | 0.1/1.5 | 10 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 483 |
| bst-image-template | hosted-ubuntu 569.3 | 580 | 51 | 0.1/0.7 | 0 | 91/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 568, either 0 |
| athens | hosted-ubuntu 495.9 | 504 | 82 | 0.1/0.1 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 495, either 0 |
| bootc-vdi | hosted-ubuntu 452.9 | 478 | 50 | 0.1/1.3 | 0 | 64/30/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 448, either 4 |
| remora | hosted-ubuntu 362.8 | 431 | 115 | 0.2/1.4 | 13 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 353, either 8 |
| brussels | hosted-ubuntu-arm 157.7, hosted-ubuntu 135.2, self:runs-on=52416711297/runner=bst-amd64/image=ubuntu26-full-x64 3.7 | 360 | 93 | 0.2/1.4 | 27 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 312, either 4; BuildStream base rebuild suspected: WRONG |
| iso-builder | hosted-ubuntu 156.3, self:tuna-iso-gpu 60.5, hosted-windows 3.4 | 250 | 45 | 0.2/0.6 | 19 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 217, either 3 |
| tacklebox | hosted-ubuntu 223.5, hosted-ubuntu-arm 0.7, hosted-macos 0.0 | 241 | 69 | 0.1/0.7 | 24 | 93/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 183, either 40 |
| ci | hosted-ubuntu 143.3, self:runs-on=51900817509/runner=konflux-amd64 20.0, self:runs-on=51924081270/runner=konflux-amd64 8.6 | 204 | 26 | 0.1/0.3 | 0 | 93/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 60, either 139 |
| tuta-unofficial-sdk | hosted-ubuntu 185.0 | 191 | 25 | 0.1/0.5 | 0 | 100/0/0 | 10 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 183, either 1 |
| docs | hosted-ubuntu 89.2, hosted-macos 5.3 | 184 | 228 | 0.2/0.8 | 7 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 3, GitHub 43, either 47 |
| tuna-remote | hosted-ubuntu 153.1 | 165 | 40 | 0.1/0.7 | 0 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 112, either 40 |
| bluefin-cli | hosted-ubuntu 76.9, hosted-windows 21.2, hosted-macos 7.4 | 149 | 115 | 0.1/0.8 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 98, either 6 |
| mandelbrot | hosted-ubuntu 111.3 | 126 | 18 | 0.1/2.7 | 13 | 81/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 92, either 19 |
| blueshell | hosted-ubuntu 103.8, hosted-ubuntu-arm 12.5 | 120 | 25 | 0.1/0.3 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 37, either 79 |
| tuna-mail | hosted-ubuntu 87.8 | 95 | 16 | 0.1/1.6 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 87 |
| gnome-extensions-store | hosted-ubuntu 74.1, hosted-ubuntu-arm 4.7 | 92 | 45 | 0.1/0.9 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 50, either 27 |
| tuna-system | hosted-ubuntu 73.0, hosted-ubuntu-arm 6.4 | 90 | 67 | 0.1/0.2 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 78, either 0 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| proton-unofficial-sdk | hosted-ubuntu 38.3, hosted-ubuntu-arm 19.1 | 78 | 39 | 0.4/1.2 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 57 |
| Tavern | hosted-ubuntu 26.0 | 38 | 32 | 0.1/1.1 | 10 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 20, either 5 |
| .github | hosted-ubuntu 13.5 | 38 | 101 | 0.1/0.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 13 |
| quickcast | hosted-ubuntu 30.9 | 36 | 18 | 0.1/0.9 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 30 |
| bst-ci | hosted-ubuntu 33.2 | 35 | 21 | 0.0/0.1 | 19 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 31, either 1 |
| homebrew-tap | hosted-ubuntu 27.8 | 34 | 37 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 25, either 2 |
| ccleft | hosted-ubuntu 12.5 | 19 | 20 | 0.1/0.8 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
