# Cluster report

Generated 2026-12-26T00:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

| finding | issue | section |
|---|---|---|
| ResourceQuota hive-lite/hive-lite at its ceiling (persistentvolumeclaims) | [tuna-os/cluster#145](https://github.com/tuna-os/cluster/issues/145) | [Quota](#quota) |
| Disk root on karnataka 71% full | [tuna-os/cluster#148](https://github.com/tuna-os/cluster/issues/148) | [Nodes](#nodes) |
| Disk tuna-ci-scratch on karnataka 71% full | [tuna-os/cluster#149](https://github.com/tuna-os/cluster/issues/149) | [Nodes](#nodes) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-25T00:09:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 22 | 0.1 | 0.1 | 0.1 |
| last 24 h | 564 | 0.1 | 0.1 | 2.7 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-25T01:00:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 2 | 0.0/0.0/0.0 | 16 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 6 | 0.0/0.0/0.0 | 173 | 0.0/0.0/0.6 |
| tuna-os/installer | 0 | 0 | - | 6 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 9 | 0.0/0.0/0.0 | 128 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 1 | 0.0/0.0/0.0 | 41 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 202 | 95 | 5 | 0 | 1 | 0.1/0.1 |
| tuna-os/tunaOS | 161 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 43 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 16 | 100 | 0 | 0 | 1 | 0.1/0.1 |
| tuna-os/installer | 6 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 4.2 (18%) | 9% | 15% (90 min) | 62.6 | 10.3 (17%) | 5.2 (8%) |
| karnataka | 28.0 | 11.2 (40%) | 53% | 31% (90 min) | 111.0 | 46.5 (42%) | 63.8 (58%) |

CPU requests by namespace (cores): bihar: `hive-lite` 3.8, `registry-cache` 0.3, `build-cache` 0.1, `(other namespaces)` 0.0; karnataka: `(other namespaces)` 5.6, `tuna-ci` 4.0, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | persistentvolumeclaims | 4 | 4 | 100 |
| hive-lite/hive-lite | pods | 8 | 24 | 33 |
| hive-lite/hive-lite | requests.cpu | 3750m | 8 | 47 |
| hive-lite/hive-lite | requests.memory | 7.2 GiB | 16.0 GiB | 45 |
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
| default-tenant/konflux-zot-data | karnataka | 652.9 | 915.8 | 71 | 15 |
| tuna-ci/tuna-iso-gpu-runner-4fhx4-containers-root | karnataka | 654.3 | 915.8 | 71 | 15 |
| tuna-ci/tuna-iso-gpu-runner-4fhx4-containers-runner | karnataka | 654.3 | 915.8 | 71 | 15 |
| tuna-ci/tuna-iso-gpu-runner-4fhx4-work | karnataka | 654.3 | 915.8 | 71 | 15 |
| build-cache/sccache | bihar | 817.5 | 1903.7 | 43 | 0 |
| registry-cache/zot-build-cache | bihar | 817.5 | 1903.7 | 43 | 0 |
| registry-cache/zot-data | bihar | 817.5 | 1903.7 | 43 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 381.1 | 1861.9 | 20 | 1 |
| hive-lite/reef-data-bihar | bihar | 381.1 | 1861.9 | 20 | 1 |

## Pods

None.

## Flux

12 Ready, 0 not Ready, 1 suspended (private-repository objects not counted).

## k3s restarts

k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.

| node | starts 24 h | last start | bad conditions |
|---|---|---|---|
| bihar | 0 | - | - |
| karnataka | 0 | - | - |

## Host

karnataka, from `headroom.log` at 2026-12-26T00:01:52Z.

| metric | value |
|---|---|
| mem_available_gib | 63.7 |
| node_bihar | cpu 35%, mem 11% |
| node_karnataka | cpu 23%, mem 40% |
| psi_io_some_avg10 | 0.06 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 54 |
| var_free_gib | 184 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-25T23:01:25Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 124837.7, self:tuna-ci-24.04 253.7, self:tuna-iso-gpu 3.6 | 143008 | 13996 | 0.1/5.1 | 4 | 83/11/0 | 0 | 394 | 13205.1/587.4 | 215.1 | 0.7/8.9 | 17.8/37.6 | 34/48/2/17 | 200 | GitHub | job-min/d PaC 0, GitHub 124014, either 1080 |
| tunaOS | hosted-ubuntu 50735.8, hosted-ubuntu-arm 1340.6, self:tuna-iso-gpu 617.7 | 86461 | 5507 | 0.2/13.6 | 4 | 94/5/0 | 0 | 1066 | 10919.1/974.6 | 65.7 | 0.2/4.2 | 0.5/13.3 | 85/7/3/5 | 1020 | GitHub | job-min/d PaC 469, GitHub 46461, either 6568 |
| gtk-office-suite | hosted-ubuntu 14105.8, hosted-ubuntu-arm 335.1 | 60755 | 2568 | 0.4/39.8 | 0 | 81/17/0 | 0 | 1207 | 9885.0/910.8 | 52.6 | 0.1/0.6 | 1.1/9.6 | 88/11/0/2 | 100 | GitHub | job-min/d PaC 0, GitHub 7697, either 6743 |
| installer | hosted-ubuntu 2860.8, hosted-ubuntu-arm 216.0, self:tuna-iso-gpu 0.0 | 41411 | 1758 | 1.4/54.1 | 31 | 99/1/0 | 1 | 391 | 667.8/153.0 | 11.0 | 2.0/14.8 | 4.1/31.7 | 61/4/5/30 | 100 | split | job-min/d PaC 245, GitHub 1422, either 1408 |
| tunaos-packages | hosted-ubuntu 6293.4, hosted-ubuntu-arm 4706.3, self:runs-on=50964551098/runner=chain-arm64 69.7 | 24305 | 3207 | 0.1/2.1 | 3 | 86/11/0 | 0 | 259 | 84.9/135.1 | 2.1 | 0.1/0.6 | 0.7/5.3 | 84/13/1/2 | 10 | split | job-min/d PaC 5, GitHub 1652, either 9548 |
| escape-hatch | hosted-ubuntu 10984.7, hosted-windows 2127.2, hosted-ubuntu-arm 636.4 | 17696 | 3663 | 0.1/8.7 | 3 | 86/5/0 | 1 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 13, GitHub 13374, either 824 |
| compass | hosted-ubuntu 3816.7, hosted-ubuntu-arm 142.5 | 11005 | 798 | 0.4/41.8 | 0 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 378, either 3580 |
| tromso | hosted-ubuntu 6587.5, hosted-ubuntu-arm 628.0 | 10721 | 278 | 0.5/25.1 | 30 | 86/12/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 7204, either 10 |
| .github | hosted-ubuntu 23.0 | 9358 | 185 | 63.5/98.6 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 23 |
| ohio | hosted-ubuntu 1358.3, hosted-ubuntu-arm 266.2 | 6666 | 416 | 0.1/3.9 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1455, either 169 |
| brussels | hosted-ubuntu 1681.6, hosted-ubuntu-arm 128.1, self:runs-on=51039172911/runner=bst-amd64 7.8 | 6411 | 312 | 1.3/35.4 | 32 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1737, either 80 |
| spindle | hosted-ubuntu 2489.2, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 6219 | 590 | 0.7/19.7 | 15 | 95/3/0 | 0 | 51 | 101.3/60.5 | 12.8 | 3.2/9.2 | 15.8/35.5 | 61/18/0/22 | 250 | split | job-min/d PaC 492, GitHub 19, either 1981 |
| docs | hosted-ubuntu 109.2, hosted-macos 4.0 | 5106 | 294 | 0.7/66.2 | 7 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 3, GitHub 53, either 56 |
| bootables | hosted-ubuntu 3427.3 | 4364 | 274 | 0.3/10.2 | 0 | 87/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 125, either 3302 |
| remora | hosted-ubuntu 323.0 | 3542 | 133 | 12.1/95.1 | 15 | 89/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 312, either 10 |
| iso-builder | hosted-ubuntu 134.5, hosted-windows 74.7, hosted-macos 25.0 | 2656 | 201 | 0.8/72.3 | 23 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 215, either 18 |
| [private] | hosted-ubuntu 1575.1, hosted-macos 30.3, hosted-ubuntu-arm 24.0 | 2567 | 605 | 0.2/3.6 | 25 | 93/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1408, either 221 |
| bluefin-cli | hosted-ubuntu 172.5, hosted-windows 42.3, hosted-macos 16.8 | 1824 | 254 | 0.5/12.6 | 38 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 218, either 12 |
| hive-lite | hosted-ubuntu 322.0, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1713 | 160 | 0.1/9.5 | 0 | 100/0/0 | 0 | 126 | 2897.8/17.4 | 147.6 | 0.2/7.5 | 5.4/26.3 | 64/13/2/21 | - | split | job-min/d PaC 0, GitHub 0, either 322 |
| blueshell | hosted-ubuntu 291.1, hosted-ubuntu-arm 33.6 | 1664 | 76 | 0.1/68.5 | 0 | 87/12/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 95, either 228 |
| tacklebox | hosted-ubuntu 327.7, hosted-macos 1.3, hosted-ubuntu-arm 1.1 | 1655 | 97 | 1.8/50.1 | 30 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 261, either 69 |
| quickcast | hosted-ubuntu 80.6 | 1619 | 33 | 34.2/81.3 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 80 |
| tuna-mail | hosted-ubuntu 878.2 | 1581 | 129 | 0.1/10.4 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 878 |
| bst-ci | hosted-ubuntu 73.7 | 1448 | 84 | 0.1/65.3 | 17 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 68, either 4 |
| homebrew-tap | hosted-ubuntu 53.4 | 1329 | 64 | 6.0/55.2 | 0 | 87/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 49, either 3 |
| bst-image-template | hosted-ubuntu 210.3 | 1043 | 65 | 0.1/52.0 | 0 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 209, either 0 |
| tuna-auth | hosted-ubuntu 324.8 | 913 | 228 | 0.1/3.8 | 16 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 47, either 274 |
| tuna-remote | hosted-ubuntu 492.3 | 868 | 155 | 0.2/10.1 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 453, either 38 |
| ccleft | hosted-ubuntu 25.3 | 830 | 44 | 0.1/75.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 25 |
| fisherman | hosted-ubuntu 334.6, hosted-ubuntu-arm 5.5 | 789 | 71 | 0.1/7.6 | 14 | 92/8/0 | 7 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 334, either 5 |
| tuta-unofficial-sdk | hosted-ubuntu 83.2 | 635 | 63 | 0.1/23.9 | 0 | 100/0/0 | 8 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 79, either 4 |
| tuna-system | hosted-ubuntu 66.8, hosted-ubuntu-arm 7.9 | 484 | 74 | 0.1/20.9 | 0 | 91/9/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 71, either 2 |
| branding | hosted-ubuntu 2.0 | 464 | 14 | 5.9/94.6 | 17 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 1 |
| flatpak-index | hosted-ubuntu 3.6 | 418 | 28 | 1.0/69.2 | 18 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 3 |
| athens | hosted-ubuntu 67.1 | 418 | 46 | 8.2/19.2 | 0 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 67, either 0 |
| ci | hosted-ubuntu 179.9, self:runs-on=51137026052/runner=konflux-amd64 34.3, self:runs-on=51434699741/runner=konflux-amd64 34.2 | 403 | 25 | 0.3/1.9 | 0 | 84/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 361, either 24 |
| proton-unofficial-sdk | hosted-ubuntu 29.7, hosted-ubuntu-arm 11.0 | 358 | 37 | 0.3/5.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 40 |
| Tavern | hosted-ubuntu 92.0 | 282 | 128 | 0.1/3.2 | 11 | 88/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 70, either 21 |
| scoop-bucket | hosted-ubuntu 2.6 | 192 | 15 | 2.2/55.0 | 0 | 79/21/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
| mandelbrot | hosted-ubuntu 72.9 | 150 | 13 | 1.2/13.3 | 12 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 59, either 13 |
