# Cluster report

Generated 2026-12-31T23:37:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

Collectors that failed this run (their sections may be missing): `cache` (RuntimeError: host data has no cache_tuna_desktop_gib, cache_gtk_office_suite_g…)

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 83% full | [tuna-os/cluster#325](https://github.com/tuna-os/cluster/issues/325) | [Nodes](#nodes) |
| /var on karnataka has 8 GiB free | [tuna-os/cluster#313](https://github.com/tuna-os/cluster/issues/313) | [Host](#host) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-30T23:39:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 42 | 0.1 | 0.1 | 0.1 |
| last 24 h | 597 | 0.1 | 0.1 | 1.6 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-30T23:39:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 35 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 20 | 0.0/0.3/1.0 | 153 | 0.0/0.0/1.4 |
| tuna-os/installer | 0 | 1 | 0.0/0.0/0.0 | 120 | 0.0/0.0/0.1 |
| tuna-os/tunaOS | 0 | 4 | 0.0/0.0/0.0 | 122 | 0.0/0.0/0.1 |
| tuna-os/tunaos-packages | 0 | 2 | 0.0/0.0/0.0 | 47 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 149 | 97 | 3 | 0 | 5 | 0.1/0.1 |
| tuna-os/tunaOS | 122 | 99 | 1 | 0 | 2 | 0.1/0.1 |
| tuna-os/installer | 119 | 99 | 1 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 47 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 35 | 91 | 9 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 2.3 (10%) | 3% | 3% (90 min) | 62.6 | 6.8 (11%) | 10.5 (17%) |
| karnataka | 28.0 | 7.1 (25%) | 21% | 55% (90 min) | 111.0 | 30.5 (27%) | 61.6 (55%) |

CPU requests by namespace (cores): bihar: `hive-lite` 1.2, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `tuna-ci` 4.0, `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 3 | 24 | 12 |
| hive-lite/hive-lite | requests.cpu | 1250m | 8 | 16 |
| hive-lite/hive-lite | requests.memory | 2.2 GiB | 16.0 GiB | 14 |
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
| default-tenant/konflux-zot-data | karnataka | 760.7 | 915.8 | 83 | 17 |
| tuna-ci/tuna-iso-gpu-runner-bhxtd-containers-root | karnataka | 760.7 | 915.8 | 83 | 17 |
| tuna-ci/tuna-iso-gpu-runner-bhxtd-containers-runner | karnataka | 760.7 | 915.8 | 83 | 17 |
| tuna-ci/tuna-iso-gpu-runner-bhxtd-work | karnataka | 760.7 | 915.8 | 83 | 17 |
| build-cache/sccache | bihar | 1048.8 | 1903.7 | 55 | 0 |
| registry-cache/zot-build-cache | bihar | 1048.8 | 1903.7 | 55 | 0 |
| registry-cache/zot-data | bihar | 1048.8 | 1903.7 | 55 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 332.0 | 1861.9 | 18 | 1 |
| hive-lite/reef-data-bihar | bihar | 332.0 | 1861.9 | 18 | 1 |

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

karnataka, from `headroom.log` at 2026-12-31T23:31:01Z.

| metric | value |
|---|---|
| disk_containerd_gib | 63.2 |
| disk_du_measured_at | 2026-12-31T18:23:52Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 0.0 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 174.4 |
| disk_other_2_gib | 170.1 |
| disk_other_3_gib | 96.7 |
| disk_other_4_gib | 72.0 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 570.5 |
| disk_pool_gib | 69.6 |
| disk_used_gib | 709.3 |
| mem_available_gib | 46.9 |
| node_bihar | cpu 11%, mem 17% |
| node_karnataka | cpu 22%, mem 54% |
| psi_io_some_avg10 | 18.87 |
| psi_mem_some_avg10 | 0.50 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 59 |
| var_free_gib | 8 |
| warnings | swap>=80%, /var<80G |

## PaC cache pruner

Each node's newest `pac-cache-pruner` pod and the summary lines of its log.

`karnataka`: pod created 2026-12-31T23:17:00Z, phase Succeeded, pruner: Completed.

```text
tuna-desktop-cache: 2705480 KiB used, cap 20 GiB, max age 7 d
tuna-desktop-cache: 2705480 KiB after age prune
gtk-office-suite-cache: in use by gtk-office-suite-test-ztf4x-test-pod, skipped
hive-lite-cache: 4 KiB used, cap 15 GiB, max age 7 d
hive-lite-cache: 4 KiB after age prune
total delete failures: 0
total unmet caps: 0
```

`bihar`: pod created 2026-12-31T22:47:00Z, phase Succeeded, pruner: Completed.

```text
gtk-office-suite-cache: in use by gtk-office-suite-mandelbrot-mt6gf-mandelbrot-pod, skipped
total delete failures: 0
total unmet caps: 0
```

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-31T23:01:03Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 55230.6, self:tuna-iso-gpu 13.6, self:tuna-ci-24.04 1.1 | 58319 | 7803 | 0.1/1.3 | 10 | 90/9/0 | 0 | - | -/- | - | -/- | -/- | - | 200 | GitHub | job-min/d PaC 111, GitHub 53593, either 1541 |
| tunaOS | hosted-ubuntu 28357.9, hosted-ubuntu-arm 1941.9, self:runs-on=51686708171/runner=kvm-amd64 1269.4 | 34803 | 4873 | 0.1/1.1 | 7 | 91/2/0 | 0 | 981 | 99.6/3.8 | 0.9 | 0.1/0.1 | 0.3/0.3 | 99/1/0/1 | 1020 | GitHub | job-min/d PaC 157, GitHub 24117, either 7977 |
| installer | hosted-ubuntu 19827.7, hosted-ubuntu-arm 623.7, self:tuna-iso-gpu 1.7 | 32661 | 8797 | 0.1/10.2 | 29 | 97/2/0 | 0 | 249 | 0.6/0.3 | 0.0 | 0.1/0.1 | 0.2/0.2 | 99/0/0/0 | 100 | split | job-min/d PaC 1258, GitHub 5595, either 13599 |
| gtk-office-suite | hosted-ubuntu 13076.5, hosted-ubuntu-arm 164.2 | 13858 | 2655 | 0.0/0.3 | 0 | 90/2/0 | 0 | 1367 | 815.6/457.2 | 5.4 | 0.1/0.1 | 0.6/3.9 | 96/4/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 8605, either 4635 |
| escape-hatch | hosted-ubuntu 7081.6, hosted-macos 744.7, hosted-windows 704.2 | 11198 | 2226 | 0.1/3.1 | 6 | 93/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 16, GitHub 7701, either 1076 |
| ohio | hosted-ubuntu 4612.0, hosted-ubuntu-arm 773.5 | 5612 | 702 | 0.1/0.5 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 4974, either 410 |
| compass | hosted-ubuntu 3955.6, hosted-ubuntu-arm 204.0 | 4717 | 896 | 0.0/2.1 | 0 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 519, either 3640 |
| tunaos-packages | hosted-ubuntu 2155.6, hosted-ubuntu-arm 1587.4, self:runs-on=52440329886/runner=chain-amd64 135.1 | 4588 | 1086 | 0.1/0.6 | 3 | 92/4/0 | 0 | 248 | 1.2/1.0 | 0.0 | 0.1/0.1 | 0.2/0.5 | 99/1/0/0 | 10 | split | job-min/d PaC 2, GitHub 1034, either 3080 |
| [private] | hosted-ubuntu 2835.1, hosted-ubuntu-arm 18.9, hosted-macos 18.6 | 3070 | 766 | 0.1/0.6 | 29 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 6, GitHub 2849, either 16 |
| tromso | hosted-ubuntu 1581.3, hosted-ubuntu-arm 440.6, self:runs-on=52558417555/runner=bst-amd64 12.3 | 2138 | 178 | 0.1/0.7 | 31 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2065, either 17 |
| spindle | hosted-ubuntu 1606.2, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1, hosted-ubuntu-arm 0.7 | 1749 | 479 | 0.1/0.9 | 14 | 95/1/0 | 0 | - | -/- | - | -/- | -/- | - | 250 | split | job-min/d PaC 103, GitHub 8, either 1495 |
| hive-lite | hosted-ubuntu 1036.7 | 1065 | 149 | 0.1/0.7 | 33 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 1036 |
| fisherman | hosted-ubuntu 660.0, hosted-ubuntu-arm 19.3 | 851 | 210 | 0.2/2.5 | 17 | 93/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 655, either 24 |
| bootc-vdi | hosted-ubuntu 658.3, hosted-ubuntu-arm 2.1 | 683 | 57 | 0.1/0.9 | 0 | 62/25/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 656, either 4 |
| athens | hosted-ubuntu 525.2 | 534 | 86 | 0.1/0.2 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 525, either 0 |
| bootables | hosted-ubuntu 499.7 | 533 | 75 | 0.1/0.6 | 0 | 97/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 75, either 424 |
| tuna-auth | hosted-ubuntu 460.3 | 500 | 137 | 0.1/0.9 | 10 | 93/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 78, either 380 |
| remora | hosted-ubuntu 362.8 | 431 | 115 | 0.2/1.4 | 13 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 353, either 8 |
| bst-image-template | hosted-ubuntu 331.0 | 343 | 44 | 0.1/0.7 | 0 | 99/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 330, either 0 |
| tuta-unofficial-sdk | hosted-ubuntu 272.2 | 279 | 32 | 0.1/0.4 | 0 | 100/0/0 | 14 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 270, either 2 |
| tacklebox | hosted-ubuntu 227.6, hosted-ubuntu-arm 0.7, hosted-macos 0.0 | 242 | 69 | 0.1/0.6 | 24 | 93/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 187, either 40 |
| docs | hosted-ubuntu 93.9, hosted-macos 5.3 | 229 | 235 | 0.1/1.4 | 7 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 3, GitHub 46, either 50 |
| brussels | hosted-ubuntu 84.0, hosted-ubuntu-arm 69.6, self:runs-on=52416711297/runner=bst-amd64/image=ubuntu26-full-x64 3.7 | 224 | 75 | 0.2/1.9 | 22 | 96/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 173, either 4; BuildStream base rebuild suspected: WRONG |
| ci | hosted-ubuntu 141.3, self:runs-on=51900817509/runner=konflux-amd64 20.0, self:runs-on=51924081270/runner=konflux-amd64 8.6 | 202 | 27 | 0.1/0.3 | 0 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 64, either 133 |
| bluefin-cli | hosted-ubuntu 90.5, hosted-windows 24.9, hosted-macos 8.7 | 172 | 135 | 0.1/0.8 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 115, either 8 |
| tuna-remote | hosted-ubuntu 151.1 | 163 | 40 | 0.1/0.7 | 0 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 112, either 38 |
| blueshell | hosted-ubuntu 117.4, hosted-ubuntu-arm 13.6 | 137 | 28 | 0.1/0.4 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 41, either 89 |
| tuna-mail | hosted-ubuntu 112.1 | 129 | 19 | 0.2/2.6 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 112 |
| mandelbrot | hosted-ubuntu 111.2 | 125 | 18 | 0.1/2.7 | 13 | 81/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 92, either 19 |
| iso-builder | hosted-ubuntu 62.6, self:tuna-iso-gpu 22.6, hosted-windows 5.2 | 109 | 37 | 0.1/0.7 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 88, either 3 |
| tuna-system | hosted-ubuntu 72.8, hosted-ubuntu-arm 8.7 | 94 | 67 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 80, either 0 |
| gnome-extensions-store | hosted-ubuntu 74.0, hosted-ubuntu-arm 4.7 | 92 | 45 | 0.1/0.9 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 50, either 27 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| proton-unofficial-sdk | hosted-ubuntu 37.1, hosted-ubuntu-arm 19.1 | 75 | 37 | 0.4/0.9 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 56 |
| .github | hosted-ubuntu 13.1 | 51 | 94 | 0.1/0.9 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 13 |
| Tavern | hosted-ubuntu 28.2 | 43 | 35 | 0.1/1.4 | 10 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 21, either 6 |
| quickcast | hosted-ubuntu 33.7 | 39 | 19 | 0.1/0.7 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 33 |
| bst-ci | hosted-ubuntu 37.0 | 39 | 24 | 0.0/0.1 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 35, either 1 |
| homebrew-tap | hosted-ubuntu 31.0 | 38 | 41 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 27, either 3 |
| ccleft | hosted-ubuntu 12.5 | 19 | 20 | 0.1/0.8 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
