# Cluster report

Generated 2027-01-01T15:07:01Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

Collectors that failed this run (their sections may be missing): `cache` (HTTPError: HTTP Error 404: Not Found)

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-31T15:07:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 44 | 0.1 | 0.2 | 1.6 |
| last 24 h | 939 | 0.1 | 0.1 | 2.9 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-31T15:07:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 6 | 0.0/0.0/0.0 | 42 | 0.0/0.0/0.4 |
| tuna-os/gtk-office-suite | 0 | 18 | 0.0/0.3/0.5 | 404 | 0.0/0.2/4.8 |
| tuna-os/installer | 0 | 0 | - | 43 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 9 | 0.0/0.0/0.0 | 150 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 1 | 0.0/0.0/0.0 | 57 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 391 | 96 | 4 | 0 | 6 | 0.1/0.1 |
| tuna-os/tunaOS | 149 | 100 | 0 | 0 | 1 | 0.1/0.1 |
| tuna-os/tunaos-packages | 57 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 43 | 93 | 7 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 42 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

| namespace | reason | pods | oldest min |
|---|---|---|---|
| pac-tuna-os | scheduled, starting | 1 | 50 |

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 10.4 (43%) | 54% | 42% (90 min) | 62.6 | 18.0 (29%) | 10.6 (17%) |
| karnataka | 28.0 | 3.1 (11%) | 35% | 39% (90 min) | 111.0 | 14.6 (13%) | 65.7 (59%) |

CPU requests by namespace (cores): bihar: `pac-tuna-os` 6.0, `hive-lite` 3.2, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `arc-systems` 0.2, `konflux-operator` 0.1, `namespace-lister` 0.1

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 7 | 24 | 29 |
| hive-lite/hive-lite | requests.cpu | 3250m | 8 | 41 |
| hive-lite/hive-lite | requests.memory | 6.2 GiB | 16.0 GiB | 39 |
| pac-tuna-os/pac-tuna-os | pods | 2 | 60 | 3 |
| pac-tuna-os/pac-tuna-os | requests.cpu | 6100m | 44 | 14 |
| pac-tuna-os/pac-tuna-os | requests.memory | 7.2 GiB | 96.0 GiB | 8 |
| tuna-ci/runner-ceiling | pods | 0 | 14 | 0 |
| tuna-ci/runner-ceiling | requests.cpu | 0 | 28 | 0 |
| tuna-ci/runner-ceiling | requests.memory | 0.0 GiB | 82.0 GiB | 0 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| default-tenant/konflux-zot-data | karnataka | 608.5 | 915.8 | 66 | 19 |
| build-cache/sccache | bihar | 1073.0 | 1903.7 | 56 | 0 |
| registry-cache/zot-build-cache | bihar | 1072.6 | 1903.7 | 56 | 0 |
| registry-cache/zot-data | bihar | 1073.0 | 1903.7 | 56 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 425.8 | 1861.9 | 23 | 1 |
| hive-lite/reef-data-bihar | bihar | 425.8 | 1861.9 | 23 | 1 |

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

karnataka, from `headroom.log` at 2027-01-01T15:00:17Z.

| metric | value |
|---|---|
| disk_containerd_gib | 63.6 |
| disk_du_measured_at | 2027-01-01T12:24:30Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 0.0 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 174.4 |
| disk_other_2_gib | 170.1 |
| disk_other_3_gib | 95.4 |
| disk_other_4_gib | 89.6 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 601.4 |
| disk_pool_gib | 62.6 |
| disk_used_gib | 733.6 |
| mem_available_gib | 42.6 |
| node_bihar | cpu 31%, mem 30% |
| node_karnataka | cpu 40%, mem 58% |
| psi_io_some_avg10 | 3.83 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 63 |
| var_free_gib | 255 |
| warnings | swap>=80%, /tmp>=60% |

## PaC cache pruner

Each node's newest `pac-cache-pruner` pod and the summary lines of its log.

`karnataka`: pod created 2027-01-01T14:17:00Z, phase Pending, pruner: ContainerCreating.

```text
(log not available: HTTP Error 404: Not Found)
```

`bihar`: pod created 2027-01-01T14:47:00Z, phase Succeeded, pruner: Completed.

```text
gtk-office-suite-cache: 21670460 KiB used, cap 40 GiB, max age 7 d
gtk-office-suite-cache: in use by gtk-office-suite-test-58pxs-test-pod, skipped
total delete failures: 0
total unmet caps: 0
```

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2027-01-01T15:00:33Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 39801.6 | 40765 | 5648 | 0.1/1.8 | 13 | 82/16/0 | 0 | - | -/- | - | -/- | -/- | - | 200 | GitHub | job-min/d PaC 100, GitHub 38198, either 1502 |
| tunaOS | hosted-ubuntu 33633.1, hosted-ubuntu-arm 1559.3, self:runs-on=51859671518/runner=kvm-amd64 896.8 | 39912 | 4831 | 0.1/1.5 | 8 | 91/3/0 | 0 | 1026 | 121.2/4.1 | 1.1 | 0.1/0.1 | 0.3/0.4 | 99/0/0/1 | 1020 | GitHub | job-min/d PaC 159, GitHub 28941, either 8154 |
| installer | hosted-ubuntu 22317.0, hosted-ubuntu-arm 690.5, self:tuna-iso-gpu 1.7 | 37099 | 9727 | 0.1/10.8 | 12 | 97/2/0 | 0 | 267 | 0.6/0.6 | 0.0 | 0.1/0.1 | 0.2/0.2 | 98/1/0/0 | 100 | split | job-min/d PaC 1385, GitHub 6172, either 15451 |
| gtk-office-suite | hosted-ubuntu 13513.3, hosted-ubuntu-arm 244.9 | 14287 | 3134 | 0.0/0.2 | 0 | 90/2/0 | 0 | 1538 | 1186.7/489.0 | 6.9 | 0.1/0.1 | 0.6/4.0 | 95/4/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 8563, either 5194 |
| escape-hatch | hosted-ubuntu 7326.2, hosted-windows 977.7, hosted-macos 877.0 | 13128 | 2750 | 0.1/4.4 | 6 | 93/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 19, GitHub 8614, either 907 |
| ohio | hosted-ubuntu 5005.4, hosted-ubuntu-arm 688.5 | 5925 | 664 | 0.1/0.8 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 5322, either 371 |
| tunaos-packages | hosted-ubuntu 2339.4, hosted-ubuntu-arm 1046.1, self:runs-on=52440329886/runner=chain-amd64 135.1 | 4437 | 1037 | 0.1/0.8 | 3 | 94/4/0 | 0 | 238 | 1.2/1.5 | 0.0 | 0.1/0.1 | 0.2/0.4 | 99/1/0/0 | 10 | split | job-min/d PaC 1, GitHub 1432, either 2334 |
| compass | hosted-ubuntu 3471.5, hosted-ubuntu-arm 155.0 | 3940 | 811 | 0.0/1.6 | 0 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 490, either 3135 |
| [private] | hosted-ubuntu 2447.8, hosted-macos 4.9, hosted-ubuntu-arm 4.4 | 2536 | 526 | 0.1/0.3 | 34 | 98/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 5, GitHub 2438, either 13 |
| spindle | hosted-ubuntu 1606.6, hosted-ubuntu-arm 0.7 | 2034 | 499 | 0.1/1.5 | 14 | 92/2/0 | 0 | - | -/- | - | -/- | -/- | - | 250 | split | job-min/d PaC 102, GitHub 8, either 1496 |
| fisherman | hosted-ubuntu 1666.5, hosted-ubuntu-arm 22.4 | 2021 | 310 | 0.1/3.9 | 14 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1656, either 32 |
| tromso | hosted-ubuntu 1326.9, self:runs-on=52558417555/runner=bst-amd64 11.3, self:runs-on=52597994930/runner=bst-amd64 7.1 | 1462 | 152 | 0.0/0.7 | 29 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1365, either 22 |
| bootables | hosted-ubuntu 991.7 | 1158 | 105 | 0.2/7.6 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 197, either 794 |
| hive-lite | hosted-ubuntu 872.3 | 892 | 122 | 0.1/1.4 | 31 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 872 |
| bootc-vdi | hosted-ubuntu 659.2, hosted-ubuntu-arm 2.1 | 684 | 57 | 0.1/0.9 | 0 | 62/25/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 657, either 4 |
| athens | hosted-ubuntu 528.3 | 547 | 80 | 0.1/0.2 | 0 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 528, either 0 |
| iso-builder | hosted-ubuntu 254.3, self:tuna-iso-gpu 114.4, hosted-windows 16.8 | 466 | 116 | 0.1/1.3 | 19 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 384, either 6 |
| tuta-unofficial-sdk | hosted-ubuntu 322.0 | 330 | 30 | 0.1/0.3 | 0 | 100/0/0 | 8 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 320, either 1 |
| tuna-auth | hosted-ubuntu 285.4 | 294 | 71 | 0.0/0.5 | 9 | 92/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 78, either 206 |
| docs | hosted-ubuntu 92.4, hosted-macos 8.4 | 253 | 205 | 0.1/1.9 | 7 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 49, either 48 |
| remora | hosted-ubuntu 228.0 | 241 | 68 | 0.1/0.3 | 14 | 99/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 223, either 4 |
| tacklebox | hosted-ubuntu 189.8, hosted-ubuntu-arm 0.7, hosted-macos 0.2 | 221 | 64 | 0.1/2.4 | 21 | 93/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 150, either 40 |
| brussels | hosted-ubuntu 93.0, self:runs-on=52416711297/runner=bst-amd64/image=ubuntu26-full-x64 3.7, self:runs-on=53042865838/runner=bst-amd64/image=ubuntu26-full-x64 3.6 | 199 | 62 | 0.1/5.8 | 15 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 107, either 10 |
| ci | hosted-ubuntu 141.0, self:runs-on=51900817509/runner=konflux-amd64 20.0, self:runs-on=51924081270/runner=konflux-amd64 8.6 | 197 | 25 | 0.1/0.3 | 0 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 60, either 133 |
| bst-image-template | hosted-ubuntu 166.4 | 175 | 39 | 0.1/0.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 165, either 0 |
| bluefin-cli | hosted-ubuntu 94.7, hosted-windows 24.5, hosted-macos 10.2 | 169 | 143 | 0.1/0.4 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 120, either 9 |
| tuna-remote | hosted-ubuntu 157.9 | 168 | 48 | 0.1/0.3 | 0 | 82/18/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 124, either 33 |
| blueshell | hosted-ubuntu 137.4, hosted-ubuntu-arm 17.8 | 165 | 33 | 0.1/0.7 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 53, either 101 |
| mandelbrot | hosted-ubuntu 130.1 | 148 | 22 | 0.1/2.9 | 13 | 81/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 109, either 20 |
| tuna-system | hosted-ubuntu 92.7, hosted-ubuntu-arm 11.1 | 120 | 86 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 103, either 0 |
| tuna-mail | hosted-ubuntu 88.7 | 100 | 16 | 0.1/2.3 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 88 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| proton-unofficial-sdk | hosted-ubuntu 29.0, hosted-ubuntu-arm 16.1 | 78 | 29 | 0.1/4.9 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 45 |
| gnome-extensions-store | hosted-ubuntu 59.8, hosted-ubuntu-arm 4.4 | 73 | 42 | 0.1/0.3 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 37, either 26 |
| Tavern | hosted-ubuntu 32.9 | 64 | 40 | 0.1/3.0 | 10 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 25, either 7 |
| bst-ci | hosted-ubuntu 44.5 | 51 | 28 | 0.0/0.1 | 21 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 42, either 1 |
| quickcast | hosted-ubuntu 27.6 | 43 | 17 | 0.1/3.2 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 27 |
| .github | hosted-ubuntu 14.3 | 42 | 104 | 0.1/0.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 14 |
| homebrew-tap | hosted-ubuntu 34.2 | 42 | 45 | 0.1/0.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 31, either 3 |
| ccleft | hosted-ubuntu 14.3 | 24 | 24 | 0.1/1.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 14 |
