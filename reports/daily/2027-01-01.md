# Cluster report

Generated 2027-01-01T05:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-31T05:07:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 39 | 0.1 | 0.1 | 0.1 |
| last 24 h | 724 | 0.1 | 0.1 | 1.6 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-31T05:07:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 3 | 0.0/0.0/0.0 | 34 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 20 | 0.0/0.1/1.2 | 243 | 0.0/0.0/1.9 |
| tuna-os/installer | 0 | 3 | 0.0/0.0/0.0 | 103 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 4 | 0.0/0.0/0.0 | 127 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 1 | 0.0/0.0/0.0 | 51 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 240 | 94 | 6 | 0 | 6 | 0.1/0.1 |
| tuna-os/tunaOS | 126 | 100 | 0 | 0 | 2 | 0.1/0.1 |
| tuna-os/installer | 102 | 97 | 3 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 51 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 34 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 3.3 (14%) | 22% | 27% (90 min) | 62.6 | 8.8 (14%) | 6.8 (11%) |
| karnataka | 28.0 | 4.1 (15%) | 11% | 42% (90 min) | 111.0 | 16.5 (15%) | 57.2 (52%) |

CPU requests by namespace (cores): bihar: `hive-lite` 2.2, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `(other namespaces)` 1.5, `tuna-ci` 1.0, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1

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
| tuna-ci/runner-ceiling | requests.cpu | 1 | 28 | 4 |
| tuna-ci/runner-ceiling | requests.memory | 2.0 GiB | 82.0 GiB | 2 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 664.8 | 915.8 | 73 | 16 |
| tuna-ci/tuna-ci-24.04-runner-9cv9s-containers-root | karnataka | 664.7 | 915.8 | 73 | 16 |
| tuna-ci/tuna-ci-24.04-runner-9cv9s-containers-runner | karnataka | 664.7 | 915.8 | 73 | 16 |
| tuna-ci/tuna-ci-24.04-runner-9cv9s-work | karnataka | 664.7 | 915.8 | 73 | 16 |
| build-cache/sccache | bihar | 1048.4 | 1903.7 | 55 | 0 |
| registry-cache/zot-build-cache | bihar | 1048.4 | 1903.7 | 55 | 0 |
| registry-cache/zot-data | bihar | 1048.4 | 1903.7 | 55 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 353.0 | 1861.9 | 19 | 1 |
| hive-lite/reef-data-bihar | bihar | 353.0 | 1861.9 | 19 | 1 |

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

karnataka, from `headroom.log` at 2027-01-01T04:58:21Z.

| metric | value |
|---|---|
| disk_containerd_gib | 62.8 |
| disk_du_measured_at | 2027-01-01T00:23:58Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 0.0 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 174.4 |
| disk_other_2_gib | 170.1 |
| disk_other_3_gib | 142.6 |
| disk_other_4_gib | 106.8 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 659.7 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 728.4 |
| mem_available_gib | 49.0 |
| node_bihar | cpu 9%, mem 10% |
| node_karnataka | cpu 9%, mem 52% |
| psi_io_some_avg10 | 0.06 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8031 |
| tmp_used_pct | 62 |
| var_free_gib | 242 |
| warnings | swap>=80%, /tmp>=60% |

## PaC cache pruner

Each node's newest `pac-cache-pruner` pod and the summary lines of its log.

`karnataka`: pod created 2027-01-01T04:17:00Z, phase Succeeded, pruner: Completed.

```text
tuna-desktop-cache: 2705480 KiB used, cap 20 GiB, max age 7 d
tuna-desktop-cache: 2705480 KiB after age prune
gtk-office-suite-cache: 20977268 KiB used, cap 20 GiB, max age 7 d
gtk-office-suite-cache: 20977268 KiB after age prune
gtk-office-suite-cache: 20968204 KiB after cap prune
hive-lite-cache: 4 KiB used, cap 15 GiB, max age 7 d
hive-lite-cache: 4 KiB after age prune
total delete failures: 0
total unmet caps: 0
```

`bihar`: pod created 2027-01-01T04:47:00Z, phase Succeeded, pruner: Completed.

```text
gtk-office-suite-cache: 34749096 KiB used, cap 40 GiB, max age 7 d
gtk-office-suite-cache: 34748752 KiB after age prune
total delete failures: 0
total unmet caps: 0
```

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2027-01-01T04:01:53Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tunaOS | hosted-ubuntu 34828.0, self:runs-on=51796566060/runner=kvm-amd64 5497.4, hosted-ubuntu-arm 1922.9 | 69912 | 5389 | 0.1/1.3 | 7 | 91/3/0 | 0 | 991 | 106.3/3.9 | 1.0 | 0.1/0.1 | 0.3/0.3 | 99/1/0/1 | 1020 | GitHub | job-min/d PaC 156, GitHub 34913, either 7949 |
| tuna-desktop | hosted-ubuntu 40924.9, self:tuna-iso-gpu 12.5, self:tuna-ci-24.04 1.1 | 43504 | 5867 | 0.1/2.1 | 14 | 87/11/0 | 0 | - | -/- | - | -/- | -/- | - | 200 | GitHub | job-min/d PaC 105, GitHub 39227, either 1605 |
| installer | hosted-ubuntu 20798.1, hosted-ubuntu-arm 643.0, self:tuna-iso-gpu 1.7 | 34367 | 9174 | 0.1/10.7 | 29 | 97/2/0 | 0 | 261 | 0.6/0.4 | 0.0 | 0.1/0.1 | 0.2/0.2 | 98/1/0/0 | 100 | split | job-min/d PaC 1311, GitHub 5836, either 14294 |
| gtk-office-suite | hosted-ubuntu 14088.6, hosted-ubuntu-arm 197.7 | 15137 | 2829 | 0.0/0.5 | 0 | 90/2/0 | 0 | 1370 | 779.4/413.3 | 5.1 | 0.1/0.1 | 0.6/3.8 | 95/4/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 8470, either 5816 |
| escape-hatch | hosted-ubuntu 6959.9, hosted-windows 904.9, hosted-macos 627.9 | 11690 | 2299 | 0.1/3.7 | 6 | 93/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 18, GitHub 7924, either 864 |
| ohio | hosted-ubuntu 4824.3, hosted-ubuntu-arm 804.2 | 5861 | 684 | 0.1/0.6 | 0 | 92/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 5213, either 414 |
| compass | hosted-ubuntu 3960.1, hosted-ubuntu-arm 202.6 | 4718 | 912 | 0.0/2.2 | 0 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 520, either 3642 |
| tunaos-packages | hosted-ubuntu 1816.9, hosted-ubuntu-arm 901.1, self:runs-on=52440329886/runner=chain-amd64 135.1 | 3590 | 1023 | 0.1/0.7 | 3 | 94/4/0 | 0 | 243 | 1.2/1.0 | 0.0 | 0.1/0.1 | 0.2/0.4 | 99/1/0/0 | 10 | split | job-min/d PaC 2, GitHub 645, either 2444 |
| [private] | hosted-ubuntu 3016.0, hosted-macos 16.5, hosted-ubuntu-arm 15.3 | 3211 | 741 | 0.1/0.4 | 30 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 5, GitHub 3026, either 15 |
| spindle | hosted-ubuntu 1844.1, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1, hosted-ubuntu-arm 0.7 | 2022 | 531 | 0.1/0.9 | 14 | 95/1/0 | 0 | - | -/- | - | -/- | -/- | - | 250 | split | job-min/d PaC 121, GitHub 8, either 1715 |
| tromso | hosted-ubuntu 1427.2, hosted-ubuntu-arm 260.3, self:runs-on=52558417555/runner=bst-amd64 12.3 | 1831 | 160 | 0.1/1.4 | 27 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1588, either 160 |
| fisherman | hosted-ubuntu 1352.2, hosted-ubuntu-arm 19.7 | 1672 | 262 | 0.1/3.9 | 14 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1338, either 33 |
| hive-lite | hosted-ubuntu 931.7 | 958 | 136 | 0.1/0.7 | 32 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 931 |
| bootables | hosted-ubuntu 663.3 | 738 | 81 | 0.1/4.8 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 136, either 526 |
| bootc-vdi | hosted-ubuntu 658.3, hosted-ubuntu-arm 2.1 | 683 | 57 | 0.1/0.9 | 0 | 62/25/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 656, either 4 |
| athens | hosted-ubuntu 525.2 | 534 | 86 | 0.1/0.2 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 525, either 0 |
| tuna-auth | hosted-ubuntu 448.7 | 500 | 129 | 0.1/1.2 | 10 | 91/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 78, either 369 |
| remora | hosted-ubuntu 362.8 | 431 | 115 | 0.2/1.4 | 13 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 353, either 8 |
| tuta-unofficial-sdk | hosted-ubuntu 294.2 | 301 | 32 | 0.1/0.4 | 0 | 100/0/0 | 15 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 292, either 2 |
| tacklebox | hosted-ubuntu 227.6, hosted-ubuntu-arm 0.7, hosted-macos 0.0 | 242 | 69 | 0.1/0.6 | 24 | 93/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 187, either 40 |
| bst-image-template | hosted-ubuntu 227.3 | 238 | 45 | 0.1/0.7 | 0 | 99/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 226, either 0 |
| brussels | hosted-ubuntu 83.9, hosted-ubuntu-arm 69.6, self:runs-on=52416711297/runner=bst-amd64/image=ubuntu26-full-x64 3.7 | 230 | 72 | 0.2/2.4 | 20 | 94/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 173, either 3; BuildStream base rebuild suspected: WRONG |
| docs | hosted-ubuntu 92.5, hosted-macos 4.8 | 210 | 231 | 0.1/1.1 | 7 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 3, GitHub 43, either 51 |
| ci | hosted-ubuntu 141.4, self:runs-on=51900817509/runner=konflux-amd64 20.0, self:runs-on=51924081270/runner=konflux-amd64 8.6 | 198 | 27 | 0.1/0.3 | 0 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 60, either 133 |
| bluefin-cli | hosted-ubuntu 90.5, hosted-windows 24.9, hosted-macos 8.7 | 172 | 135 | 0.1/0.8 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 115, either 8 |
| tuna-remote | hosted-ubuntu 151.1 | 163 | 40 | 0.1/0.7 | 0 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 112, either 38 |
| iso-builder | hosted-ubuntu 82.0, self:tuna-iso-gpu 29.9, hosted-windows 6.8 | 144 | 48 | 0.1/0.7 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 117, either 3 |
| blueshell | hosted-ubuntu 117.3, hosted-ubuntu-arm 13.6 | 137 | 27 | 0.1/0.4 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 41, either 89 |
| tuna-mail | hosted-ubuntu 112.1 | 129 | 19 | 0.2/2.6 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 112 |
| mandelbrot | hosted-ubuntu 111.2 | 125 | 18 | 0.1/2.7 | 13 | 81/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 92, either 19 |
| tuna-system | hosted-ubuntu 86.1, hosted-ubuntu-arm 10.3 | 111 | 79 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 95, either 0 |
| gnome-extensions-store | hosted-ubuntu 80.3, hosted-ubuntu-arm 5.2 | 101 | 49 | 0.1/0.9 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 55, either 29 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| proton-unofficial-sdk | hosted-ubuntu 35.4, hosted-ubuntu-arm 18.5 | 70 | 36 | 0.3/0.9 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 53 |
| .github | hosted-ubuntu 13.9 | 56 | 99 | 0.1/1.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 13 |
| Tavern | hosted-ubuntu 28.2 | 43 | 35 | 0.1/1.4 | 10 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 21, either 6 |
| quickcast | hosted-ubuntu 33.7 | 39 | 19 | 0.1/0.7 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 33 |
| bst-ci | hosted-ubuntu 37.0 | 39 | 24 | 0.0/0.1 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 35, either 1 |
| homebrew-tap | hosted-ubuntu 31.0 | 38 | 41 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 27, either 3 |
| ccleft | hosted-ubuntu 12.5 | 19 | 20 | 0.1/0.8 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
