# Cluster report

Generated 2027-01-02T03:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

Collectors that failed this run (their sections may be missing): `cache` (RuntimeError: the newest karnataka pruner pod is stale (created 2027-01-01T13:1…)

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2027-01-01T03:13:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 21 | 0.1 | 0.1 | 0.1 |
| last 24 h | 922 | 0.1 | 0.1 | 2.9 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2027-01-01T03:13:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 28 | 0.0/0.0/0.4 |
| tuna-os/gtk-office-suite | 0 | 11 | 0.0/0.0/0.0 | 462 | 0.0/0.2/4.8 |
| tuna-os/installer | 0 | 0 | - | 19 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 2 | 0.0/0.0/0.0 | 141 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 1 | 0.0/0.0/0.0 | 43 | 0.0/0.0/0.5 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 443 | 96 | 4 | 0 | 3 | 0.1/0.1 |
| tuna-os/tunaOS | 141 | 98 | 2 | 0 | 1 | 0.1/0.1 |
| tuna-os/tunaos-packages | 43 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 28 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 19 | 100 | 0 | 0 | 1 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 1.9 (8%) | 4% | 13% (90 min) | 62.6 | 6.0 (10%) | 3.8 (6%) |
| karnataka | 28.0 | 4.3 (15%) | 22% | 20% (90 min) | 111.0 | 16.8 (15%) | 61.4 (55%) |

CPU requests by namespace (cores): bihar: `hive-lite` 0.8, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1, `pac-tuna-os` 0.1; karnataka: `(other namespaces)` 1.5, `pac-tuna-os` 1.1, `flux-system` 0.4, `default-tenant` 0.3, `tekton-pipelines` 0.3, `arc-systems` 0.2

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 2 | 24 | 8 |
| hive-lite/hive-lite | requests.cpu | 750m | 8 | 9 |
| hive-lite/hive-lite | requests.memory | 1.2 GiB | 16.0 GiB | 8 |
| pac-tuna-os/pac-tuna-os | pods | 2 | 60 | 3 |
| pac-tuna-os/pac-tuna-os | requests.cpu | 1100m | 44 | 3 |
| pac-tuna-os/pac-tuna-os | requests.memory | 2.2 GiB | 96.0 GiB | 2 |
| tuna-ci/runner-ceiling | pods | 0 | 14 | 0 |
| tuna-ci/runner-ceiling | requests.cpu | 0 | 28 | 0 |
| tuna-ci/runner-ceiling | requests.memory | 0.0 GiB | 82.0 GiB | 0 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 640.0 | 915.8 | 70 | 25 |
| build-cache/sccache | bihar | 1083.7 | 1903.7 | 57 | 0 |
| registry-cache/zot-build-cache | bihar | 1083.7 | 1903.7 | 57 | 0 |
| registry-cache/zot-data | bihar | 1083.7 | 1903.7 | 57 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 434.8 | 1861.9 | 23 | 2 |
| hive-lite/reef-data-bihar | bihar | 434.8 | 1861.9 | 23 | 2 |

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

karnataka, from `headroom.log` at 2027-01-02T02:58:44Z.

| metric | value |
|---|---|
| disk_containerd_gib | 63.6 |
| disk_du_measured_at | 2027-01-02T00:23:16Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 35.7 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 170.1 |
| disk_other_2_gib | 103.1 |
| disk_other_3_gib | 95.4 |
| disk_other_4_gib | 70.6 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 503.7 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 608.9 |
| mem_available_gib | 44.8 |
| node_bihar | cpu 22%, mem 13% |
| node_karnataka | cpu 31%, mem 58% |
| psi_io_some_avg10 | 1.60 |
| psi_mem_some_avg10 | 0.54 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 63 |
| var_free_gib | 238 |
| warnings | swap>=80%, /tmp>=60% |

## PaC cache pruner

Each node's newest `pac-cache-pruner` pod and the summary lines of its log.

`karnataka`: pod created 2027-01-01T13:17:00Z, phase Succeeded, pruner: Completed.

```text
tuna-desktop-cache: 2705480 KiB used, cap 20 GiB, max age 7 d
tuna-desktop-cache: 2705480 KiB after age prune
gtk-office-suite-cache: 20950940 KiB used, cap 20 GiB, max age 7 d
gtk-office-suite-cache: 20950940 KiB after age prune
hive-lite-cache: 4 KiB used, cap 15 GiB, max age 7 d
hive-lite-cache: 4 KiB after age prune
total delete failures: 0
total unmet caps: 0
```

`bihar`: pod created 2027-01-02T02:47:00Z, phase Succeeded, pruner: Completed.

```text
gtk-office-suite-cache: 27711224 KiB used, cap 40 GiB, max age 7 d
gtk-office-suite-cache: 27711224 KiB after age prune
total delete failures: 0
total unmet caps: 0
```

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2027-01-02T02:02:00Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tunaOS | hosted-ubuntu 34009.4, self:runs-on=51917451899/runner=kvm-amd64 1603.8, hosted-ubuntu-arm 1596.5 | 42460 | 4898 | 0.1/4.0 | 8 | 92/3/0 | 0 | 1053 | 143.0/4.2 | 1.2 | 0.1/0.1 | 0.3/0.4 | 98/1/0/1 | 1020 | GitHub | job-min/d PaC 174, GitHub 28238, either 8797 |
| installer | hosted-ubuntu 23777.1, hosted-ubuntu-arm 700.6, self:tuna-iso-gpu 1.7 | 39007 | 10156 | 0.1/10.8 | 12 | 97/2/0 | 0 | 272 | 0.7/0.9 | 0.0 | 0.1/0.1 | 0.2/0.2 | 98/1/0/1 | 100 | split | job-min/d PaC 1425, GitHub 6279, either 16774 |
| tuna-desktop | hosted-ubuntu 27468.1 | 28020 | 4444 | 0.1/3.6 | 14 | 84/14/0 | 0 | - | -/- | - | -/- | -/- | - | 200 | GitHub | job-min/d PaC 89, GitHub 25813, either 1565 |
| gtk-office-suite | hosted-ubuntu 17450.1, hosted-ubuntu-arm 267.6 | 19761 | 3534 | 0.0/1.4 | 0 | 90/3/0 | 0 | 1718 | 1713.7/503.5 | 9.0 | 0.1/0.1 | 0.7/4.1 | 94/5/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 9923, either 7794 |
| escape-hatch | hosted-ubuntu 10885.4, hosted-windows 1584.6, hosted-macos 919.5 | 18744 | 3726 | 0.1/5.7 | 5 | 95/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 24, GitHub 12899, either 1030 |
| ohio | hosted-ubuntu 5371.0, hosted-ubuntu-arm 688.5 | 6303 | 642 | 0.1/0.8 | 0 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 5698, either 360 |
| tunaos-packages | hosted-ubuntu 2654.8, hosted-ubuntu-arm 1072.1, self:runs-on=52440329886/runner=chain-amd64 135.1 | 4949 | 1091 | 0.1/1.9 | 2 | 90/6/0 | 0 | 240 | 1.3/1.5 | 0.0 | 0.1/0.1 | 0.2/0.5 | 99/1/0/0 | 10 | split | job-min/d PaC 1, GitHub 1628, either 2482 |
| compass | hosted-ubuntu 3742.1, hosted-ubuntu-arm 149.2 | 4361 | 828 | 0.1/2.0 | 0 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 520, either 3371 |
| fisherman | hosted-ubuntu 1748.9, hosted-ubuntu-arm 23.5 | 2123 | 326 | 0.1/3.9 | 14 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1738, either 33 |
| spindle | hosted-ubuntu 1527.6, hosted-ubuntu-arm 0.7 | 1947 | 493 | 0.1/1.5 | 13 | 92/2/0 | 0 | - | -/- | - | -/- | -/- | - | 250 | split | job-min/d PaC 94, GitHub 8, either 1424 |
| [private] | hosted-ubuntu 1744.9, hosted-macos 7.4, hosted-ubuntu-arm 7.2 | 1831 | 361 | 0.1/0.4 | 26 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 1747, either 8 |
| bootables | hosted-ubuntu 1179.5 | 1372 | 118 | 0.3/7.5 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 235, either 943 |
| tromso | hosted-ubuntu 938.4, self:runs-on=52558417555/runner=bst-amd64 11.3, self:runs-on=52597994930/runner=bst-amd64 7.1 | 1071 | 131 | 0.1/0.9 | 28 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 976, either 22 |
| hive-lite | hosted-ubuntu 882.3 | 915 | 107 | 0.1/1.7 | 30 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 882 |
| bootc-vdi | hosted-ubuntu 764.7, hosted-ubuntu-arm 6.9 | 796 | 56 | 0.1/1.1 | 0 | 66/20/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 767, either 4 |
| iso-builder | hosted-ubuntu 254.3, self:tuna-iso-gpu 114.4, hosted-windows 16.8 | 466 | 116 | 0.1/1.4 | 19 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 384, either 6 |
| tuta-unofficial-sdk | hosted-ubuntu 284.3 | 301 | 28 | 0.1/2.5 | 0 | 99/1/0 | 8 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 282, either 1 |
| athens | hosted-ubuntu 252.4 | 273 | 83 | 0.1/0.2 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 252, either 0 |
| docs | hosted-ubuntu 93.9, hosted-macos 12.0 | 267 | 221 | 0.1/2.0 | 7 | 95/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 2, GitHub 54, either 48 |
| brussels | hosted-ubuntu 124.1, self:runs-on=53168200980/runner=bst-amd64/image=ubuntu26-full-x64 5.0, self:runs-on=53155800688/runner=bst-amd64/image=ubuntu26-full-x64 4.6 | 254 | 69 | 0.2/5.9 | 16 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 148, either 11 |
| remora | hosted-ubuntu 233.8 | 252 | 71 | 0.1/0.6 | 14 | 99/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 228, either 5 |
| tacklebox | hosted-ubuntu 189.8, hosted-ubuntu-arm 0.7, hosted-macos 0.2 | 221 | 64 | 0.1/2.4 | 21 | 93/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 150, either 40 |
| ci | hosted-ubuntu 140.6, self:runs-on=51900817509/runner=konflux-amd64 20.0, self:runs-on=51924081270/runner=konflux-amd64 8.6 | 196 | 25 | 0.1/0.3 | 0 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 60, either 132 |
| bluefin-cli | hosted-ubuntu 98.6, hosted-windows 25.6, hosted-macos 10.6 | 175 | 149 | 0.1/0.4 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 124, either 9 |
| bst-image-template | hosted-ubuntu 164.1 | 172 | 39 | 0.1/0.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 163, either 0 |
| blueshell | hosted-ubuntu 139.9, hosted-ubuntu-arm 19.1 | 169 | 34 | 0.1/0.7 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 57, either 101 |
| tuna-remote | hosted-ubuntu 157.9 | 168 | 48 | 0.1/0.3 | 0 | 82/18/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 124, either 33 |
| tuna-auth | hosted-ubuntu 130.3 | 156 | 21 | 0.1/4.9 | 8 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 78, either 51 |
| mandelbrot | hosted-ubuntu 130.1 | 148 | 22 | 0.1/2.9 | 13 | 81/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 109, either 20 |
| tuna-system | hosted-ubuntu 99.4, hosted-ubuntu-arm 11.9 | 128 | 92 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 110, either 0 |
| passwords | hosted-ubuntu 48.3, hosted-ubuntu-arm 18.1 | 114 | 10 | 5.2/8.4 | 0 | 78/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 66 |
| tuna-mail | hosted-ubuntu 88.7 | 101 | 16 | 0.1/2.6 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 88 |
| gnome-extensions-store | hosted-ubuntu 65.8, hosted-ubuntu-arm 4.9 | 81 | 46 | 0.1/0.3 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 41, either 29 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| proton-unofficial-sdk | hosted-ubuntu 29.0, hosted-ubuntu-arm 16.1 | 78 | 29 | 0.1/4.9 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 45 |
| Tavern | hosted-ubuntu 32.9 | 64 | 40 | 0.1/3.0 | 10 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 25, either 7 |
| bst-ci | hosted-ubuntu 44.5 | 51 | 28 | 0.0/0.1 | 21 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 42, either 1 |
| quickcast | hosted-ubuntu 27.7 | 44 | 17 | 0.1/3.0 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 27 |
| homebrew-tap | hosted-ubuntu 34.8 | 43 | 46 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 31, either 3 |
| .github | hosted-ubuntu 14.4 | 42 | 104 | 0.1/0.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 14 |
