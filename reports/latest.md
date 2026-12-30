# Cluster report

Generated 2026-12-30T12:37:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

Collectors that failed this run (their sections may be missing): `var` (AttributeError: 'Observer' object has no attribute 'c_var')

## Open findings

| finding | issue | section |
|---|---|---|
| k3s on karnataka restarted 3 times in 24h | [tuna-os/cluster#254](https://github.com/tuna-os/cluster/issues/254) | [k3s restarts](#k3s-restarts) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-29T12:51:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 11 | 0.1 | 0.1 | 0.1 |
| last 24 h | 403 | 0.1 | 0.1 | 1.6 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-29T12:51:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 28 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 2 | 0.0/0.0/0.0 | 133 | 0.0/0.0/1.2 |
| tuna-os/installer | 0 | 0 | - | 58 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 8 | 0.0/0.0/0.0 | 79 | 0.0/0.0/0.2 |
| tuna-os/tunaos-packages | 0 | 0 | - | 20 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 133 | 97 | 3 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 78 | 97 | 3 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 58 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 28 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 20 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 1.8 (8%) | 5% | 10% (90 min) | 62.6 | 5.8 (9%) | 5.7 (9%) |
| karnataka | 28.0 | 3.2 (11%) | 38% | 30% (90 min) | 111.0 | 14.5 (13%) | 67.7 (61%) |

CPU requests by namespace (cores): bihar: `hive-lite` 0.8, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `tekton-pipelines` 0.2, `arc-systems` 0.2, `konflux-operator` 0.1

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
| tuna-ci/runner-ceiling | pods | 0 | 14 | 0 |
| tuna-ci/runner-ceiling | requests.cpu | 0 | 28 | 0 |
| tuna-ci/runner-ceiling | requests.memory | 0.0 GiB | 82.0 GiB | 0 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 685.8 | 915.8 | 75 | 24 |
| build-cache/sccache | bihar | 954.5 | 1903.7 | 50 | 0 |
| registry-cache/zot-build-cache | bihar | 954.5 | 1903.7 | 50 | 0 |
| registry-cache/zot-data | bihar | 954.5 | 1903.7 | 50 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 485.9 | 1861.9 | 26 | 2 |
| hive-lite/reef-data-bihar | bihar | 485.9 | 1861.9 | 26 | 2 |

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

karnataka, from `headroom.log` at 2026-12-30T12:29:01Z.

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
| mem_available_gib | 48.1 |
| node_bihar | cpu 7%, mem 9% |
| node_karnataka | cpu 25%, mem 58% |
| psi_io_some_avg10 | 1.41 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 59 |
| var_free_gib | 22 |
| warnings | swap>=80%, /var<80G |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-30T12:01:11Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 47867.9, self:tuna-iso-gpu 4.9, self:tuna-ci-24.04 1.1 | 59421 | 8521 | 0.1/2.1 | 11 | 90/9/0 | 0 | 52 | 82.0/43.7 | 14.2 | 3.3/13.7 | 16.5/25.9 | 35/60/0/6 | 200 | GitHub | job-min/d PaC 96, GitHub 46292, either 1484 |
| tunaOS | hosted-ubuntu 30884.1, self:runs-on=51600864414/runner=kvm-amd64 2723.2, hosted-ubuntu-arm 2055.3 | 53641 | 5094 | 0.1/0.9 | 5 | 92/3/0 | 0 | 852 | 117.7/150.9 | 1.2 | 0.1/0.1 | 0.3/0.4 | 98/1/0/1 | 1020 | GitHub | job-min/d PaC 88, GitHub 30693, either 7717 |
| gtk-office-suite | hosted-ubuntu 15205.3, hosted-ubuntu-arm 173.4 | 16736 | 2594 | 0.0/0.6 | 0 | 93/2/0 | 0 | 1618 | 16163.5/832.3 | 89.9 | 0.1/0.2 | 0.8/6.9 | 91/8/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 9476, either 5902 |
| escape-hatch | hosted-ubuntu 7836.5, hosted-windows 588.0, hosted-macos 140.0 | 9430 | 1683 | 0.1/1.4 | 6 | 90/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 13, GitHub 7739, either 918 |
| tunaos-packages | hosted-ubuntu 4289.2, hosted-ubuntu-arm 3964.5, self:runs-on=52440329886/runner=chain-amd64 135.1 | 9317 | 1013 | 0.1/1.0 | 3 | 90/8/0 | 0 | 216 | 17.6/61.1 | 0.7 | 0.1/0.1 | 0.2/1.9 | 98/1/0/1 | 10 | GitHub | job-min/d PaC 2, GitHub 4738, either 3886 |
| installer | hosted-ubuntu 5142.8, hosted-ubuntu-arm 294.5, self:tuna-iso-gpu 1.7 | 6756 | 3141 | 0.1/1.6 | 32 | 98/2/0 | 0 | 234 | 123.5/25.9 | 4.7 | 0.6/6.6 | 0.2/15.9 | 52/1/0/47 | 100 | split | job-min/d PaC 509, GitHub 2229, either 2699 |
| compass | hosted-ubuntu 4574.0, hosted-ubuntu-arm 233.4 | 5571 | 1053 | 0.1/2.1 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 581, either 4225 |
| ohio | hosted-ubuntu 3795.1, hosted-ubuntu-arm 601.1 | 4620 | 570 | 0.1/0.6 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 4056, either 339 |
| [private] | hosted-ubuntu 2390.2, hosted-macos 14.6, hosted-ubuntu-arm 13.2 | 2754 | 770 | 0.1/0.9 | 30 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 7, GitHub 2381, either 29 |
| tromso | hosted-ubuntu 1451.4, hosted-ubuntu-arm 628.0, self:runs-on=51403213922/runner=bst-amd64 8.3 | 2329 | 177 | 0.1/1.1 | 33 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2143, either 5 |
| spindle | hosted-ubuntu 1717.4, hosted-ubuntu-arm 1.4, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 1902 | 519 | 0.1/0.9 | 13 | 97/1/0 | 0 | 33 | 43.6/26.9 | 11.9 | 3.5/9.1 | 15.8/35.5 | 48/21/0/30 | 250 | split | job-min/d PaC 103, GitHub 8, either 1607 |
| bootables | hosted-ubuntu 1583.7 | 1636 | 117 | 0.1/1.4 | 0 | 88/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 124, either 1459 |
| hive-lite | hosted-ubuntu 1069.3, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1150 | 161 | 0.2/1.1 | 43 | 90/10/0 | 0 | 26 | 1813.8/1.8 | 627.8 | 5.4/22.2 | 26.9/30.3 | 0/50/5/45 | - | PaC | job-min/d PaC 829, GitHub 0, either 240 |
| tuna-auth | hosted-ubuntu 569.8 | 632 | 199 | 0.1/0.7 | 11 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 446 |
| bst-image-template | hosted-ubuntu 529.6 | 539 | 45 | 0.1/0.6 | 0 | 90/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 528, either 0 |
| fisherman | hosted-ubuntu 426.3, hosted-ubuntu-arm 10.8 | 529 | 122 | 0.2/1.9 | 16 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 423, either 13 |
| athens | hosted-ubuntu 464.8 | 471 | 73 | 0.1/0.1 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 464, either 0 |
| bootc-vdi | hosted-ubuntu 381.5 | 394 | 41 | 0.1/0.4 | 0 | 64/30/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 377, either 3 |
| brussels | hosted-ubuntu 164.3, hosted-ubuntu-arm 160.1, self:runs-on=51398259535/runner=bst-amd64/image=ubuntu26-full-x64 4.3 | 392 | 86 | 0.2/1.1 | 23 | 94/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 354, either 3; BuildStream base rebuild suspected: WRONG |
| remora | hosted-ubuntu 327.5 | 388 | 103 | 0.2/1.4 | 13 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 319, either 7 |
| tuna-mail | hosted-ubuntu 358.5 | 371 | 42 | 0.1/0.7 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 358 |
| ci | hosted-ubuntu 137.4, self:runs-on=51434699741/runner=konflux-amd64 37.7, self:runs-on=51522101743/runner=konflux-amd64 35.2 | 303 | 24 | 0.1/0.3 | 0 | 93/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 165, either 133 |
| iso-builder | hosted-ubuntu 185.2, self:tuna-iso-gpu 64.5 | 275 | 37 | 0.2/0.6 | 15 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 246, either 3 |
| blueshell | hosted-ubuntu 191.4, hosted-ubuntu-arm 17.1 | 216 | 36 | 0.1/0.6 | 0 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 45, either 162 |
| tuna-remote | hosted-ubuntu 168.2 | 180 | 44 | 0.1/0.6 | 0 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 124, either 44 |
| tacklebox | hosted-ubuntu 152.8, hosted-ubuntu-arm 0.6, hosted-macos 0.3 | 168 | 51 | 0.1/0.4 | 21 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 116, either 37 |
| docs | hosted-ubuntu 77.2, hosted-macos 4.4 | 166 | 199 | 0.2/0.9 | 8 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 35, either 43 |
| tuta-unofficial-sdk | hosted-ubuntu 157.3 | 162 | 21 | 0.1/0.5 | 0 | 100/0/0 | 14 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 155, either 1 |
| bluefin-cli | hosted-ubuntu 57.8, hosted-windows 16.2, hosted-macos 5.6 | 112 | 87 | 0.1/0.8 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 74, either 5 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| gnome-extensions-store | hosted-ubuntu 63.7, hosted-ubuntu-arm 4.2 | 78 | 39 | 0.1/0.5 | 0 | 98/2/0 | 3 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 44, either 23 |
| tuna-system | hosted-ubuntu 63.3, hosted-ubuntu-arm 5.8 | 77 | 61 | 0.1/0.3 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 68, either 0 |
| proton-unofficial-sdk | hosted-ubuntu 34.7, hosted-ubuntu-arm 17.3 | 69 | 36 | 0.4/1.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 51 |
| mandelbrot | hosted-ubuntu 47.2 | 48 | 7 | 0.1/0.3 | 11 | 91/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 36, either 10 |
| bst-ci | hosted-ubuntu 38.4 | 43 | 26 | 0.1/0.4 | 15 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 37, either 1 |
| .github | hosted-ubuntu 12.1 | 39 | 88 | 0.1/0.8 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
| quickcast | hosted-ubuntu 28.4 | 34 | 16 | 0.2/0.9 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 28 |
| Tavern | hosted-ubuntu 21.4 | 25 | 27 | 0.1/0.2 | 10 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 15, either 5 |
| homebrew-tap | hosted-ubuntu 18.6 | 23 | 25 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 16, either 1 |
| ccleft | hosted-ubuntu 9.0 | 13 | 15 | 0.1/0.7 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 9 |
