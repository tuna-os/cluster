# Cluster report

Generated 2026-12-30T14:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

Collectors that failed this run (their sections may be missing): `var` (AttributeError: 'Observer' object has no attribute 'c_var')

## Open findings

| finding | issue | section |
|---|---|---|
| OOMKilled: arc-systems/deployment/arc-gha-rs-controller container manager | [tuna-os/cluster#269](https://github.com/tuna-os/cluster/issues/269) | [Pods](#pods) |
| OOMKilled: build-service/deployment/build-service-controller-manager container manager | [tuna-os/cluster#270](https://github.com/tuna-os/cluster/issues/270) | [Pods](#pods) |
| OOMKilled: cert-manager/deployment/cert-manager-webhook container cert-manager-webhook | [tuna-os/cluster#271](https://github.com/tuna-os/cluster/issues/271) | [Pods](#pods) |
| OOMKilled: pipelines-as-code/deployment/cloudflared-konflux container cloudflared | [tuna-os/cluster#272](https://github.com/tuna-os/cluster/issues/272) | [Pods](#pods) |
| OOMKilled: pipelines-as-code/deployment/pipelines-as-code-controller container pac-controller | [tuna-os/cluster#273](https://github.com/tuna-os/cluster/issues/273) | [Pods](#pods) |
| OOMKilled: pipelines-as-code/deployment/pipelines-as-code-watcher container pac-watcher | not filed yet | [Pods](#pods) |
| OOMKilled: pipelines-as-code/deployment/smee-client container smee | not filed yet | [Pods](#pods) |
| OOMKilled: tekton-chains/deployment/tekton-chains-controller container tekton-chains-controller | not filed yet | [Pods](#pods) |
| OOMKilled: tekton-pipelines/deployment/tekton-pipelines-controller container tekton-pipelines-controller | not filed yet | [Pods](#pods) |
| OOMKilled: tekton-pipelines/deployment/tekton-pipelines-webhook container webhook | not filed yet | [Pods](#pods) |
| OOMKilled: tuna-ci-storage/daemonset/tuna-ci-scratch-provisioner container provisioner | not filed yet | [Pods](#pods) |
| Disk root on karnataka 82% full | not filed yet | [Nodes](#nodes) |
| Disk tuna-ci-scratch on karnataka 82% full | not filed yet | [Nodes](#nodes) |
| k3s on karnataka restarted 4 times in 24h | [tuna-os/cluster#254](https://github.com/tuna-os/cluster/issues/254) | [k3s restarts](#k3s-restarts) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-29T14:08:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 6 | 0.1 | 0.1 | 0.1 |
| last 24 h | 400 | 0.1 | 0.1 | 1.4 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-29T14:07:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 30 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 0 | - | 127 | 0.0/0.0/1.2 |
| tuna-os/installer | 0 | 0 | - | 56 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 2 | 8 | 0.4/3.1/4.4 | 87 | 0.0/0.0/4.4 |
| tuna-os/tunaos-packages | 0 | 0 | - | 20 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 127 | 97 | 3 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 84 | 98 | 2 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 56 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 30 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 20 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 1.9 (8%) | 17% | 11% (90 min) | 62.6 | 6.1 (10%) | 12.8 (20%) |
| karnataka | 28.0 | 7.3 (26%) | 92% | 50% (90 min) | 111.0 | 30.6 (28%) | 74.7 (67%) |

CPU requests by namespace (cores): bihar: `hive-lite` 0.8, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1, `default-tenant` 0.1; karnataka: `tuna-ci` 4.0, `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `tekton-pipelines` 0.3, `arc-systems` 0.2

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
| default-tenant/konflux-zot-data | karnataka | 747.0 | 915.8 | 82 | 28 |
| tuna-ci/tuna-iso-gpu-runner-49gtx-containers-root | karnataka | 747.2 | 915.8 | 82 | 28 |
| tuna-ci/tuna-iso-gpu-runner-49gtx-containers-runner | karnataka | 747.2 | 915.8 | 82 | 28 |
| tuna-ci/tuna-iso-gpu-runner-49gtx-work | karnataka | 747.2 | 915.8 | 82 | 28 |
| build-cache/sccache | bihar | 961.0 | 1903.7 | 50 | 0 |
| registry-cache/zot-build-cache | bihar | 961.0 | 1903.7 | 50 | 0 |
| registry-cache/zot-data | bihar | 961.0 | 1903.7 | 50 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 491.3 | 1861.9 | 26 | 3 |
| hive-lite/reef-data-bihar | bihar | 491.3 | 1861.9 | 26 | 3 |

## Pods

Containers waiting in a bad state now, OOMKilled in the last 24 h, or restarted in the last hour.

| namespace | workload | container | pods | waiting | restarts 1 h | restarts total | last OOMKill |
|---|---|---|---|---|---|---|---|
| tekton-pipelines | deployment/tekton-pipelines-webhook | webhook | 3 | - | 2 | 3 | 2026-12-30T13:44:45Z |
| build-service | deployment/build-service-controller-manager | manager | 1 | - | 1 | 6 | 2026-12-30T13:40:49Z |
| tekton-chains | deployment/tekton-chains-controller | tekton-chains-controller | 1 | - | 1 | 3 | 2026-12-30T13:39:11Z |
| tekton-pipelines | deployment/tekton-pipelines-controller | tekton-pipelines-controller | 1 | - | 1 | 3 | 2026-12-30T13:38:20Z |
| arc-systems | deployment/arc-gha-rs-controller | manager | 1 | - | 0 | 1 | 2026-12-30T13:41:57Z |
| cert-manager | deployment/cert-manager-webhook | cert-manager-webhook | 1 | - | 0 | 1 | 2026-12-30T13:44:44Z |
| pipelines-as-code | deployment/cloudflared-konflux | cloudflared | 1 | - | 0 | 1 | 2026-12-30T13:44:44Z |
| pipelines-as-code | deployment/pipelines-as-code-controller | pac-controller | 1 | - | 0 | 1 | 2026-12-30T13:41:57Z |
| pipelines-as-code | deployment/pipelines-as-code-watcher | pac-watcher | 1 | - | 0 | 1 | 2026-12-30T13:40:49Z |
| pipelines-as-code | deployment/smee-client | smee | 1 | - | 0 | 1 | 2026-12-30T13:43:05Z |
| tuna-ci-storage | daemonset/tuna-ci-scratch-provisioner | provisioner | 1 | - | 0 | 1 | 2026-12-30T13:43:05Z |
| konflux-operator | deployment/konflux-operator-controller-manager | manager | 1 | - | 2 | 6 | - |
| tekton-kueue | deployment/tekton-kueue-controller-manager | manager | 1 | - | 2 | 6 | - |
| cert-manager | deployment/cert-manager | cert-manager-controller | 1 | - | 1 | 4 | - |
| cert-manager | deployment/cert-manager-cainjector | cert-manager-cainjector | 1 | - | 1 | 4 | - |
| flux-system | deployment/helm-controller | manager | 1 | - | 1 | 22 | - |
| flux-system | deployment/kustomize-controller | manager | 1 | - | 1 | 23 | - |
| flux-system | deployment/notification-controller | manager | 1 | - | 1 | 4 | - |
| flux-system | deployment/source-controller | manager | 1 | - | 1 | 22 | - |
| integration-service | deployment/integration-service-controller-manager | manager | 1 | - | 1 | 4 | - |

## Flux

13 Ready, 0 not Ready, 1 suspended (private-repository objects not counted).

## k3s restarts

k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.

| node | starts 24 h | last start | bad conditions |
|---|---|---|---|
| bihar | 0 | - | - |
| karnataka | 4 | 2026-12-30T13:59:00Z | - |

## Host

karnataka, from `headroom.log` at 2026-12-30T14:00:15Z.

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
| mem_available_gib | 25.4 |
| node_bihar | cpu 4%, mem 18% |
| node_karnataka | cpu 102%, mem 70% |
| psi_io_some_avg10 | 5.68 |
| psi_mem_some_avg10 | 0.29 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 59 |
| var_free_gib | 19 |
| warnings | swap>=80%, /var<80G, karnataka-hot |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-30T14:00:20Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 48900.9, self:tuna-iso-gpu 5.0, self:tuna-ci-24.04 1.1 | 60282 | 8935 | 0.1/2.1 | 11 | 90/9/0 | 0 | 36 | 52.9/27.4 | 13.2 | 4.3/15.2 | 16.9/27.3 | 25/67/0/8 | 200 | GitHub | job-min/d PaC 97, GitHub 47464, either 1345 |
| tunaOS | hosted-ubuntu 33495.8, self:runs-on=51600864414/runner=kvm-amd64 3054.7, hosted-ubuntu-arm 2080.6 | 57682 | 5090 | 0.1/0.9 | 6 | 92/3/0 | 0 | 862 | 104.8/111.5 | 1.1 | 0.1/0.1 | 0.3/0.4 | 98/1/0/1 | 1020 | GitHub | job-min/d PaC 90, GitHub 33545, either 7674 |
| gtk-office-suite | hosted-ubuntu 16225.1, hosted-ubuntu-arm 169.0 | 17694 | 2601 | 0.0/0.6 | 0 | 93/2/0 | 0 | 1618 | 16326.0/834.9 | 90.8 | 0.1/0.2 | 0.8/6.8 | 91/8/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 10114, either 6280 |
| escape-hatch | hosted-ubuntu 7910.2, hosted-windows 547.3, hosted-macos 123.3 | 9309 | 1533 | 0.1/1.2 | 7 | 89/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 13, GitHub 7779, either 892 |
| tunaos-packages | hosted-ubuntu 4236.2, hosted-ubuntu-arm 3750.3, self:runs-on=52440329886/runner=chain-amd64 135.1 | 8942 | 999 | 0.1/0.7 | 3 | 87/8/0 | 0 | 210 | 11.8/47.2 | 0.5 | 0.1/0.1 | 0.2/0.9 | 98/1/0/1 | 10 | GitHub | job-min/d PaC 2, GitHub 4752, either 3606 |
| installer | hosted-ubuntu 5318.6, hosted-ubuntu-arm 303.0, self:tuna-iso-gpu 1.7 | 6523 | 3151 | 0.0/1.0 | 32 | 98/2/0 | 0 | 223 | 79.1/19.8 | 3.2 | 0.1/5.4 | 0.2/12.5 | 51/1/0/48 | 100 | split | job-min/d PaC 516, GitHub 2330, either 2775 |
| compass | hosted-ubuntu 4320.3, hosted-ubuntu-arm 218.3 | 5159 | 1020 | 0.1/1.8 | 0 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 566, either 3972 |
| ohio | hosted-ubuntu 3818.4, hosted-ubuntu-arm 612.2 | 4637 | 558 | 0.1/0.5 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 4082, either 347 |
| [private] | hosted-ubuntu 2392.3, hosted-macos 14.5, hosted-ubuntu-arm 13.1 | 2726 | 766 | 0.1/0.9 | 30 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 7, GitHub 2382, either 29 |
| tromso | hosted-ubuntu 1451.4, hosted-ubuntu-arm 628.0, self:runs-on=51403213922/runner=bst-amd64 8.3 | 2329 | 177 | 0.1/1.1 | 33 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2143, either 5 |
| spindle | hosted-ubuntu 1668.8, hosted-ubuntu-arm 1.4, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 1837 | 501 | 0.1/0.9 | 13 | 97/1/0 | 0 | 17 | 25.9/18.4 | 13.7 | 3.8/8.5 | 15.8/34.8 | 53/24/0/24 | 250 | split | job-min/d PaC 98, GitHub 8, either 1563 |
| bootables | hosted-ubuntu 1579.3 | 1631 | 117 | 0.1/1.4 | 0 | 88/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 124, either 1454 |
| hive-lite | hosted-ubuntu 1204.7, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1259 | 157 | 0.1/1.0 | 43 | 95/5/0 | 0 | 15 | 1791.5/0.4 | 1074.6 | 21.3/28.6 | 10.2/25.6 | 0/0/9/91 | - | PaC | job-min/d PaC 947, GitHub 0, either 257 |
| tuna-auth | hosted-ubuntu 566.6 | 630 | 197 | 0.1/0.9 | 10 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 443 |
| fisherman | hosted-ubuntu 443.9, hosted-ubuntu-arm 11.3 | 550 | 125 | 0.2/1.9 | 17 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 441, either 13 |
| bst-image-template | hosted-ubuntu 529.6 | 539 | 45 | 0.1/0.6 | 0 | 90/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 528, either 0 |
| athens | hosted-ubuntu 464.8 | 471 | 73 | 0.1/0.1 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 464, either 0 |
| bootc-vdi | hosted-ubuntu 389.8 | 402 | 42 | 0.1/0.4 | 0 | 64/30/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 386, either 3 |
| brussels | hosted-ubuntu 164.3, hosted-ubuntu-arm 160.1, self:runs-on=51398259535/runner=bst-amd64/image=ubuntu26-full-x64 4.3 | 392 | 86 | 0.2/1.1 | 23 | 94/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 354, either 3; BuildStream base rebuild suspected: WRONG |
| remora | hosted-ubuntu 327.5 | 388 | 103 | 0.2/1.4 | 13 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 319, either 7 |
| tuna-mail | hosted-ubuntu 292.0 | 309 | 37 | 0.1/1.3 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 292 |
| ci | hosted-ubuntu 137.5, self:runs-on=51434699741/runner=konflux-amd64 37.7, self:runs-on=51522101743/runner=konflux-amd64 35.2 | 303 | 25 | 0.1/0.3 | 0 | 93/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 165, either 133 |
| iso-builder | hosted-ubuntu 136.3, self:tuna-iso-gpu 54.4 | 212 | 30 | 0.1/0.6 | 14 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 187, either 3 |
| blueshell | hosted-ubuntu 171.8, hosted-ubuntu-arm 17.1 | 195 | 34 | 0.1/0.4 | 0 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 54, either 134 |
| tuna-remote | hosted-ubuntu 168.2 | 180 | 44 | 0.1/0.6 | 0 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 124, either 44 |
| tacklebox | hosted-ubuntu 156.4, hosted-ubuntu-arm 0.6, hosted-macos 0.3 | 172 | 51 | 0.1/0.4 | 21 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 117, either 39 |
| tuta-unofficial-sdk | hosted-ubuntu 157.3 | 162 | 21 | 0.1/0.5 | 0 | 100/0/0 | 14 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 155, either 1 |
| docs | hosted-ubuntu 72.6, hosted-macos 4.1 | 143 | 179 | 0.1/0.8 | 7 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 33, either 40 |
| bluefin-cli | hosted-ubuntu 57.8, hosted-windows 16.2, hosted-macos 5.6 | 112 | 87 | 0.1/0.8 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 74, either 5 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| gnome-extensions-store | hosted-ubuntu 63.6, hosted-ubuntu-arm 4.2 | 78 | 38 | 0.1/0.5 | 0 | 98/2/0 | 3 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 44, either 23 |
| tuna-system | hosted-ubuntu 63.3, hosted-ubuntu-arm 5.8 | 77 | 61 | 0.1/0.3 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 68, either 0 |
| proton-unofficial-sdk | hosted-ubuntu 34.6, hosted-ubuntu-arm 17.3 | 69 | 35 | 0.4/1.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 51 |
| mandelbrot | hosted-ubuntu 47.2 | 48 | 7 | 0.1/0.3 | 11 | 91/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 36, either 10 |
| bst-ci | hosted-ubuntu 40.7 | 42 | 25 | 0.0/0.1 | 17 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 39, either 1 |
| .github | hosted-ubuntu 12.1 | 39 | 88 | 0.1/0.8 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
| quickcast | hosted-ubuntu 25.4 | 30 | 15 | 0.1/0.9 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 25 |
| homebrew-tap | hosted-ubuntu 18.6 | 23 | 25 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 16, either 1 |
| Tavern | hosted-ubuntu 18.6 | 21 | 24 | 0.1/0.1 | 10 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 13, either 4 |
| ccleft | hosted-ubuntu 9.0 | 13 | 15 | 0.1/0.7 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 9 |
