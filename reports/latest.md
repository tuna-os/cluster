# Cluster report

Generated 2026-12-30T06:37:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

Collectors that failed this run (their sections may be missing): `var` (AttributeError: 'Observer' object has no attribute 'c_var')

## Open findings

| finding | issue | section |
|---|---|---|
| k3s on karnataka restarted 3 times in 24h | [tuna-os/cluster#254](https://github.com/tuna-os/cluster/issues/254) | [k3s restarts](#k3s-restarts) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-29T06:37:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 21 | 0.1 | 0.1 | 0.1 |
| last 24 h | 396 | 0.1 | 0.1 | 1.6 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-29T06:37:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 4 | 0.0/0.0/0.0 | 34 | 0.0/0.0/0.1 |
| tuna-os/gtk-office-suite | 0 | 8 | 0.0/0.0/0.0 | 117 | 0.0/0.0/0.8 |
| tuna-os/installer | 0 | 6 | 0.0/0.0/0.0 | 58 | 0.0/0.0/0.8 |
| tuna-os/tunaOS | 0 | 0 | - | 78 | 0.0/0.0/0.2 |
| tuna-os/tunaos-packages | 0 | 0 | - | 26 | 0.0/0.0/0.4 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 117 | 95 | 5 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 77 | 97 | 3 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 58 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 34 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 26 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 4.3 (18%) | 25% | 20% (90 min) | 62.6 | 10.8 (17%) | 7.5 (12%) |
| karnataka | 28.0 | 3.3 (12%) | 50% | 54% (90 min) | 111.0 | 14.6 (13%) | 67.0 (60%) |

CPU requests by namespace (cores): bihar: `hive-lite` 3.2, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `tekton-pipelines` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1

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
| default-tenant/konflux-zot-data | karnataka | 696.0 | 915.8 | 76 | 21 |
| build-cache/sccache | bihar | 937.2 | 1903.7 | 49 | 0 |
| registry-cache/zot-build-cache | bihar | 937.2 | 1903.7 | 49 | 0 |
| registry-cache/zot-data | bihar | 937.2 | 1903.7 | 49 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 487.7 | 1861.9 | 26 | 2 |
| hive-lite/reef-data-bihar | bihar | 487.7 | 1861.9 | 26 | 2 |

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

karnataka, from `headroom.log` at 2026-12-30T06:28:18Z.

| metric | value |
|---|---|
| disk_containerd_gib | 63.4 |
| disk_du_measured_at | 2026-12-30T06:24:22Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 38.4 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 194.8 |
| disk_other_2_gib | 172.7 |
| disk_other_3_gib | 89.9 |
| disk_other_4_gib | 65.7 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 587.8 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 695.5 |
| mem_available_gib | 44.5 |
| node_bihar | cpu 29%, mem 17% |
| node_karnataka | cpu 29%, mem 64% |
| psi_io_some_avg10 | 0.00 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 59 |
| var_free_gib | 4 |
| warnings | swap>=80%, /var<80G |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-30T06:00:44Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 51815.8, self:tuna-ci-24.04 46.8, self:tuna-iso-gpu 4.9 | 65081 | 9466 | 0.1/2.2 | 11 | 90/9/0 | 0 | 90 | 141.9/88.6 | 14.2 | 1.2/10.7 | 14.9/26.4 | 47/50/0/3 | 200 | GitHub | job-min/d PaC 93, GitHub 50328, either 1445 |
| tunaOS | hosted-ubuntu 35171.9, self:runs-on=51600864414/runner=kvm-amd64 2852.9, hosted-ubuntu-arm 2082.9 | 58997 | 5740 | 0.1/1.0 | 5 | 92/3/0 | 0 | 857 | 128.1/186.9 | 1.3 | 0.1/0.1 | 0.3/0.4 | 98/1/0/1 | 1020 | GitHub | job-min/d PaC 93, GitHub 35184, either 7811 |
| gtk-office-suite | hosted-ubuntu 17169.1, hosted-ubuntu-arm 189.8 | 18671 | 2582 | 0.0/0.7 | 0 | 94/2/0 | 0 | 1577 | 15656.3/812.5 | 89.3 | 0.1/0.2 | 0.8/7.3 | 91/8/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 11070, either 6288 |
| tunaos-packages | hosted-ubuntu 6060.4, hosted-ubuntu-arm 5680.9, self:runs-on=52440329886/runner=chain-amd64 135.1 | 12660 | 897 | 0.1/0.9 | 4 | 86/11/0 | 0 | 225 | 23.8/58.5 | 1.0 | 0.1/0.1 | 0.2/4.5 | 97/2/0/1 | 10 | GitHub | job-min/d PaC 3, GitHub 9305, either 2807 |
| escape-hatch | hosted-ubuntu 9815.1, hosted-windows 1135.8, hosted-macos 299.3 | 12317 | 2408 | 0.1/1.4 | 5 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 13, GitHub 10274, either 1115 |
| installer | hosted-ubuntu 4851.3, hosted-ubuntu-arm 272.3, self:tuna-iso-gpu 1.3 | 6436 | 2999 | 0.1/1.8 | 32 | 97/2/0 | 0 | 289 | 339.3/69.0 | 10.6 | 2.0/12.5 | 0.8/32.4 | 55/1/4/39 | 100 | split | job-min/d PaC 490, GitHub 2127, either 2507 |
| compass | hosted-ubuntu 4703.8, hosted-ubuntu-arm 246.2 | 5714 | 1086 | 0.1/2.3 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 569, either 4380 |
| ohio | hosted-ubuntu 3294.8, hosted-ubuntu-arm 523.6 | 4052 | 574 | 0.1/0.7 | 0 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 3507, either 310 |
| tromso | hosted-ubuntu 1692.6, hosted-ubuntu-arm 628.0, self:runs-on=51284788578/runner=bst-amd64 9.8 | 2596 | 195 | 0.1/1.1 | 33 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2401, either 6 |
| [private] | hosted-ubuntu 2196.1, hosted-macos 14.8, hosted-ubuntu-arm 13.4 | 2534 | 762 | 0.1/0.9 | 30 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 7, GitHub 2185, either 30 |
| spindle | hosted-ubuntu 1919.1, hosted-ubuntu-arm 1.4, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 2104 | 558 | 0.1/0.8 | 13 | 97/1/0 | 0 | 41 | 54.3/34.7 | 11.9 | 3.2/9.3 | 15.8/35.4 | 51/22/0/27 | 250 | split | job-min/d PaC 110, GitHub 8, either 1802 |
| bootables | hosted-ubuntu 1583.7 | 1636 | 117 | 0.1/1.4 | 0 | 88/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 124, either 1459 |
| hive-lite | hosted-ubuntu 1088.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1166 | 167 | 0.2/1.1 | 44 | 90/10/0 | 0 | 30 | 1769.2/2.3 | 530.7 | 4.5/18.6 | 26.6/30.2 | 12/46/4/38 | - | PaC | job-min/d PaC 835, GitHub 0, either 253 |
| tuna-auth | hosted-ubuntu 568.7 | 630 | 203 | 0.1/0.6 | 11 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 445 |
| brussels | hosted-ubuntu 351.8, hosted-ubuntu-arm 160.1, self:runs-on=51398259535/runner=bst-amd64/image=ubuntu26-full-x64 4.3 | 578 | 104 | 0.1/1.0 | 26 | 94/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 541, either 3; BuildStream base rebuild suspected: WRONG |
| fisherman | hosted-ubuntu 427.6, hosted-ubuntu-arm 10.8 | 541 | 121 | 0.2/2.3 | 16 | 92/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 425, either 13 |
| tuna-mail | hosted-ubuntu 471.2 | 482 | 51 | 0.1/0.5 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 471 |
| bst-image-template | hosted-ubuntu 470.9 | 477 | 46 | 0.1/0.4 | 0 | 93/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 470, either 0 |
| athens | hosted-ubuntu 433.2 | 439 | 64 | 0.1/0.1 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 433, either 0 |
| bootc-vdi | hosted-ubuntu 355.3 | 367 | 38 | 0.1/0.4 | 0 | 64/30/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 351, either 3 |
| remora | hosted-ubuntu 300.2 | 354 | 92 | 0.2/1.5 | 13 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 293, either 6 |
| ci | hosted-ubuntu 143.1, self:runs-on=51434699741/runner=konflux-amd64 37.7, self:runs-on=51522101743/runner=konflux-amd64 35.2 | 310 | 22 | 0.1/0.3 | 0 | 92/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 176, either 128 |
| iso-builder | hosted-ubuntu 204.1, self:tuna-iso-gpu 29.5, hosted-windows 0.8 | 264 | 62 | 0.1/0.8 | 18 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 230, either 4 |
| blueshell | hosted-ubuntu 212.6, hosted-ubuntu-arm 20.1 | 244 | 40 | 0.1/1.0 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 54, either 178 |
| tuna-remote | hosted-ubuntu 167.9 | 184 | 47 | 0.1/0.8 | 0 | 82/18/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 122, either 45 |
| docs | hosted-ubuntu 83.8, hosted-macos 10.3 | 176 | 215 | 0.1/0.9 | 7 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 45, either 45 |
| tacklebox | hosted-ubuntu 138.6, hosted-ubuntu-arm 0.6, hosted-macos 0.4 | 152 | 48 | 0.1/0.4 | 20 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 99, either 40 |
| bluefin-cli | hosted-ubuntu 68.7, hosted-windows 20.5, hosted-macos 6.3 | 134 | 110 | 0.1/0.8 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 89, either 6 |
| tuta-unofficial-sdk | hosted-ubuntu 117.0 | 121 | 17 | 0.1/0.6 | 0 | 100/0/0 | 18 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 115, either 1 |
| proton-unofficial-sdk | hosted-ubuntu 35.4, hosted-ubuntu-arm 16.6 | 88 | 37 | 0.5/2.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 52 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| gnome-extensions-store | hosted-ubuntu 63.7, hosted-ubuntu-arm 4.2 | 78 | 39 | 0.1/0.5 | 0 | 98/2/0 | 3 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 44, either 23 |
| tuna-system | hosted-ubuntu 59.3, hosted-ubuntu-arm 5.6 | 73 | 58 | 0.1/0.3 | 0 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 64, either 0 |
| mandelbrot | hosted-ubuntu 62.0 | 65 | 9 | 0.1/0.7 | 11 | 94/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 50, either 11 |
| Tavern | hosted-ubuntu 51.7 | 59 | 56 | 0.1/0.2 | 9 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 41, either 10 |
| quickcast | hosted-ubuntu 38.4 | 45 | 22 | 0.1/0.9 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 38 |
| .github | hosted-ubuntu 13.1 | 44 | 95 | 0.1/0.9 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 13 |
| bst-ci | hosted-ubuntu 38.1 | 43 | 26 | 0.1/0.5 | 15 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 36, either 1 |
| homebrew-tap | hosted-ubuntu 20.6 | 25 | 26 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 18, either 1 |
| ccleft | hosted-ubuntu 7.6 | 15 | 12 | 0.2/1.2 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 7 |
