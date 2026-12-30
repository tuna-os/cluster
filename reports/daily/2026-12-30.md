# Cluster report

Generated 2026-12-30T06:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

Collectors that failed this run (their sections may be missing): `var` (AttributeError: 'Observer' object has no attribute 'c_var')

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 80% full | [tuna-os/cluster#264](https://github.com/tuna-os/cluster/issues/264) | [Nodes](#nodes) |
| Disk tuna-ci-scratch on karnataka 80% full | [tuna-os/cluster#265](https://github.com/tuna-os/cluster/issues/265) | [Nodes](#nodes) |
| k3s on karnataka restarted 3 times in 24h | [tuna-os/cluster#254](https://github.com/tuna-os/cluster/issues/254) | [k3s restarts](#k3s-restarts) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-29T06:11:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 15 | 0.1 | 0.1 | 0.1 |
| last 24 h | 385 | 0.1 | 0.1 | 1.6 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-29T06:11:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 2 | 0.0/0.0/0.0 | 32 | 0.0/0.0/0.1 |
| tuna-os/gtk-office-suite | 0 | 2 | 0.0/0.0/0.0 | 111 | 0.0/0.0/0.8 |
| tuna-os/installer | 0 | 8 | 0.0/0.0/0.0 | 57 | 0.0/0.0/0.8 |
| tuna-os/tunaOS | 0 | 0 | - | 78 | 0.0/0.0/0.2 |
| tuna-os/tunaos-packages | 0 | 1 | 0.0/0.0/0.0 | 26 | 0.0/0.0/0.4 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 111 | 95 | 5 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 77 | 97 | 3 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 57 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 32 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 26 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 2.8 (12%) | 19% | 20% (90 min) | 62.6 | 7.8 (13%) | 10.8 (17%) |
| karnataka | 28.0 | 7.2 (26%) | 42% | 48% (90 min) | 111.0 | 30.5 (28%) | 66.5 (60%) |

CPU requests by namespace (cores): bihar: `hive-lite` 1.8, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `tuna-ci` 4.0, `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `tekton-pipelines` 0.2, `arc-systems` 0.2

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
| tuna-ci/runner-ceiling | pods | 1 | 14 | 7 |
| tuna-ci/runner-ceiling | requests.cpu | 4 | 28 | 14 |
| tuna-ci/runner-ceiling | requests.memory | 16.0 GiB | 82.0 GiB | 20 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 736.3 | 915.8 | 80 | 22 |
| tuna-ci/tuna-iso-gpu-runner-hflrf-containers-root | karnataka | 735.0 | 915.8 | 80 | 22 |
| tuna-ci/tuna-iso-gpu-runner-hflrf-containers-runner | karnataka | 735.0 | 915.8 | 80 | 22 |
| tuna-ci/tuna-iso-gpu-runner-hflrf-work | karnataka | 735.0 | 915.8 | 80 | 22 |
| build-cache/sccache | bihar | 936.0 | 1903.7 | 49 | 0 |
| registry-cache/zot-build-cache | bihar | 936.0 | 1903.7 | 49 | 0 |
| registry-cache/zot-data | bihar | 936.0 | 1903.7 | 49 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 471.9 | 1861.9 | 25 | 2 |
| hive-lite/reef-data-bihar | bihar | 471.9 | 1861.9 | 25 | 2 |

## Pods

Containers waiting in a bad state now, OOMKilled in the last 24 h, or restarted in the last hour.

| namespace | workload | container | pods | waiting | restarts 1 h | restarts total | last OOMKill |
|---|---|---|---|---|---|---|---|
| tekton-chains | deployment/tekton-chains-controller | tekton-chains-controller | 1 | - | 0 | 2 | 2026-12-30T04:13:44Z |

## Flux

13 Ready, 0 not Ready, 1 suspended (private-repository objects not counted).

## k3s restarts

k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.

| node | starts 24 h | last start | bad conditions |
|---|---|---|---|
| bihar | 0 | - | - |
| karnataka | 3 | 2026-12-30T04:13:00Z | - |

## Host

karnataka, from `headroom.log` at 2026-12-30T05:58:15Z.

| metric | value |
|---|---|
| disk_containerd_gib | 62.3 |
| disk_du_measured_at | 2026-12-30T00:28:18Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 21.0 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 172.1 |
| disk_other_2_gib | 161.5 |
| disk_other_3_gib | 91.3 |
| disk_other_4_gib | 65.7 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 556.2 |
| disk_pool_gib | 61.9 |
| disk_used_gib | 707.4 |
| mem_available_gib | 37.1 |
| node_bihar | cpu 25%, mem 11% |
| node_karnataka | cpu 39%, mem 63% |
| psi_io_some_avg10 | 1.38 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 59 |
| var_free_gib | 4 |
| warnings | swap>=80%, /var<80G |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-30T05:01:40Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 49771.7, self:tuna-ci-24.04 101.4, self:tuna-iso-gpu 4.9 | 61180 | 9597 | 0.1/2.1 | 11 | 92/8/0 | 0 | 101 | 156.0/102.3 | 13.9 | 1.1/9.2 | 14.6/24.2 | 49/48/0/3 | 200 | GitHub | job-min/d PaC 91, GitHub 48330, either 1455 |
| tunaOS | hosted-ubuntu 36708.6, self:runs-on=51600864414/runner=kvm-amd64 2852.9, hosted-ubuntu-arm 2082.9 | 60538 | 5952 | 0.1/1.0 | 5 | 93/3/0 | 0 | 861 | 134.2/202.0 | 1.4 | 0.1/0.1 | 0.3/0.4 | 98/1/0/1 | 1020 | GitHub | job-min/d PaC 90, GitHub 36701, either 7834 |
| gtk-office-suite | hosted-ubuntu 15807.7, hosted-ubuntu-arm 189.8 | 17432 | 2545 | 0.0/0.8 | 0 | 93/2/0 | 0 | 1577 | 15578.1/811.4 | 88.9 | 0.1/0.2 | 0.8/7.3 | 91/8/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 10067, either 5930 |
| tunaos-packages | hosted-ubuntu 6195.8, hosted-ubuntu-arm 5869.0, self:runs-on=52440329886/runner=chain-amd64 135.1 | 13009 | 963 | 0.1/0.9 | 4 | 86/11/0 | 0 | 226 | 25.2/58.3 | 1.0 | 0.1/0.1 | 0.2/4.8 | 97/2/0/1 | 10 | GitHub | job-min/d PaC 3, GitHub 9433, either 3002 |
| escape-hatch | hosted-ubuntu 9914.4, hosted-windows 1154.0, hosted-macos 302.1 | 12422 | 2359 | 0.1/1.4 | 5 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 14, GitHub 10490, either 1023 |
| compass | hosted-ubuntu 4703.8, hosted-ubuntu-arm 246.2 | 5714 | 1086 | 0.1/2.3 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 569, either 4380 |
| installer | hosted-ubuntu 4331.5, hosted-ubuntu-arm 238.3, self:tuna-iso-gpu 0.9 | 5667 | 2651 | 0.1/1.6 | 32 | 98/2/0 | 0 | 278 | 339.3/66.4 | 11.0 | 2.1/12.5 | 1.0/33.8 | 53/1/5/41 | 100 | split | job-min/d PaC 425, GitHub 1837, either 2307 |
| ohio | hosted-ubuntu 3247.6, hosted-ubuntu-arm 501.6 | 3978 | 566 | 0.1/0.7 | 0 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 3446, either 302 |
| tromso | hosted-ubuntu 1694.4, hosted-ubuntu-arm 628.0, self:runs-on=51284788578/runner=bst-amd64 9.8 | 2598 | 197 | 0.1/1.1 | 33 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2403, either 6 |
| [private] | hosted-ubuntu 2158.9, hosted-macos 14.9, hosted-ubuntu-arm 13.5 | 2506 | 759 | 0.1/0.9 | 31 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 7, GitHub 2150, either 29 |
| spindle | hosted-ubuntu 1920.3, hosted-ubuntu-arm 1.4, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 2090 | 576 | 0.1/0.7 | 13 | 96/2/0 | 0 | 41 | 54.3/34.7 | 11.9 | 3.2/9.3 | 15.8/35.4 | 51/22/0/27 | 250 | split | job-min/d PaC 117, GitHub 8, either 1796 |
| bootables | hosted-ubuntu 1583.7 | 1636 | 117 | 0.1/1.4 | 0 | 88/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 124, either 1459 |
| hive-lite | hosted-ubuntu 1166.2, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1242 | 166 | 0.1/1.1 | 44 | 90/10/0 | 0 | 32 | 1762.3/2.7 | 495.5 | 4.1/16.8 | 26.4/30.2 | 18/43/4/36 | - | PaC | job-min/d PaC 847, GitHub 0, either 319 |
| tuna-auth | hosted-ubuntu 568.7 | 630 | 203 | 0.1/0.6 | 11 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 445 |
| fisherman | hosted-ubuntu 427.6, hosted-ubuntu-arm 10.8 | 541 | 121 | 0.2/2.3 | 16 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 425, either 13 |
| tuna-mail | hosted-ubuntu 471.2 | 482 | 51 | 0.1/0.5 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 471 |
| bst-image-template | hosted-ubuntu 470.9 | 477 | 46 | 0.1/0.4 | 0 | 93/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 470, either 0 |
| athens | hosted-ubuntu 433.2 | 439 | 64 | 0.1/0.1 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 433, either 0 |
| brussels | hosted-ubuntu 198.2, hosted-ubuntu-arm 160.1, self:runs-on=51398259535/runner=bst-amd64/image=ubuntu26-full-x64 4.3 | 424 | 90 | 0.1/1.1 | 24 | 95/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 388, either 3; BuildStream base rebuild suspected: WRONG |
| bootc-vdi | hosted-ubuntu 350.4 | 362 | 38 | 0.1/0.4 | 0 | 64/30/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 346, either 3 |
| remora | hosted-ubuntu 300.2 | 354 | 92 | 0.2/1.5 | 13 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 293, either 6 |
| ci | hosted-ubuntu 143.1, self:runs-on=51434699741/runner=konflux-amd64 37.7, self:runs-on=51522101743/runner=konflux-amd64 35.2 | 310 | 22 | 0.1/0.3 | 0 | 92/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 176, either 128 |
| iso-builder | hosted-ubuntu 204.1, self:tuna-iso-gpu 29.5, hosted-windows 0.8 | 264 | 62 | 0.1/0.8 | 18 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 230, either 4 |
| blueshell | hosted-ubuntu 212.6, hosted-ubuntu-arm 20.1 | 244 | 40 | 0.1/1.0 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 54, either 178 |
| tuna-remote | hosted-ubuntu 167.9 | 184 | 47 | 0.1/0.8 | 0 | 82/18/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 122, either 45 |
| docs | hosted-ubuntu 83.8, hosted-macos 10.3 | 176 | 215 | 0.1/0.9 | 7 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 45, either 45 |
| tacklebox | hosted-ubuntu 134.8, hosted-ubuntu-arm 0.6, hosted-macos 0.4 | 148 | 50 | 0.1/0.4 | 20 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 95, either 41 |
| bluefin-cli | hosted-ubuntu 71.6, hosted-windows 21.1, hosted-macos 6.6 | 140 | 115 | 0.1/0.8 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 92, either 6 |
| tuta-unofficial-sdk | hosted-ubuntu 117.0 | 121 | 17 | 0.1/0.6 | 0 | 100/0/0 | 18 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 115, either 1 |
| proton-unofficial-sdk | hosted-ubuntu 35.4, hosted-ubuntu-arm 16.6 | 88 | 37 | 0.5/2.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 52 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| gnome-extensions-store | hosted-ubuntu 63.7, hosted-ubuntu-arm 4.2 | 78 | 39 | 0.1/0.5 | 0 | 98/2/0 | 3 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 44, either 23 |
| tuna-system | hosted-ubuntu 59.3, hosted-ubuntu-arm 5.6 | 73 | 58 | 0.1/0.3 | 0 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 64, either 0 |
| Tavern | hosted-ubuntu 56.0 | 67 | 64 | 0.1/0.3 | 9 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 44, either 11 |
| mandelbrot | hosted-ubuntu 62.0 | 65 | 9 | 0.1/0.7 | 11 | 94/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 50, either 11 |
| quickcast | hosted-ubuntu 42.2 | 50 | 24 | 0.1/0.9 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 42 |
| .github | hosted-ubuntu 13.1 | 44 | 95 | 0.1/0.9 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 13 |
| bst-ci | hosted-ubuntu 38.1 | 43 | 26 | 0.1/0.5 | 15 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 36, either 1 |
| homebrew-tap | hosted-ubuntu 20.6 | 25 | 26 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 18, either 1 |
| ccleft | hosted-ubuntu 10.2 | 16 | 17 | 0.1/0.8 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 10 |
