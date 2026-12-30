# Cluster report

Generated 2026-12-30T15:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

Collectors that failed this run (their sections may be missing): `var` (AttributeError: 'Observer' object has no attribute 'c_var')

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 85% full | [tuna-os/cluster#288](https://github.com/tuna-os/cluster/issues/288) | [Nodes](#nodes) |
| Disk tuna-ci-scratch on karnataka 85% full | [tuna-os/cluster#289](https://github.com/tuna-os/cluster/issues/289) | [Nodes](#nodes) |
| k3s on karnataka restarted 4 times in 24h | [tuna-os/cluster#254](https://github.com/tuna-os/cluster/issues/254) | [k3s restarts](#k3s-restarts) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-29T15:08:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 20 | 0.1 | 0.2 | 1.3 |
| last 24 h | 407 | 0.1 | 0.1 | 1.4 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-29T15:08:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 8 | 0.0/0.1/0.5 | 36 | 0.0/0.0/0.5 |
| tuna-os/gtk-office-suite | 0 | 0 | - | 123 | 0.0/0.0/1.2 |
| tuna-os/installer | 0 | 0 | - | 55 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 10 | 0.0/0.0/0.0 | 91 | 0.0/0.0/0.8 |
| tuna-os/tunaos-packages | 0 | 1 | 0.0/0.0/0.0 | 21 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 123 | 97 | 3 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 90 | 98 | 2 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 55 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 36 | 100 | 0 | 0 | 0 | 0.1/0.2 |
| tuna-os/tunaos-packages | 21 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 1.8 (8%) | 10% | 10% (90 min) | 62.6 | 5.8 (9%) | 12.4 (20%) |
| karnataka | 28.0 | 7.2 (26%) | 27% | 45% (90 min) | 111.0 | 30.5 (28%) | 74.7 (67%) |

CPU requests by namespace (cores): bihar: `hive-lite` 0.8, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `tuna-ci` 4.0, `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `tekton-pipelines` 0.2, `arc-systems` 0.2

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
| default-tenant/konflux-zot-data | karnataka | 779.9 | 915.8 | 85 | 29 |
| tuna-ci/tuna-iso-gpu-runner-49gtx-containers-root | karnataka | 779.4 | 915.8 | 85 | 29 |
| tuna-ci/tuna-iso-gpu-runner-49gtx-containers-runner | karnataka | 779.4 | 915.8 | 85 | 29 |
| tuna-ci/tuna-iso-gpu-runner-49gtx-work | karnataka | 779.4 | 915.8 | 85 | 29 |
| build-cache/sccache | bihar | 966.4 | 1903.7 | 51 | 0 |
| registry-cache/zot-build-cache | bihar | 966.0 | 1903.7 | 51 | 0 |
| registry-cache/zot-data | bihar | 966.0 | 1903.7 | 51 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 496.3 | 1861.9 | 27 | 3 |
| hive-lite/reef-data-bihar | bihar | 496.3 | 1861.9 | 27 | 3 |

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

karnataka, from `headroom.log` at 2026-12-30T15:00:20Z.

| metric | value |
|---|---|
| disk_containerd_gib | 64.5 |
| disk_du_measured_at | 2026-12-30T12:25:44Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 65.2 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 174.4 |
| disk_other_2_gib | 172.7 |
| disk_other_3_gib | 88.7 |
| disk_other_4_gib | 65.7 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 557.5 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 693.1 |
| mem_available_gib | 39.4 |
| node_bihar | cpu 3%, mem 18% |
| node_karnataka | cpu 35%, mem 71% |
| psi_io_some_avg10 | 0.49 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 59 |
| var_free_gib | 22 |
| warnings | swap>=80%, /var<80G |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-30T15:00:23Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 50454.8, self:tuna-iso-gpu 5.1, self:tuna-ci-24.04 1.1 | 61840 | 9176 | 0.1/2.1 | 11 | 91/9/0 | 0 | 23 | 27.4/16.1 | 10.7 | 3.2/11.5 | 16.4/25.2 | 22/65/0/13 | 200 | GitHub | job-min/d PaC 96, GitHub 48988, either 1375 |
| tunaOS | hosted-ubuntu 32211.5, self:runs-on=51600864414/runner=kvm-amd64 2775.1, hosted-ubuntu-arm 2113.2 | 54802 | 5158 | 0.1/0.9 | 6 | 91/2/0 | 0 | 864 | 87.5/90.8 | 0.9 | 0.1/0.1 | 0.3/0.4 | 98/0/0/1 | 1020 | GitHub | job-min/d PaC 91, GitHub 31492, either 7972 |
| gtk-office-suite | hosted-ubuntu 16739.1, hosted-ubuntu-arm 137.7 | 18214 | 2633 | 0.0/0.6 | 0 | 94/2/0 | 0 | 1618 | 16417.9/835.4 | 91.2 | 0.1/0.2 | 0.8/6.8 | 91/8/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 10489, either 6387 |
| escape-hatch | hosted-ubuntu 7720.0, hosted-windows 653.4, hosted-macos 214.2 | 9350 | 1643 | 0.1/1.2 | 6 | 91/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 12, GitHub 7806, either 870 |
| tunaos-packages | hosted-ubuntu 4176.7, hosted-ubuntu-arm 3723.4, self:runs-on=52440329886/runner=chain-amd64 135.1 | 8856 | 978 | 0.1/0.7 | 3 | 87/8/0 | 0 | 204 | 6.3/33.8 | 0.3 | 0.1/0.1 | 0.2/0.8 | 99/0/0/1 | 10 | GitHub | job-min/d PaC 2, GitHub 4752, either 3520 |
| installer | hosted-ubuntu 5471.1, hosted-ubuntu-arm 308.3, self:tuna-iso-gpu 1.7 | 6924 | 3190 | 0.1/1.6 | 32 | 98/2/0 | 0 | 214 | 67.5/13.1 | 2.8 | 0.1/5.0 | 0.2/10.6 | 53/1/0/46 | 100 | split | job-min/d PaC 514, GitHub 2260, either 3005 |
| compass | hosted-ubuntu 4165.9, hosted-ubuntu-arm 216.6 | 4995 | 991 | 0.1/1.8 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 543, either 3839 |
| ohio | hosted-ubuntu 3965.4, hosted-ubuntu-arm 625.0 | 4818 | 593 | 0.1/0.6 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 4234, either 356 |
| [private] | hosted-ubuntu 2487.1, hosted-macos 14.5, hosted-ubuntu-arm 13.1 | 2822 | 793 | 0.1/0.9 | 29 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 7, GitHub 2476, either 30 |
| tromso | hosted-ubuntu 1451.4, hosted-ubuntu-arm 628.0, self:runs-on=51403213922/runner=bst-amd64 8.3 | 2329 | 177 | 0.1/1.1 | 33 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2143, either 5 |
| spindle | hosted-ubuntu 1570.0, hosted-ubuntu-arm 1.4, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 1721 | 483 | 0.1/0.8 | 13 | 94/2/0 | 0 | 13 | 17.2/13.8 | 11.9 | 4.3/8.5 | 9.1/34.8 | 38/31/0/31 | 250 | split | job-min/d PaC 102, GitHub 8, either 1461 |
| bootables | hosted-ubuntu 1579.3 | 1631 | 117 | 0.1/1.4 | 0 | 88/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 124, either 1454 |
| hive-lite | hosted-ubuntu 1154.6 | 1208 | 154 | 0.1/1.0 | 43 | 95/5/0 | 0 | 6 | 1.4/0.2 | 2.1 | 3.6/3.6 | 10.1/10.1 | 0/0/0/100 | - | PaC | job-min/d PaC 921, GitHub 0, either 233 |
| tuna-auth | hosted-ubuntu 572.8 | 644 | 197 | 0.1/1.3 | 10 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 449 |
| fisherman | hosted-ubuntu 443.9, hosted-ubuntu-arm 11.3 | 550 | 125 | 0.2/1.9 | 17 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 441, either 13 |
| bst-image-template | hosted-ubuntu 529.6 | 539 | 45 | 0.1/0.6 | 0 | 90/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 528, either 0 |
| athens | hosted-ubuntu 465.8 | 472 | 74 | 0.1/0.1 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 465, either 0 |
| bootc-vdi | hosted-ubuntu 397.1 | 410 | 43 | 0.1/0.4 | 0 | 64/30/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 393, either 3 |
| brussels | hosted-ubuntu 164.7, hosted-ubuntu-arm 160.1, self:runs-on=51398259535/runner=bst-amd64/image=ubuntu26-full-x64 4.3 | 394 | 86 | 0.2/1.1 | 23 | 94/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 354, either 3; BuildStream base rebuild suspected: WRONG |
| remora | hosted-ubuntu 327.5 | 388 | 103 | 0.2/1.4 | 13 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 319, either 7 |
| ci | hosted-ubuntu 137.4, self:runs-on=51434699741/runner=konflux-amd64 37.7, self:runs-on=51522101743/runner=konflux-amd64 35.2 | 303 | 24 | 0.1/0.3 | 0 | 93/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 165, either 133 |
| tuna-mail | hosted-ubuntu 279.6 | 295 | 35 | 0.1/1.3 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 279 |
| iso-builder | hosted-ubuntu 145.1, self:tuna-iso-gpu 56.5 | 224 | 34 | 0.1/0.6 | 18 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 198, either 3 |
| tuna-remote | hosted-ubuntu 168.2 | 180 | 44 | 0.1/0.6 | 0 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 124, either 44 |
| tacklebox | hosted-ubuntu 152.4, hosted-macos 0.3, hosted-ubuntu-arm 0.2 | 167 | 49 | 0.1/0.5 | 21 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 117, either 35 |
| tuta-unofficial-sdk | hosted-ubuntu 157.3 | 162 | 21 | 0.1/0.5 | 0 | 100/0/0 | 14 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 155, either 1 |
| blueshell | hosted-ubuntu 136.3, hosted-ubuntu-arm 15.6 | 157 | 29 | 0.1/0.4 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 45, either 106 |
| docs | hosted-ubuntu 73.7, hosted-macos 4.2 | 146 | 183 | 0.1/0.8 | 7 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 34, either 41 |
| bluefin-cli | hosted-ubuntu 73.2, hosted-windows 20.2, hosted-macos 7.1 | 141 | 109 | 0.1/0.8 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 93, either 6 |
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
