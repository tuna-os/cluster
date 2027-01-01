# Cluster report

Generated 2027-01-01T08:37:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-31T08:52:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 43 | 0.1 | 0.1 | 1.6 |
| last 24 h | 783 | 0.1 | 0.1 | 2.7 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-31T08:52:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 5 | 0.0/0.0/0.0 | 38 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 19 | 0.0/3.3/4.0 | 290 | 0.0/0.0/4.0 |
| tuna-os/installer | 0 | 0 | - | 77 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 7 | 0.0/0.0/0.0 | 138 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 1 | 0.0/0.0/0.0 | 53 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 285 | 95 | 5 | 0 | 4 | 0.1/0.1 |
| tuna-os/tunaOS | 137 | 100 | 0 | 0 | 1 | 0.1/0.1 |
| tuna-os/installer | 77 | 96 | 4 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 53 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 38 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 3.3 (14%) | 13% | 22% (90 min) | 62.6 | 8.8 (14%) | 4.2 (7%) |
| karnataka | 28.0 | 7.1 (25%) | 17% | 24% (90 min) | 111.0 | 30.5 (27%) | 63.4 (57%) |

CPU requests by namespace (cores): bihar: `hive-lite` 2.2, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `tuna-ci` 4.0, `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 5 | 24 | 21 |
| hive-lite/hive-lite | requests.cpu | 2250m | 8 | 28 |
| hive-lite/hive-lite | requests.memory | 4.2 GiB | 16.0 GiB | 27 |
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
| default-tenant/konflux-zot-data | karnataka | 708.4 | 915.8 | 77 | 18 |
| tuna-ci/tuna-iso-gpu-runner-6dcqj-containers-root | karnataka | 708.6 | 915.8 | 77 | 18 |
| tuna-ci/tuna-iso-gpu-runner-6dcqj-containers-runner | karnataka | 708.6 | 915.8 | 77 | 18 |
| tuna-ci/tuna-iso-gpu-runner-6dcqj-work | karnataka | 708.6 | 915.8 | 77 | 18 |
| build-cache/sccache | bihar | 1050.3 | 1903.7 | 55 | 0 |
| registry-cache/zot-build-cache | bihar | 1050.3 | 1903.7 | 55 | 0 |
| registry-cache/zot-data | bihar | 1050.3 | 1903.7 | 55 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 391.8 | 1861.9 | 21 | 1 |
| hive-lite/reef-data-bihar | bihar | 391.8 | 1861.9 | 21 | 1 |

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

karnataka, from `headroom.log` at 2027-01-01T08:29:19Z.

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
| mem_available_gib | 40.8 |
| node_bihar | cpu 29%, mem 6% |
| node_karnataka | cpu 70%, mem 62% |
| psi_io_some_avg10 | 18.93 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 63 |
| var_free_gib | 238 |
| warnings | swap>=80%, /tmp>=60% |

## PaC cache pruner

Each node's newest `pac-cache-pruner` pod and the summary lines of its log.

`karnataka`: pod created 2027-01-01T08:17:00Z, phase Succeeded, pruner: Completed.

```text
tuna-desktop-cache: 2705480 KiB used, cap 20 GiB, max age 7 d
tuna-desktop-cache: 2705480 KiB after age prune
gtk-office-suite-cache: 20970344 KiB used, cap 20 GiB, max age 7 d
gtk-office-suite-cache: 20970344 KiB after age prune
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

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2027-01-01T08:01:02Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tunaOS | hosted-ubuntu 30320.6, self:runs-on=51796566060/runner=kvm-amd64 6074.5, hosted-ubuntu-arm 1835.4 | 69327 | 5079 | 0.1/1.2 | 7 | 87/3/0 | 0 | 1008 | 111.8/3.9 | 1.0 | 0.1/0.1 | 0.3/0.4 | 99/0/0/1 | 1020 | GitHub | job-min/d PaC 161, GitHub 31909, either 7858 |
| tuna-desktop | hosted-ubuntu 40101.3, self:tuna-iso-gpu 11.8, self:tuna-ci-24.04 1.1 | 41189 | 5553 | 0.1/1.7 | 13 | 83/15/0 | 0 | - | -/- | - | -/- | -/- | - | 200 | GitHub | job-min/d PaC 108, GitHub 38583, either 1421 |
| installer | hosted-ubuntu 21579.9, hosted-ubuntu-arm 658.5, self:tuna-iso-gpu 1.7 | 35776 | 9466 | 0.1/10.8 | 12 | 97/2/0 | 0 | 264 | 0.6/0.6 | 0.0 | 0.1/0.1 | 0.2/0.2 | 98/1/0/0 | 100 | split | job-min/d PaC 1350, GitHub 6014, either 14874 |
| gtk-office-suite | hosted-ubuntu 14445.3, hosted-ubuntu-arm 239.6 | 15404 | 3014 | 0.0/0.4 | 0 | 90/3/0 | 0 | 1438 | 809.2/401.8 | 5.1 | 0.1/0.1 | 0.6/3.8 | 95/5/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 8923, either 5761 |
| escape-hatch | hosted-ubuntu 6569.5, hosted-windows 909.8, hosted-macos 647.1 | 11485 | 2384 | 0.1/3.9 | 6 | 93/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 18, GitHub 7569, either 868 |
| ohio | hosted-ubuntu 4857.6, hosted-ubuntu-arm 716.6 | 5874 | 678 | 0.1/0.6 | 0 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 5187, either 386 |
| compass | hosted-ubuntu 3943.1, hosted-ubuntu-arm 199.5 | 4756 | 899 | 0.1/2.2 | 0 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 516, either 3626 |
| tunaos-packages | hosted-ubuntu 2322.9, hosted-ubuntu-arm 1235.0, self:runs-on=52440329886/runner=chain-amd64 135.1 | 4594 | 1143 | 0.1/0.7 | 3 | 94/4/0 | 0 | 235 | 1.1/1.0 | 0.0 | 0.1/0.1 | 0.2/0.4 | 99/1/0/0 | 10 | split | job-min/d PaC 2, GitHub 1201, either 2728 |
| [private] | hosted-ubuntu 2793.4, hosted-macos 11.5, hosted-ubuntu-arm 10.2 | 2955 | 608 | 0.1/0.4 | 30 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 5, GitHub 2796, either 13 |
| spindle | hosted-ubuntu 1710.9, hosted-ubuntu-arm 0.7 | 2034 | 523 | 0.1/0.8 | 14 | 91/2/0 | 0 | - | -/- | - | -/- | -/- | - | 250 | split | job-min/d PaC 124, GitHub 8, either 1578 |
| fisherman | hosted-ubuntu 1428.1, hosted-ubuntu-arm 20.8 | 1768 | 277 | 0.1/3.9 | 14 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1418, either 30 |
| tromso | hosted-ubuntu 1406.7, hosted-ubuntu-arm 109.0, self:runs-on=52558417555/runner=bst-amd64 12.3 | 1665 | 154 | 0.1/1.0 | 29 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1558, either 21 |
| hive-lite | hosted-ubuntu 891.4 | 917 | 129 | 0.1/0.7 | 32 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 891 |
| bootables | hosted-ubuntu 740.7 | 850 | 88 | 0.1/6.7 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 148, either 592 |
| bootc-vdi | hosted-ubuntu 658.3, hosted-ubuntu-arm 2.1 | 683 | 57 | 0.1/0.9 | 0 | 62/25/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 656, either 4 |
| athens | hosted-ubuntu 527.1 | 548 | 80 | 0.1/0.3 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 527, either 0 |
| tuna-auth | hosted-ubuntu 387.6 | 428 | 109 | 0.1/1.1 | 10 | 92/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 78, either 308 |
| remora | hosted-ubuntu 319.6 | 377 | 103 | 0.1/1.3 | 14 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 312, either 7 |
| tuta-unofficial-sdk | hosted-ubuntu 308.0 | 312 | 31 | 0.1/0.2 | 0 | 100/0/0 | 17 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 306, either 1 |
| tacklebox | hosted-ubuntu 238.7, hosted-ubuntu-arm 0.7, hosted-macos 0.1 | 262 | 70 | 0.1/1.1 | 23 | 92/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 199, either 39 |
| docs | hosted-ubuntu 91.0, hosted-macos 4.8 | 209 | 230 | 0.1/1.3 | 7 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 3, GitHub 43, either 49 |
| ci | hosted-ubuntu 141.3, self:runs-on=51900817509/runner=konflux-amd64 20.0, self:runs-on=51924081270/runner=konflux-amd64 8.6 | 198 | 26 | 0.1/0.3 | 0 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 60, either 133 |
| iso-builder | hosted-ubuntu 112.2, self:tuna-iso-gpu 41.2, hosted-windows 9.4 | 198 | 65 | 0.1/0.8 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 161, either 4 |
| brussels | hosted-ubuntu 93.1, self:runs-on=52416711297/runner=bst-amd64/image=ubuntu26-full-x64 3.7, self:runs-on=53042865838/runner=bst-amd64/image=ubuntu26-full-x64 3.6 | 176 | 61 | 0.1/4.0 | 17 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 108, either 10 |
| bluefin-cli | hosted-ubuntu 92.4, hosted-windows 25.4, hosted-macos 8.9 | 176 | 138 | 0.1/0.8 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 118, either 8 |
| bst-image-template | hosted-ubuntu 166.4 | 175 | 39 | 0.1/0.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 165, either 0 |
| blueshell | hosted-ubuntu 127.1, hosted-ubuntu-arm 16.5 | 153 | 30 | 0.1/0.7 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 49, either 93 |
| mandelbrot | hosted-ubuntu 118.0 | 134 | 20 | 0.1/2.9 | 12 | 82/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 97, either 20 |
| tuna-remote | hosted-ubuntu 121.9 | 128 | 33 | 0.1/0.3 | 0 | 88/12/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 89, either 32 |
| tuna-system | hosted-ubuntu 87.8, hosted-ubuntu-arm 10.5 | 113 | 81 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 97, either 0 |
| tuna-mail | hosted-ubuntu 88.7 | 101 | 16 | 0.1/2.3 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 88 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| gnome-extensions-store | hosted-ubuntu 59.8, hosted-ubuntu-arm 4.4 | 74 | 42 | 0.1/0.3 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 37, either 26 |
| proton-unofficial-sdk | hosted-ubuntu 34.9, hosted-ubuntu-arm 18.2 | 68 | 35 | 0.2/0.9 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 53 |
| .github | hosted-ubuntu 14.7 | 60 | 105 | 0.1/1.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 14 |
| quickcast | hosted-ubuntu 38.0 | 46 | 22 | 0.1/1.0 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 37 |
| Tavern | hosted-ubuntu 28.2 | 43 | 35 | 0.1/1.4 | 10 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 21, either 6 |
| homebrew-tap | hosted-ubuntu 33.6 | 41 | 45 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 30, either 3 |
| bst-ci | hosted-ubuntu 37.0 | 39 | 24 | 0.0/0.1 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 35, either 1 |
| ccleft | hosted-ubuntu 15.9 | 24 | 26 | 0.1/0.8 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 15 |
