# Cluster report

Generated 2027-01-01T00:37:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

Collectors that failed this run (their sections may be missing): `cache` (RuntimeError: host data has no cache_tuna_desktop_gib, cache_gtk_office_suite_g…)

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 80% full | [tuna-os/cluster#325](https://github.com/tuna-os/cluster/issues/325) | [Nodes](#nodes) |
| /var on karnataka has 10 GiB free | [tuna-os/cluster#313](https://github.com/tuna-os/cluster/issues/313) | [Host](#host) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-31T00:38:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 41 | 0.1 | 0.1 | 0.1 |
| last 24 h | 624 | 0.1 | 0.1 | 1.6 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-31T00:37:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 6 | 0.0/0.0/0.0 | 40 | 0.0/0.0/0.0 |
| tuna-os/gtk-office-suite | 0 | 17 | 0.0/0.0/0.0 | 166 | 0.0/0.0/1.4 |
| tuna-os/installer | 0 | 1 | 0.0/0.0/0.0 | 117 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 6 | 0.0/0.0/0.0 | 125 | 0.0/0.0/0.1 |
| tuna-os/tunaos-packages | 0 | 1 | 0.0/0.0/0.0 | 48 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 162 | 97 | 3 | 0 | 5 | 0.1/0.1 |
| tuna-os/tunaOS | 125 | 99 | 1 | 0 | 2 | 0.1/0.1 |
| tuna-os/installer | 116 | 99 | 1 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 48 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 40 | 95 | 5 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 3.3 (14%) | 21% | 19% (90 min) | 62.6 | 8.8 (14%) | 17.1 (27%) |
| karnataka | 28.0 | 3.1 (11%) | 52% | 28% (90 min) | 111.0 | 14.5 (13%) | 63.1 (57%) |

CPU requests by namespace (cores): bihar: `hive-lite` 2.2, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1, `namespace-lister` 0.1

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
| tuna-ci/runner-ceiling | pods | 0 | 14 | 0 |
| tuna-ci/runner-ceiling | requests.cpu | 0 | 28 | 0 |
| tuna-ci/runner-ceiling | requests.memory | 0.0 GiB | 82.0 GiB | 0 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 732.5 | 915.8 | 80 | 18 |
| build-cache/sccache | bihar | 1049.1 | 1903.7 | 55 | 0 |
| registry-cache/zot-build-cache | bihar | 1049.1 | 1903.7 | 55 | 0 |
| registry-cache/zot-data | bihar | 1049.1 | 1903.7 | 55 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 340.3 | 1861.9 | 18 | 1 |
| hive-lite/reef-data-bihar | bihar | 340.3 | 1861.9 | 18 | 1 |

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

karnataka, from `headroom.log` at 2027-01-01T00:31:07Z.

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
| mem_available_gib | 43.8 |
| node_bihar | cpu 25%, mem 15% |
| node_karnataka | cpu 27%, mem 59% |
| psi_io_some_avg10 | 5.02 |
| psi_mem_some_avg10 | 1.55 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 60 |
| var_free_gib | 10 |
| warnings | swap>=80%, /tmp>=60%, /var<80G |

## PaC cache pruner

Each node's newest `pac-cache-pruner` pod and the summary lines of its log.

`karnataka`: pod created 2027-01-01T00:17:00Z, phase Succeeded, pruner: Completed.

```text
tuna-desktop-cache: 2705480 KiB used, cap 20 GiB, max age 7 d
tuna-desktop-cache: 2705480 KiB after age prune
gtk-office-suite-cache: 21310280 KiB used, cap 20 GiB, max age 7 d
gtk-office-suite-cache: 21310280 KiB after age prune
gtk-office-suite-cache: 20963664 KiB after cap prune
hive-lite-cache: 4 KiB used, cap 15 GiB, max age 7 d
hive-lite-cache: 4 KiB after age prune
total delete failures: 0
total unmet caps: 0
```

`bihar`: pod created 2026-12-31T23:47:00Z, phase Succeeded, pruner: Completed.

```text
gtk-office-suite-cache: 31509840 KiB used, cap 40 GiB, max age 7 d
gtk-office-suite-cache: 27742408 KiB after age prune
total delete failures: 0
total unmet caps: 0
```

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2027-01-01T00:00:08Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 40440.2, self:tuna-iso-gpu 13.4, self:tuna-ci-24.04 1.1 | 43054 | 5642 | 0.1/1.5 | 14 | 86/12/0 | 0 | - | -/- | - | -/- | -/- | - | 200 | GitHub | job-min/d PaC 111, GitHub 38655, either 1688 |
| tunaOS | hosted-ubuntu 31452.8, hosted-ubuntu-arm 1941.9, self:runs-on=51699811311/runner=kvm-amd64 703.9 | 36816 | 4886 | 0.1/1.1 | 7 | 91/2/0 | 0 | 976 | 100.9/3.8 | 0.9 | 0.1/0.1 | 0.3/0.3 | 99/1/0/1 | 1020 | GitHub | job-min/d PaC 154, GitHub 26213, either 7991 |
| installer | hosted-ubuntu 19969.6, hosted-ubuntu-arm 626.5, self:tuna-iso-gpu 1.7 | 32890 | 8858 | 0.1/10.2 | 29 | 97/2/0 | 0 | 251 | 0.6/0.4 | 0.0 | 0.1/0.1 | 0.2/0.2 | 99/0/0/0 | 100 | split | job-min/d PaC 1267, GitHub 5625, either 13705 |
| gtk-office-suite | hosted-ubuntu 12986.5, hosted-ubuntu-arm 144.1 | 13757 | 2723 | 0.0/0.3 | 0 | 86/2/0 | 0 | 1353 | 804.5/452.9 | 5.3 | 0.1/0.1 | 0.6/3.9 | 95/4/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 8530, either 4600 |
| escape-hatch | hosted-ubuntu 7025.7, hosted-macos 774.4, hosted-windows 699.7 | 11270 | 2172 | 0.1/3.3 | 6 | 93/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 17, GitHub 7884, either 860 |
| ohio | hosted-ubuntu 4569.9, hosted-ubuntu-arm 785.1 | 5583 | 658 | 0.1/0.5 | 0 | 92/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 4941, either 413 |
| tunaos-packages | hosted-ubuntu 2167.2, hosted-ubuntu-arm 1599.9, self:runs-on=52440329886/runner=chain-amd64 135.1 | 4614 | 1093 | 0.1/0.6 | 3 | 92/4/0 | 0 | 247 | 1.2/1.0 | 0.0 | 0.1/0.1 | 0.2/0.5 | 99/1/0/0 | 10 | split | job-min/d PaC 2, GitHub 1165, either 2974 |
| compass | hosted-ubuntu 3859.0, hosted-ubuntu-arm 197.9 | 4589 | 887 | 0.0/2.0 | 0 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 507, either 3549 |
| [private] | hosted-ubuntu 3182.2, hosted-ubuntu-arm 18.6, hosted-macos 18.2 | 3438 | 756 | 0.1/0.7 | 29 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 6, GitHub 3195, either 16 |
| tromso | hosted-ubuntu 1481.1, hosted-ubuntu-arm 440.6, self:runs-on=52558417555/runner=bst-amd64 12.3 | 2045 | 170 | 0.1/1.2 | 28 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1965, either 17 |
| spindle | hosted-ubuntu 1606.2, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1, hosted-ubuntu-arm 0.7 | 1749 | 479 | 0.1/0.9 | 14 | 95/1/0 | 0 | - | -/- | - | -/- | -/- | - | 250 | split | job-min/d PaC 103, GitHub 8, either 1495 |
| fisherman | hosted-ubuntu 1338.3, hosted-ubuntu-arm 18.0 | 1649 | 250 | 0.1/3.7 | 14 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1322, either 33 |
| hive-lite | hosted-ubuntu 988.5 | 1016 | 144 | 0.1/0.7 | 33 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 988 |
| bootables | hosted-ubuntu 735.0 | 769 | 85 | 0.1/0.3 | 0 | 99/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 156, either 578 |
| bootc-vdi | hosted-ubuntu 658.3, hosted-ubuntu-arm 2.1 | 683 | 57 | 0.1/0.9 | 0 | 62/25/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 656, either 4 |
| athens | hosted-ubuntu 525.2 | 534 | 86 | 0.1/0.2 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 525, either 0 |
| tuna-auth | hosted-ubuntu 460.3 | 500 | 137 | 0.1/0.9 | 10 | 93/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 78, either 380 |
| remora | hosted-ubuntu 362.8 | 431 | 115 | 0.2/1.4 | 13 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 353, either 8 |
| bst-image-template | hosted-ubuntu 361.1 | 374 | 47 | 0.1/0.7 | 0 | 99/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 360, either 0 |
| tuta-unofficial-sdk | hosted-ubuntu 284.8 | 291 | 32 | 0.1/0.4 | 0 | 100/0/0 | 14 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 282, either 2 |
| tacklebox | hosted-ubuntu 227.6, hosted-ubuntu-arm 0.7, hosted-macos 0.0 | 242 | 69 | 0.1/0.6 | 24 | 93/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 187, either 40 |
| brussels | hosted-ubuntu 84.0, hosted-ubuntu-arm 69.6, self:runs-on=52416711297/runner=bst-amd64/image=ubuntu26-full-x64 3.7 | 224 | 75 | 0.2/1.9 | 22 | 96/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 173, either 4; BuildStream base rebuild suspected: WRONG |
| docs | hosted-ubuntu 92.4, hosted-macos 4.9 | 217 | 233 | 0.1/1.1 | 7 | 90/10/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 3, GitHub 42, either 51 |
| ci | hosted-ubuntu 141.3, self:runs-on=51900817509/runner=konflux-amd64 20.0, self:runs-on=51924081270/runner=konflux-amd64 8.6 | 202 | 27 | 0.1/0.3 | 0 | 94/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 64, either 133 |
| bluefin-cli | hosted-ubuntu 90.5, hosted-windows 24.9, hosted-macos 8.7 | 172 | 135 | 0.1/0.8 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 115, either 8 |
| tuna-remote | hosted-ubuntu 151.1 | 163 | 40 | 0.1/0.7 | 0 | 89/11/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 112, either 38 |
| blueshell | hosted-ubuntu 117.4, hosted-ubuntu-arm 13.6 | 137 | 28 | 0.1/0.4 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 41, either 89 |
| tuna-mail | hosted-ubuntu 112.1 | 129 | 19 | 0.2/2.6 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 112 |
| mandelbrot | hosted-ubuntu 111.2 | 125 | 18 | 0.1/2.7 | 13 | 81/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 92, either 19 |
| iso-builder | hosted-ubuntu 71.4, self:tuna-iso-gpu 25.8, hosted-windows 5.9 | 125 | 42 | 0.1/0.7 | 19 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 101, either 3 |
| tuna-system | hosted-ubuntu 81.1, hosted-ubuntu-arm 9.7 | 105 | 75 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 90, either 0 |
| gnome-extensions-store | hosted-ubuntu 76.1, hosted-ubuntu-arm 4.7 | 95 | 46 | 0.1/0.9 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 28 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| proton-unofficial-sdk | hosted-ubuntu 37.1, hosted-ubuntu-arm 19.1 | 75 | 37 | 0.4/0.9 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 56 |
| .github | hosted-ubuntu 14.2 | 56 | 103 | 0.1/1.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 14 |
| Tavern | hosted-ubuntu 28.2 | 43 | 35 | 0.1/1.4 | 10 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 21, either 6 |
| quickcast | hosted-ubuntu 33.7 | 39 | 19 | 0.1/0.7 | 0 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 33 |
| bst-ci | hosted-ubuntu 37.0 | 39 | 24 | 0.0/0.1 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 35, either 1 |
| homebrew-tap | hosted-ubuntu 31.0 | 38 | 41 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 27, either 3 |
| ccleft | hosted-ubuntu 12.5 | 19 | 20 | 0.1/0.8 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
