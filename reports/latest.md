# Cluster report

Generated 2027-01-01T08:07:06Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 80% full | [tuna-os/cluster#337](https://github.com/tuna-os/cluster/issues/337) | [Nodes](#nodes) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-31T08:15:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 42 | 0.1 | 0.1 | 0.1 |
| last 24 h | 766 | 0.1 | 0.1 | 2.7 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-31T08:07:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 33 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 24 | 0.0/3.3/4.0 | 282 | 0.0/0.0/4.0 |
| tuna-os/installer | 0 | 0 | - | 83 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 8 | 0.0/0.0/0.0 | 136 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 0 | - | 52 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 277 | 95 | 5 | 0 | 4 | 0.1/0.1 |
| tuna-os/tunaOS | 135 | 100 | 0 | 0 | 1 | 0.1/0.1 |
| tuna-os/installer | 82 | 96 | 4 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 52 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 33 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 2.8 (12%) | 11% | 24% (90 min) | 62.6 | 7.8 (13%) | 9.2 (15%) |
| karnataka | 28.0 | 13.1 (47%) | 42% | 26% (90 min) | 111.0 | 42.5 (38%) | 70.0 (63%) |

CPU requests by namespace (cores): bihar: `hive-lite` 1.8, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `tuna-ci` 10.0, `(other namespaces)` 1.5, `default-tenant` 0.4, `flux-system` 0.4, `arc-systems` 0.2, `konflux-operator` 0.1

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
| tuna-ci/runner-ceiling | pods | 7 | 14 | 50 |
| tuna-ci/runner-ceiling | requests.cpu | 10 | 28 | 36 |
| tuna-ci/runner-ceiling | requests.memory | 28.0 GiB | 82.0 GiB | 34 |

## PVCs

Highest use first; top 15 of 27.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| tuna-ci/tuna-ci-24.04-runner-rrz27-containers-root | karnataka | 734.4 | 915.8 | 80 | 18 |
| tuna-ci/tuna-ci-24.04-runner-rrz27-containers-runner | karnataka | 734.4 | 915.8 | 80 | 18 |
| tuna-ci/tuna-ci-24.04-runner-rrz27-work | karnataka | 734.4 | 915.8 | 80 | 18 |
| tuna-ci/tuna-ci-24.04-runner-xxp5g-containers-root | karnataka | 731.4 | 915.8 | 80 | 18 |
| tuna-ci/tuna-ci-24.04-runner-xxp5g-containers-runner | karnataka | 731.4 | 915.8 | 80 | 18 |
| tuna-ci/tuna-ci-24.04-runner-xxp5g-work | karnataka | 731.4 | 915.8 | 80 | 18 |
| default-tenant/konflux-zot-data | karnataka | 725.9 | 915.8 | 79 | 18 |
| tuna-ci/tuna-ci-24.04-runner-8kt2n-containers-root | karnataka | 726.5 | 915.8 | 79 | 18 |
| tuna-ci/tuna-ci-24.04-runner-8kt2n-containers-runner | karnataka | 726.5 | 915.8 | 79 | 18 |
| tuna-ci/tuna-ci-24.04-runner-8kt2n-work | karnataka | 726.5 | 915.8 | 79 | 18 |
| tuna-ci/tuna-ci-24.04-runner-f655f-containers-root | karnataka | 727.0 | 915.8 | 79 | 18 |
| tuna-ci/tuna-ci-24.04-runner-f655f-containers-runner | karnataka | 727.0 | 915.8 | 79 | 18 |
| tuna-ci/tuna-ci-24.04-runner-f655f-work | karnataka | 727.0 | 915.8 | 79 | 18 |
| tuna-ci/tuna-ci-24.04-runner-pbrj6-containers-root | karnataka | 725.1 | 915.8 | 79 | 18 |
| tuna-ci/tuna-ci-24.04-runner-pbrj6-containers-runner | karnataka | 725.1 | 915.8 | 79 | 18 |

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

karnataka, from `headroom.log` at 2027-01-01T07:59:16Z.

| metric | value |
|---|---|
| disk_containerd_gib | 63.6 |
| disk_du_measured_at | 2027-01-01T06:23:20Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 0.0 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 174.4 |
| disk_other_2_gib | 170.1 |
| disk_other_3_gib | 95.4 |
| disk_other_4_gib | 92.4 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 604.8 |
| disk_pool_gib | 19.2 |
| disk_used_gib | 693.5 |
| mem_available_gib | 42.1 |
| node_bihar | cpu 47%, mem 13% |
| node_karnataka | cpu 32%, mem 58% |
| psi_io_some_avg10 | 1.29 |
| psi_mem_some_avg10 | 0.03 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 63 |
| var_free_gib | 238 |
| warnings | swap>=80%, /tmp>=60% |

## PaC cache pruner

Each node's newest `pac-cache-pruner` pod and the summary lines of its log.

`karnataka`: pod created 2027-01-01T07:17:00Z, phase Succeeded, pruner: Completed.

```text
tuna-desktop-cache: 2705480 KiB used, cap 20 GiB, max age 7 d
tuna-desktop-cache: 2705480 KiB after age prune
gtk-office-suite-cache: 23318860 KiB used, cap 20 GiB, max age 7 d
gtk-office-suite-cache: 23318860 KiB after age prune
gtk-office-suite-cache: 20968876 KiB after cap prune
hive-lite-cache: 4 KiB used, cap 15 GiB, max age 7 d
hive-lite-cache: 4 KiB after age prune
total delete failures: 0
total unmet caps: 0
```

`bihar`: pod created 2027-01-01T07:47:00Z, phase Succeeded, pruner: Completed.

```text
gtk-office-suite-cache: 34167912 KiB used, cap 40 GiB, max age 7 d
gtk-office-suite-cache: 34167912 KiB after age prune
total delete failures: 0
total unmet caps: 0
```

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2027-01-01T07:00:32Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tunaOS | hosted-ubuntu 29996.2, self:runs-on=51796566060/runner=kvm-amd64 5983.4, hosted-ubuntu-arm 1841.7 | 68557 | 4961 | 0.1/1.2 | 7 | 90/3/0 | 0 | 1005 | 110.5/3.9 | 1.0 | 0.1/0.1 | 0.3/0.4 | 99/0/0/1 | 1020 | GitHub | job-min/d PaC 156, GitHub 31513, either 7825 |
| tuna-desktop | hosted-ubuntu 42306.6, self:tuna-iso-gpu 11.8, self:tuna-ci-24.04 1.1 | 44381 | 6050 | 0.1/2.1 | 13 | 83/16/0 | 0 | - | -/- | - | -/- | -/- | - | 200 | GitHub | job-min/d PaC 108, GitHub 40725, either 1485 |
| installer | hosted-ubuntu 21556.5, hosted-ubuntu-arm 653.7, self:tuna-iso-gpu 1.7 | 35739 | 9455 | 0.1/10.8 | 12 | 97/2/0 | 0 | 264 | 0.6/0.6 | 0.0 | 0.1/0.1 | 0.2/0.2 | 98/1/0/0 | 100 | split | job-min/d PaC 1349, GitHub 6013, either 14848 |
| gtk-office-suite | hosted-ubuntu 13783.6, hosted-ubuntu-arm 256.0 | 14904 | 2982 | 0.0/0.5 | 0 | 91/2/0 | 0 | 1402 | 777.7/374.7 | 5.0 | 0.1/0.1 | 0.6/3.8 | 95/4/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 8812, either 5227 |
| escape-hatch | hosted-ubuntu 6904.7, hosted-windows 904.3, hosted-macos 764.5 | 11908 | 2452 | 0.1/3.7 | 6 | 93/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 18, GitHub 8022, either 857 |
| ohio | hosted-ubuntu 4814.3, hosted-ubuntu-arm 763.9 | 5825 | 656 | 0.1/0.5 | 0 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 5185, either 392 |
| tunaos-packages | hosted-ubuntu 2596.7, hosted-ubuntu-arm 1544.2, self:runs-on=52440329886/runner=chain-amd64 135.1 | 5205 | 1197 | 0.1/0.8 | 3 | 94/4/0 | 0 | 236 | 1.2/1.0 | 0.0 | 0.1/0.1 | 0.2/0.4 | 99/1/0/0 | 10 | split | job-min/d PaC 2, GitHub 1298, either 3214 |
| compass | hosted-ubuntu 3977.0, hosted-ubuntu-arm 200.1 | 4734 | 906 | 0.1/2.1 | 0 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 523, either 3653 |
| [private] | hosted-ubuntu 2645.9, hosted-macos 11.8, hosted-ubuntu-arm 10.4 | 2812 | 624 | 0.1/0.4 | 32 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 5, GitHub 2648, either 14 |
| spindle | hosted-ubuntu 1710.9, hosted-ubuntu-arm 0.7 | 2034 | 523 | 0.1/0.8 | 14 | 91/2/0 | 0 | - | -/- | - | -/- | -/- | - | 250 | split | job-min/d PaC 124, GitHub 8, either 1578 |
| tromso | hosted-ubuntu 1576.2, hosted-ubuntu-arm 239.3, self:runs-on=52558417555/runner=bst-amd64 11.3 | 1951 | 175 | 0.1/1.0 | 30 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1855, either 19 |
| fisherman | hosted-ubuntu 1398.1, hosted-ubuntu-arm 20.3 | 1731 | 272 | 0.1/3.9 | 14 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1384, either 34 |
| hive-lite | hosted-ubuntu 890.3 | 917 | 131 | 0.1/0.7 | 32 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 890 |
| bootables | hosted-ubuntu 686.5 | 782 | 85 | 0.1/6.3 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 136, either 549 |
| bootc-vdi | hosted-ubuntu 658.3, hosted-ubuntu-arm 2.1 | 683 | 57 | 0.1/0.9 | 0 | 62/25/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 656, either 4 |
| athens | hosted-ubuntu 521.5 | 540 | 77 | 0.1/0.2 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 521, either 0 |
| tuna-auth | hosted-ubuntu 409.0 | 453 | 114 | 0.1/1.2 | 10 | 92/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 78, either 329 |
| remora | hosted-ubuntu 324.2 | 382 | 104 | 0.2/1.3 | 14 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 316, either 7 |
| tuta-unofficial-sdk | hosted-ubuntu 300.4 | 305 | 32 | 0.1/0.3 | 0 | 100/0/0 | 16 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 298, either 1 |
| tacklebox | hosted-ubuntu 233.4, hosted-ubuntu-arm 0.7, hosted-macos 0.0 | 255 | 68 | 0.1/1.0 | 23 | 92/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 194, either 39 |
| docs | hosted-ubuntu 90.9, hosted-macos 4.8 | 208 | 230 | 0.1/1.3 | 7 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 3, GitHub 43, either 49 |
| brussels | hosted-ubuntu 89.7, hosted-ubuntu-arm 31.8, self:runs-on=52416711297/runner=bst-amd64/image=ubuntu26-full-x64 3.7 | 203 | 62 | 0.1/3.3 | 17 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 137, either 8; BuildStream base rebuild suspected: WRONG |
| ci | hosted-ubuntu 141.3, self:runs-on=51900817509/runner=konflux-amd64 20.0, self:runs-on=51924081270/runner=konflux-amd64 8.6 | 198 | 26 | 0.1/0.3 | 0 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 60, either 133 |
| bst-image-template | hosted-ubuntu 167.8 | 176 | 39 | 0.1/0.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 166, either 0 |
| bluefin-cli | hosted-ubuntu 92.4, hosted-windows 25.4, hosted-macos 8.9 | 176 | 138 | 0.1/0.8 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 118, either 8 |
| iso-builder | hosted-ubuntu 99.2, self:tuna-iso-gpu 36.3, hosted-windows 8.3 | 173 | 57 | 0.1/0.7 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 142, either 4 |
| blueshell | hosted-ubuntu 127.1, hosted-ubuntu-arm 16.5 | 153 | 30 | 0.1/0.7 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 49, either 93 |
| tuna-remote | hosted-ubuntu 121.9 | 128 | 33 | 0.1/0.3 | 0 | 88/12/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 89, either 32 |
| mandelbrot | hosted-ubuntu 111.2 | 125 | 18 | 0.1/2.7 | 13 | 81/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 92, either 19 |
| tuna-system | hosted-ubuntu 87.8, hosted-ubuntu-arm 10.5 | 113 | 81 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 97, either 0 |
| tuna-mail | hosted-ubuntu 88.7 | 101 | 16 | 0.1/2.2 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 88 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| gnome-extensions-store | hosted-ubuntu 59.8, hosted-ubuntu-arm 4.4 | 74 | 42 | 0.1/0.3 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 37, either 26 |
| proton-unofficial-sdk | hosted-ubuntu 33.2, hosted-ubuntu-arm 17.3 | 65 | 33 | 0.2/0.9 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 50 |
| .github | hosted-ubuntu 14.2 | 57 | 101 | 0.1/1.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 14 |
| Tavern | hosted-ubuntu 28.2 | 43 | 35 | 0.1/1.4 | 10 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 21, either 6 |
| quickcast | hosted-ubuntu 33.7 | 39 | 19 | 0.1/0.7 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 33 |
| bst-ci | hosted-ubuntu 37.0 | 39 | 24 | 0.0/0.1 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 35, either 1 |
| homebrew-tap | hosted-ubuntu 31.0 | 38 | 41 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 27, either 3 |
| ccleft | hosted-ubuntu 12.5 | 19 | 20 | 0.1/0.8 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
