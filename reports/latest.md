# Cluster report

Generated 2026-12-30T19:37:09Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

Collectors that failed this run (their sections may be missing): `cache` (AttributeError: 'Observer' object has no attribute 'c_cache'), `var` (AttributeError: 'Observer' object has no attribute 'c_var')

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 80% full | [tuna-os/cluster#295](https://github.com/tuna-os/cluster/issues/295) | [Nodes](#nodes) |
| k3s on karnataka restarted 4 times in 24h | [tuna-os/cluster#254](https://github.com/tuna-os/cluster/issues/254) | [k3s restarts](#k3s-restarts) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-29T19:42:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 34 | 0.1 | 0.1 | 0.5 |
| last 24 h | 431 | 0.1 | 0.1 | 1.7 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-29T19:42:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 1 | 0.0/0.0/0.0 | 47 | 0.0/0.0/0.5 |
| tuna-os/gtk-office-suite | 0 | 13 | 0.0/0.0/0.0 | 124 | 0.0/0.0/1.2 |
| tuna-os/installer | 0 | 3 | 0.0/0.0/0.0 | 63 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 6 | 0.0/0.0/0.0 | 99 | 0.0/0.0/0.8 |
| tuna-os/tunaos-packages | 0 | 3 | 0.0/0.0/0.0 | 21 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 124 | 98 | 2 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 99 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 63 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 47 | 98 | 2 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 21 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

| namespace | reason | pods | oldest min |
|---|---|---|---|
| default-tenant | scheduled, starting | 4 | 1 |

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 3.9 (16%) | 28% | 21% (90 min) | 62.6 | 10.1 (16%) | 12.3 (20%) |
| karnataka | 28.0 | 8.1 (29%) | 26% | 36% (90 min) | 111.0 | 32.5 (29%) | 68.4 (62%) |

CPU requests by namespace (cores): bihar: `hive-lite` 2.8, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1, `default-tenant` 0.1, `konflux-scratch` 0.0; karnataka: `tuna-ci` 4.0, `(other namespaces)` 1.5, `default-tenant` 1.2, `flux-system` 0.4, `tekton-pipelines` 0.2, `arc-systems` 0.2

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
| tuna-ci/runner-ceiling | pods | 1 | 14 | 7 |
| tuna-ci/runner-ceiling | requests.cpu | 4 | 28 | 14 |
| tuna-ci/runner-ceiling | requests.memory | 16.0 GiB | 82.0 GiB | 20 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 728.6 | 915.8 | 80 | 20 |
| tuna-ci/tuna-iso-gpu-runner-hf5xs-containers-root | karnataka | 730.9 | 915.8 | 80 | 20 |
| tuna-ci/tuna-iso-gpu-runner-hf5xs-containers-runner | karnataka | 730.9 | 915.8 | 80 | 20 |
| tuna-ci/tuna-iso-gpu-runner-hf5xs-work | karnataka | 730.9 | 915.8 | 80 | 20 |
| build-cache/sccache | bihar | 972.6 | 1903.7 | 51 | 0 |
| registry-cache/zot-build-cache | bihar | 974.1 | 1903.7 | 51 | 0 |
| registry-cache/zot-data | bihar | 972.9 | 1903.7 | 51 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 389.3 | 1861.9 | 21 | 2 |
| hive-lite/reef-data-bihar | bihar | 389.3 | 1861.9 | 21 | 2 |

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
| karnataka | 4 | 2026-12-30T13:59:00Z | - |

## Host

karnataka, from `headroom.log` at 2026-12-30T19:30:54Z.

| metric | value |
|---|---|
| disk_containerd_gib | 60.8 |
| disk_du_measured_at | 2026-12-30T18:24:29Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 34.0 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 173.3 |
| disk_other_2_gib | 170.1 |
| disk_other_3_gib | 92.2 |
| disk_other_4_gib | 72.0 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 574.0 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 674.7 |
| mem_available_gib | 35.4 |
| node_bihar | cpu 45%, mem 16% |
| node_karnataka | cpu 51%, mem 66% |
| psi_io_some_avg10 | 26.68 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 59 |
| var_free_gib | 12 |
| warnings | swap>=80%, /var<80G, io-pressure>20% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-30T19:01:34Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tunaOS | hosted-ubuntu 29496.0, self:runs-on=51600864414/runner=kvm-amd64 2852.9, hosted-ubuntu-arm 1782.4 | 52253 | 5000 | 0.1/1.0 | 6 | 91/3/0 | 0 | 882 | 67.6/3.3 | 0.7 | 0.1/0.1 | 0.3/0.4 | 99/0/0/0 | 1020 | GitHub | job-min/d PaC 95, GitHub 29007, either 7754 |
| tuna-desktop | hosted-ubuntu 29058.6, self:tuna-iso-gpu 5.6, self:tuna-ci-24.04 1.1 | 35675 | 7306 | 0.1/1.5 | 13 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | 200 | GitHub | job-min/d PaC 96, GitHub 27556, either 1412 |
| gtk-office-suite | hosted-ubuntu 16340.9, hosted-ubuntu-arm 106.0 | 18153 | 2597 | 0.0/0.7 | 0 | 94/2/0 | 0 | 1623 | 16807.3/854.9 | 92.8 | 0.1/0.2 | 0.8/6.7 | 91/7/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 9985, either 6460 |
| escape-hatch | hosted-ubuntu 7853.3, hosted-windows 536.6, hosted-macos 224.6 | 9506 | 1728 | 0.1/1.6 | 6 | 90/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 14, GitHub 7708, either 996 |
| installer | hosted-ubuntu 6619.8, hosted-ubuntu-arm 319.8, self:tuna-iso-gpu 1.7 | 8612 | 3722 | 0.1/8.6 | 32 | 98/2/0 | 0 | 115 | 0.3/0.3 | 0.0 | 0.1/0.1 | 0.2/0.3 | 100/0/0/0 | 100 | split | job-min/d PaC 593, GitHub 2601, either 3745 |
| tunaos-packages | hosted-ubuntu 4035.9, hosted-ubuntu-arm 3580.7, self:runs-on=52440329886/runner=chain-amd64 135.1 | 8582 | 951 | 0.1/0.8 | 3 | 89/8/0 | 0 | 201 | 1.0/0.4 | 0.0 | 0.1/0.1 | 0.2/0.6 | 100/0/0/0 | 10 | GitHub | job-min/d PaC 2, GitHub 4517, either 3471 |
| compass | hosted-ubuntu 3941.0, hosted-ubuntu-arm 195.2 | 4758 | 940 | 0.1/1.9 | 0 | 94/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 537, either 3598 |
| ohio | hosted-ubuntu 3779.8, hosted-ubuntu-arm 653.9 | 4663 | 575 | 0.1/0.6 | 0 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 4066, either 367 |
| [private] | hosted-ubuntu 2485.5, hosted-macos 14.4, hosted-ubuntu-arm 13.0 | 2822 | 797 | 0.1/0.9 | 28 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 7, GitHub 2474, either 30 |
| tromso | hosted-ubuntu 1336.4, hosted-ubuntu-arm 628.0, self:runs-on=51440183311/runner=bst-amd64 7.2 | 2200 | 168 | 0.1/1.1 | 32 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2021, either 5 |
| spindle | hosted-ubuntu 1576.0, hosted-ubuntu-arm 2.1, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 1721 | 459 | 0.1/0.8 | 13 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | 250 | split | job-min/d PaC 99, GitHub 8, either 1470 |
| bootables | hosted-ubuntu 1613.9 | 1668 | 121 | 0.1/1.4 | 0 | 89/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 127, either 1486 |
| hive-lite | hosted-ubuntu 1180.3 | 1232 | 154 | 0.1/1.0 | 39 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 1180 |
| fisherman | hosted-ubuntu 534.1, hosted-ubuntu-arm 13.6 | 663 | 150 | 0.2/1.9 | 17 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 532, either 15 |
| tuna-auth | hosted-ubuntu 572.8 | 644 | 197 | 0.1/1.3 | 10 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 449 |
| bst-image-template | hosted-ubuntu 509.7 | 519 | 45 | 0.1/0.6 | 0 | 90/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 509, either 0 |
| athens | hosted-ubuntu 465.8 | 473 | 74 | 0.1/0.1 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 465, either 0 |
| bootc-vdi | hosted-ubuntu 410.6 | 424 | 44 | 0.1/0.4 | 0 | 64/30/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 407, either 3 |
| remora | hosted-ubuntu 327.5 | 388 | 103 | 0.2/1.4 | 13 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 319, either 7 |
| brussels | hosted-ubuntu-arm 157.7, hosted-ubuntu 146.5, self:runs-on=52416711297/runner=bst-amd64/image=ubuntu26-full-x64 3.7 | 371 | 93 | 0.2/1.3 | 26 | 93/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 323, either 4; BuildStream base rebuild suspected: WRONG |
| ci | hosted-ubuntu 137.3, self:runs-on=51434699741/runner=konflux-amd64 37.7, self:runs-on=51522101743/runner=konflux-amd64 35.2 | 303 | 24 | 0.1/0.3 | 0 | 93/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 165, either 133 |
| iso-builder | hosted-ubuntu 191.1, self:tuna-iso-gpu 74.6 | 295 | 45 | 0.1/0.6 | 18 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 261, either 3 |
| tuna-mail | hosted-ubuntu 229.9 | 244 | 31 | 0.1/1.2 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 229 |
| tuna-remote | hosted-ubuntu 168.2 | 180 | 44 | 0.1/0.6 | 0 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 124, either 44 |
| tuta-unofficial-sdk | hosted-ubuntu 157.3 | 162 | 21 | 0.1/0.5 | 0 | 100/0/0 | 14 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 155, either 1 |
| tacklebox | hosted-ubuntu 147.9, hosted-macos 0.3, hosted-ubuntu-arm 0.2 | 161 | 48 | 0.1/0.4 | 21 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 112, either 36 |
| docs | hosted-ubuntu 73.2, hosted-macos 4.5 | 144 | 186 | 0.1/0.8 | 8 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 32, either 42 |
| bluefin-cli | hosted-ubuntu 73.2, hosted-windows 20.2, hosted-macos 7.1 | 141 | 109 | 0.1/0.8 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 93, either 6 |
| blueshell | hosted-ubuntu 95.7, hosted-ubuntu-arm 11.0 | 110 | 23 | 0.1/0.2 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 32, either 74 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| gnome-extensions-store | hosted-ubuntu 63.9, hosted-ubuntu-arm 4.2 | 78 | 39 | 0.1/0.5 | 0 | 98/2/0 | 3 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 44, either 23 |
| tuna-system | hosted-ubuntu 63.3, hosted-ubuntu-arm 5.8 | 77 | 61 | 0.1/0.3 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 68, either 0 |
| proton-unofficial-sdk | hosted-ubuntu 34.6, hosted-ubuntu-arm 17.3 | 69 | 35 | 0.4/1.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 51 |
| mandelbrot | hosted-ubuntu 47.2 | 48 | 7 | 0.1/0.3 | 11 | 91/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 36, either 10 |
| bst-ci | hosted-ubuntu 40.7 | 42 | 25 | 0.0/0.1 | 17 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 39, either 1 |
| .github | hosted-ubuntu 12.1 | 39 | 88 | 0.1/0.8 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
| quickcast | hosted-ubuntu 22.6 | 27 | 13 | 0.1/0.9 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 22 |
| homebrew-tap | hosted-ubuntu 21.8 | 27 | 30 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 19, either 2 |
| Tavern | hosted-ubuntu 18.6 | 21 | 24 | 0.1/0.1 | 10 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 13, either 4 |
| ccleft | hosted-ubuntu 9.0 | 13 | 15 | 0.1/0.7 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 9 |
