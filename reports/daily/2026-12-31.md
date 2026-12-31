# Cluster report

Generated 2026-12-31T04:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

Collectors that failed this run (their sections may be missing): `cache` (AttributeError: 'Observer' object has no attribute 'c_cache'), `var` (AttributeError: 'Observer' object has no attribute 'c_var')

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 81% full | [tuna-os/cluster#305](https://github.com/tuna-os/cluster/issues/305) | [Nodes](#nodes) |
| Disk tuna-ci-scratch on karnataka 81% full | [tuna-os/cluster#306](https://github.com/tuna-os/cluster/issues/306) | [Nodes](#nodes) |
| k3s on karnataka restarted 2 times in 24h | [tuna-os/cluster#254](https://github.com/tuna-os/cluster/issues/254) | [k3s restarts](#k3s-restarts) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-30T04:07:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 14 | 0.1 | 0.1 | 0.1 |
| last 24 h | 430 | 0.1 | 0.1 | 1.7 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-30T04:07:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 54 | 0.0/0.0/0.5 |
| tuna-os/gtk-office-suite | 0 | 0 | - | 113 | 0.0/0.0/1.2 |
| tuna-os/installer | 0 | 5 | 0.0/0.0/0.0 | 77 | 0.0/0.0/0.1 |
| tuna-os/tunaOS | 0 | 9 | 0.0/0.0/0.0 | 108 | 0.0/0.0/0.8 |
| tuna-os/tunaos-packages | 0 | 0 | - | 17 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 115 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 108 | 99 | 1 | 0 | 1 | 0.1/0.1 |
| tuna-os/installer | 77 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 54 | 87 | 13 | 0 | 0 | 0.1/0.2 |
| tuna-os/tunaos-packages | 17 | 88 | 12 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 1.3 (6%) | 1% | 7% (90 min) | 62.6 | 4.8 (8%) | 3.6 (6%) |
| karnataka | 28.0 | 7.1 (25%) | 29% | 31% (90 min) | 111.0 | 30.5 (27%) | 62.4 (56%) |

CPU requests by namespace (cores): bihar: `(other namespaces)` 0.6, `registry-cache` 0.3, `hive-lite` 0.2, `build-cache` 0.1; karnataka: `tuna-ci` 4.0, `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 1 | 24 | 4 |
| hive-lite/hive-lite | requests.cpu | 250m | 8 | 3 |
| hive-lite/hive-lite | requests.memory | 0.2 GiB | 16.0 GiB | 2 |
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
| default-tenant/konflux-zot-data | karnataka | 738.4 | 915.8 | 81 | 22 |
| tuna-ci/tuna-iso-gpu-runner-wg7ql-containers-root | karnataka | 737.7 | 915.8 | 81 | 22 |
| tuna-ci/tuna-iso-gpu-runner-wg7ql-containers-runner | karnataka | 737.7 | 915.8 | 81 | 22 |
| tuna-ci/tuna-iso-gpu-runner-wg7ql-work | karnataka | 737.7 | 915.8 | 81 | 22 |
| build-cache/sccache | bihar | 1009.4 | 1903.7 | 53 | 0 |
| registry-cache/zot-build-cache | bihar | 1009.4 | 1903.7 | 53 | 0 |
| registry-cache/zot-data | bihar | 1009.4 | 1903.7 | 53 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 392.2 | 1861.9 | 21 | 2 |
| hive-lite/reef-data-bihar | bihar | 392.2 | 1861.9 | 21 | 2 |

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
| karnataka | 2 | 2026-12-30T13:59:00Z | - |

## Host

karnataka, from `headroom.log` at 2026-12-31T03:57:58Z.

| metric | value |
|---|---|
| disk_containerd_gib | 63.7 |
| disk_du_measured_at | 2026-12-31T00:28:17Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 21.6 |
| disk_kubelet_gib | 0.3 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 174.4 |
| disk_other_2_gib | 170.1 |
| disk_other_3_gib | 85.8 |
| disk_other_4_gib | 72.0 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 573.5 |
| disk_pool_gib | 0.4 |
| disk_used_gib | 665.3 |
| mem_available_gib | 45.2 |
| node_bihar | cpu 7%, mem 12% |
| node_karnataka | cpu 13%, mem 58% |
| psi_io_some_avg10 | 0.00 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 61 |
| var_free_gib | 9 |
| warnings | swap>=80%, /tmp>=60%, /var<80G |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-31T03:00:28Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 58268.9, self:tuna-iso-gpu 23.3, self:tuna-ci-24.04 1.1 | 64596 | 10187 | 0.1/1.5 | 10 | 89/10/0 | 0 | - | -/- | - | -/- | -/- | - | 200 | GitHub | job-min/d PaC 101, GitHub 56738, either 1453 |
| tunaOS | hosted-ubuntu 30002.8, self:runs-on=51600864414/runner=kvm-amd64 3008.5, hosted-ubuntu-arm 1803.5 | 52815 | 5062 | 0.1/1.3 | 6 | 90/3/0 | 0 | 925 | 72.9/3.4 | 0.7 | 0.1/0.1 | 0.3/0.4 | 99/1/0/1 | 1020 | GitHub | job-min/d PaC 132, GitHub 28649, either 7977 |
| gtk-office-suite | hosted-ubuntu 17157.8, hosted-ubuntu-arm 112.5 | 18557 | 2675 | 0.0/0.6 | 0 | 94/1/0 | 0 | 1589 | 17401.4/806.3 | 98.4 | 0.1/0.2 | 0.7/5.7 | 92/6/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 10749, either 6521 |
| installer | hosted-ubuntu 9568.8, hosted-ubuntu-arm 387.3, self:tuna-iso-gpu 1.7 | 13513 | 4944 | 0.1/10.1 | 30 | 98/2/0 | 0 | 148 | 0.3/0.3 | 0.0 | 0.1/0.1 | 0.2/0.3 | 100/0/0/0 | 100 | split | job-min/d PaC 758, GitHub 3301, either 5897 |
| escape-hatch | hosted-ubuntu 8758.2, hosted-windows 552.5, hosted-macos 335.8 | 10749 | 1923 | 0.1/2.0 | 6 | 92/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 16, GitHub 8740, either 1021 |
| tunaos-packages | hosted-ubuntu 4713.5, hosted-ubuntu-arm 4169.7, self:runs-on=52440329886/runner=chain-amd64 135.1 | 9705 | 862 | 0.1/0.5 | 4 | 88/10/0 | 0 | 210 | 1.0/0.4 | 0.0 | 0.1/0.1 | 0.2/0.6 | 99/1/0/0 | 10 | GitHub | job-min/d PaC 2, GitHub 6621, either 2634 |
| ohio | hosted-ubuntu 4238.6, hosted-ubuntu-arm 710.3 | 5200 | 680 | 0.1/0.6 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 4545, either 402 |
| compass | hosted-ubuntu 3927.5, hosted-ubuntu-arm 209.7 | 4668 | 935 | 0.0/1.8 | 0 | 93/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 515, either 3622 |
| [private] | hosted-ubuntu 2656.2, hosted-macos 14.2, hosted-ubuntu-arm 12.9 | 2908 | 782 | 0.1/0.7 | 32 | 91/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 7, GitHub 2646, either 29 |
| tromso | hosted-ubuntu 1556.0, hosted-ubuntu-arm 628.0, self:runs-on=52558417555/runner=bst-amd64 13.3 | 2303 | 169 | 0.1/0.6 | 30 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2240, either 4 |
| spindle | hosted-ubuntu 1518.9, hosted-ubuntu-arm 2.1, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 1636 | 427 | 0.1/0.7 | 13 | 97/1/0 | 0 | - | -/- | - | -/- | -/- | - | 250 | split | job-min/d PaC 96, GitHub 8, either 1416 |
| bootables | hosted-ubuntu 1312.9 | 1365 | 105 | 0.1/1.5 | 0 | 91/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 128, either 1184 |
| hive-lite | hosted-ubuntu 1181.6 | 1214 | 154 | 0.1/0.6 | 38 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 1181 |
| fisherman | hosted-ubuntu 742.3, hosted-ubuntu-arm 19.0 | 927 | 208 | 0.2/2.4 | 17 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 739, either 21 |
| tuna-auth | hosted-ubuntu 587.1 | 681 | 196 | 0.1/1.5 | 10 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 463 |
| bst-image-template | hosted-ubuntu 569.3 | 580 | 51 | 0.1/0.7 | 0 | 91/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 568, either 0 |
| athens | hosted-ubuntu 492.6 | 500 | 75 | 0.1/0.1 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 492, either 0 |
| bootc-vdi | hosted-ubuntu 452.9 | 478 | 50 | 0.1/1.3 | 0 | 64/30/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 448, either 4 |
| remora | hosted-ubuntu 327.5 | 388 | 103 | 0.2/1.4 | 13 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 319, either 7 |
| brussels | hosted-ubuntu-arm 157.7, hosted-ubuntu 139.7, self:runs-on=52416711297/runner=bst-amd64/image=ubuntu26-full-x64 3.7 | 365 | 92 | 0.2/1.3 | 26 | 93/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 316, either 4; BuildStream base rebuild suspected: WRONG |
| iso-builder | hosted-ubuntu 174.9, self:tuna-iso-gpu 68.4 | 274 | 47 | 0.1/0.6 | 19 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 239, either 3 |
| ci | hosted-ubuntu 137.9, self:runs-on=51522101743/runner=konflux-amd64 32.0, self:runs-on=51900817509/runner=konflux-amd64 20.0 | 231 | 26 | 0.1/0.3 | 0 | 93/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 92, either 134 |
| tacklebox | hosted-ubuntu 166.2, hosted-macos 0.3, hosted-ubuntu-arm 0.2 | 181 | 55 | 0.1/0.4 | 22 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 128, either 38 |
| docs | hosted-ubuntu 83.6, hosted-macos 7.3 | 166 | 220 | 0.1/0.8 | 7 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 43, either 45 |
| tuta-unofficial-sdk | hosted-ubuntu 157.3 | 162 | 21 | 0.1/0.5 | 0 | 100/0/0 | 14 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 155, either 1 |
| tuna-remote | hosted-ubuntu 149.5 | 160 | 39 | 0.1/0.6 | 0 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 108, either 40 |
| bluefin-cli | hosted-ubuntu 73.2, hosted-windows 20.2, hosted-macos 7.1 | 141 | 109 | 0.1/0.8 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 93, either 6 |
| blueshell | hosted-ubuntu 95.7, hosted-ubuntu-arm 11.0 | 110 | 23 | 0.1/0.2 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 32, either 74 |
| tuna-mail | hosted-ubuntu 87.8 | 95 | 16 | 0.1/1.6 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 87 |
| tuna-system | hosted-ubuntu 77.5, hosted-ubuntu-arm 7.1 | 95 | 74 | 0.1/0.3 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 83, either 0 |
| gnome-extensions-store | hosted-ubuntu 74.1, hosted-ubuntu-arm 4.7 | 92 | 45 | 0.1/0.9 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 50, either 27 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| proton-unofficial-sdk | hosted-ubuntu 34.6, hosted-ubuntu-arm 17.3 | 69 | 35 | 0.4/1.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 51 |
| .github | hosted-ubuntu 14.6 | 49 | 108 | 0.1/0.9 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 14 |
| mandelbrot | hosted-ubuntu 47.2 | 48 | 7 | 0.1/0.3 | 11 | 91/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 36, either 10 |
| bst-ci | hosted-ubuntu 40.7 | 42 | 25 | 0.0/0.1 | 17 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 39, either 1 |
| quickcast | hosted-ubuntu 22.6 | 27 | 13 | 0.1/0.9 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 22 |
| homebrew-tap | hosted-ubuntu 21.8 | 27 | 30 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 19, either 2 |
| Tavern | hosted-ubuntu 18.6 | 21 | 24 | 0.1/0.1 | 10 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 13, either 4 |
| ccleft | hosted-ubuntu 9.0 | 13 | 15 | 0.1/0.7 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 9 |
