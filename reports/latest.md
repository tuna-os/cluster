# Cluster report

Generated 2027-01-02T09:07:02Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

Collectors that failed this run (their sections may be missing): `cache` (RuntimeError: the newest karnataka pruner pod is stale (created 2027-01-01T13:1…)

## Open findings

None.

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2027-01-01T09:08:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 13 | 0.1 | 0.1 | 0.1 |
| last 24 h | 757 | 0.1 | 0.1 | 2.9 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2027-01-01T09:08:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 19 | 0.0/0.0/0.4 |
| tuna-os/gtk-office-suite | 0 | 6 | 0.0/0.0/0.0 | 359 | 0.0/0.1/4.8 |
| tuna-os/installer | 0 | 0 | - | 8 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 3 | 0.0/0.0/0.0 | 128 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 0 | - | 45 | 0.0/0.0/0.5 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 346 | 94 | 6 | 0 | 2 | 0.1/0.1 |
| tuna-os/tunaOS | 128 | 94 | 6 | 0 | 1 | 0.1/0.1 |
| tuna-os/tunaos-packages | 45 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 19 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 8 | 100 | 0 | 0 | 1 | 0.1/0.1 |

## Pending pods

| namespace | reason | pods | oldest min |
|---|---|---|---|
| tuna-ci | scheduled, starting | 1 | 155 |

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 1.3 (6%) | 1% | 10% (90 min) | 62.6 | 4.8 (8%) | 6.4 (10%) |
| karnataka | 28.0 | 9.2 (33%) | 25% | 24% (90 min) | 111.0 | 34.5 (31%) | 56.3 (51%) |

CPU requests by namespace (cores): bihar: `(other namespaces)` 0.6, `registry-cache` 0.3, `hive-lite` 0.2, `build-cache` 0.1; karnataka: `tuna-ci` 6.0, `(other namespaces)` 1.5, `flux-system` 0.4, `default-tenant` 0.3, `tekton-pipelines` 0.2, `arc-systems` 0.2

## Quota

requests.cpu, requests.memory and pods, plus any resource at 80% or more; all of them are in `latest.json`.

| quota | resource | used | hard | % |
|---|---|---|---|---|
| flux-system/critical-pods-flux-system | pods | 3 | 1k | 0 |
| hive-lite/hive-lite | pods | 1 | 24 | 4 |
| hive-lite/hive-lite | requests.cpu | 250m | 8 | 3 |
| hive-lite/hive-lite | requests.memory | 0.2 GiB | 16.0 GiB | 2 |
| pac-tuna-os/pac-tuna-os | pods | 0 | 60 | 0 |
| pac-tuna-os/pac-tuna-os | requests.cpu | 0 | 44 | 0 |
| pac-tuna-os/pac-tuna-os | requests.memory | 0.0 GiB | 96.0 GiB | 0 |
| tuna-ci/runner-ceiling | pods | 3 | 14 | 21 |
| tuna-ci/runner-ceiling | requests.cpu | 6 | 28 | 21 |
| tuna-ci/runner-ceiling | requests.memory | 20.0 GiB | 82.0 GiB | 24 |

## PVCs

Highest use first.

| PVC | node | used GiB | size GiB | % | inodes % |
|---|---|---|---|---|---|
| tuna-ci/tuna-ci-24.04-runner-479r6-containers-root | karnataka | 667.0 | 915.8 | 73 | 21 |
| tuna-ci/tuna-ci-24.04-runner-479r6-containers-runner | karnataka | 667.0 | 915.8 | 73 | 21 |
| tuna-ci/tuna-ci-24.04-runner-479r6-work | karnataka | 667.0 | 915.8 | 73 | 21 |
| tuna-ci/tuna-iso-gpu-runner-b89tn-containers-root | karnataka | 665.3 | 915.8 | 73 | 21 |
| tuna-ci/tuna-iso-gpu-runner-b89tn-containers-runner | karnataka | 665.3 | 915.8 | 73 | 21 |
| tuna-ci/tuna-iso-gpu-runner-b89tn-work | karnataka | 665.3 | 915.8 | 73 | 21 |
| default-tenant/konflux-zot-data | karnataka | 660.1 | 915.8 | 72 | 21 |
| build-cache/sccache | bihar | 1083.3 | 1903.7 | 57 | 0 |
| registry-cache/zot-build-cache | bihar | 1083.3 | 1903.7 | 57 | 0 |
| registry-cache/zot-data | bihar | 1083.2 | 1903.7 | 57 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 447.5 | 1861.9 | 24 | 2 |
| hive-lite/reef-data-bihar | bihar | 447.5 | 1861.9 | 24 | 2 |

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

karnataka, from `headroom.log` at 2027-01-02T09:00:51Z.

| metric | value |
|---|---|
| disk_containerd_gib | 64.4 |
| disk_du_measured_at | 2027-01-02T06:24:35Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 67.9 |
| disk_kubelet_gib | 0.1 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 170.1 |
| disk_other_2_gib | 95.4 |
| disk_other_3_gib | 93.9 |
| disk_other_4_gib | 70.6 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 495.1 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 633.4 |
| mem_available_gib | 49.4 |
| node_bihar | cpu 4%, mem 9% |
| node_karnataka | cpu 22%, mem 51% |
| psi_io_some_avg10 | 0.01 |
| psi_mem_some_avg10 | 0.00 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 47 |
| var_free_gib | 192 |
| warnings | swap>=80% |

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

`bihar`: pod created 2027-01-02T08:47:00Z, phase Succeeded, pruner: Completed.

```text
gtk-office-suite-cache: 27712048 KiB used, cap 40 GiB, max age 7 d
gtk-office-suite-cache: 27712048 KiB after age prune
total delete failures: 0
total unmet caps: 0
```

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2027-01-02T08:00:30Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tunaOS | hosted-ubuntu 32421.1, self:runs-on=51954301733/runner=kvm-amd64 19889.0, hosted-ubuntu-arm 1614.1 | 94505 | 5556 | 0.1/5.0 | 8 | 90/6/0 | 0 | 1059 | 154.9/4.3 | 1.3 | 0.1/0.1 | 0.3/0.4 | 98/1/0/1 | 1020 | GitHub | job-min/d PaC 177, GitHub 46625, either 9308 |
| installer | hosted-ubuntu 23789.3, hosted-ubuntu-arm 700.9, self:tuna-iso-gpu 1.7 | 39026 | 10150 | 0.1/10.9 | 12 | 97/2/0 | 0 | 272 | 0.7/0.9 | 0.0 | 0.1/0.1 | 0.2/0.2 | 98/1/0/1 | 100 | split | job-min/d PaC 1426, GitHub 6284, either 16781 |
| escape-hatch | hosted-ubuntu 12173.5, hosted-windows 1814.5, hosted-macos 1057.6 | 21078 | 4239 | 0.1/5.7 | 5 | 95/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 27, GitHub 14517, either 1143 |
| gtk-office-suite | hosted-ubuntu 16560.5, hosted-ubuntu-arm 244.6 | 19588 | 3483 | 0.0/2.5 | 0 | 90/3/0 | 0 | 1690 | 1917.5/472.1 | 10.2 | 0.1/0.1 | 0.7/4.0 | 94/5/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 9814, either 6990 |
| tuna-desktop | hosted-ubuntu 16978.4 | 17504 | 3711 | 0.1/3.6 | 16 | 88/10/0 | 0 | - | -/- | - | -/- | -/- | - | 200 | GitHub | job-min/d PaC 88, GitHub 15410, either 1479 |
| ohio | hosted-ubuntu 5398.1, hosted-ubuntu-arm 735.9 | 6395 | 649 | 0.1/0.8 | 0 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 5764, either 369 |
| tunaos-packages | hosted-ubuntu 2537.1, hosted-ubuntu-arm 946.6, self:runs-on=52440329886/runner=chain-amd64 135.1 | 4776 | 1087 | 0.1/2.0 | 2 | 91/5/0 | 0 | 236 | 1.2/1.5 | 0.0 | 0.1/0.1 | 0.2/0.5 | 99/1/0/0 | 10 | split | job-min/d PaC 1, GitHub 1408, either 2518 |
| compass | hosted-ubuntu 3756.6, hosted-ubuntu-arm 151.6 | 4380 | 829 | 0.1/2.0 | 0 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 516, either 3391 |
| spindle | hosted-ubuntu 1870.8, hosted-ubuntu-arm 0.7 | 2391 | 524 | 0.1/2.5 | 13 | 93/2/0 | 0 | - | -/- | - | -/- | -/- | - | 250 | split | job-min/d PaC 116, GitHub 8, either 1746 |
| fisherman | hosted-ubuntu 1748.9, hosted-ubuntu-arm 23.5 | 2123 | 326 | 0.1/3.9 | 14 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1738, either 33 |
| [private] | hosted-ubuntu 1456.1, hosted-ubuntu-arm 3.4, hosted-macos 3.3 | 1558 | 294 | 0.1/0.8 | 30 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 2, GitHub 1453, either 6 |
| bootables | hosted-ubuntu 1181.0 | 1381 | 120 | 0.3/7.5 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 235, either 945 |
| tromso | hosted-ubuntu 888.3, self:runs-on=52558417555/runner=bst-amd64 11.3, self:runs-on=52597994930/runner=bst-amd64 7.1 | 1026 | 133 | 0.1/1.6 | 28 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 924, either 22 |
| hive-lite | hosted-ubuntu 789.4 | 875 | 94 | 0.2/2.3 | 29 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 789 |
| bootc-vdi | hosted-ubuntu 669.3, hosted-ubuntu-arm 6.4 | 699 | 52 | 0.1/1.2 | 0 | 64/21/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 674, either 1 |
| iso-builder | hosted-ubuntu 254.3, self:tuna-iso-gpu 114.4, hosted-windows 16.8 | 466 | 116 | 0.1/1.4 | 19 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 384, either 6 |
| docs | hosted-ubuntu 91.9, hosted-macos 9.1 | 351 | 203 | 0.1/3.4 | 7 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 2, GitHub 48, either 49 |
| tuta-unofficial-sdk | hosted-ubuntu 267.4 | 285 | 26 | 0.1/2.5 | 0 | 99/1/0 | 9 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 265, either 1 |
| athens | hosted-ubuntu 235.4 | 284 | 77 | 0.1/0.6 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 235, either 0 |
| remora | hosted-ubuntu 213.7 | 263 | 63 | 0.1/3.5 | 13 | 98/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 208, either 5 |
| brussels | hosted-ubuntu 124.1, self:runs-on=53168200980/runner=bst-amd64/image=ubuntu26-full-x64 5.0, self:runs-on=53155800688/runner=bst-amd64/image=ubuntu26-full-x64 4.6 | 254 | 69 | 0.2/5.9 | 16 | 97/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 148, either 11 |
| tacklebox | hosted-ubuntu 208.5, hosted-ubuntu-arm 0.8, hosted-macos 0.4 | 243 | 72 | 0.1/2.4 | 21 | 93/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 165, either 44 |
| ci | hosted-ubuntu 140.7, self:runs-on=51924081270/runner=konflux-amd64 8.6, self:runs-on=51945375582/runner=konflux-amd64 6.4 | 176 | 25 | 0.1/0.3 | 0 | 94/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 40, either 132 |
| bluefin-cli | hosted-ubuntu 96.6, hosted-windows 26.1, hosted-macos 10.1 | 173 | 146 | 0.1/0.4 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 122, either 9 |
| bst-image-template | hosted-ubuntu 164.1 | 172 | 39 | 0.1/0.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 163, either 0 |
| tuna-remote | hosted-ubuntu 148.6 | 170 | 43 | 0.1/0.7 | 0 | 87/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 120, either 27 |
| blueshell | hosted-ubuntu 139.9, hosted-ubuntu-arm 19.1 | 169 | 34 | 0.1/0.7 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 57, either 101 |
| tuna-auth | hosted-ubuntu 130.3 | 156 | 21 | 0.1/4.9 | 8 | 95/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 78, either 51 |
| mandelbrot | hosted-ubuntu 130.1 | 148 | 22 | 0.1/2.9 | 13 | 81/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 109, either 20 |
| tuna-system | hosted-ubuntu 97.6, hosted-ubuntu-arm 8.9 | 123 | 90 | 0.1/0.4 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 105, either 0 |
| passwords | hosted-ubuntu 48.3, hosted-ubuntu-arm 18.1 | 114 | 10 | 5.2/8.4 | 0 | 78/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 66 |
| tuna-mail | hosted-ubuntu 88.7 | 101 | 16 | 0.1/2.6 | 0 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 88 |
| gnome-extensions-store | hosted-ubuntu 60.4, hosted-ubuntu-arm 4.6 | 86 | 44 | 0.1/1.1 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 37, either 27 |
| proton-unofficial-sdk | hosted-ubuntu 21.8, hosted-ubuntu-arm 12.6 | 81 | 23 | 1.0/4.9 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 34 |
| valent | hosted-ubuntu 64.1, hosted-ubuntu-arm 9.9 | 79 | 16 | 0.1/1.1 | 0 | 63/35/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 52, either 21 |
| Tavern | hosted-ubuntu 31.9 | 63 | 39 | 0.1/3.0 | 9 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 24, either 7 |
| quickcast | hosted-ubuntu 33.0 | 53 | 20 | 0.2/3.0 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 32 |
| bst-ci | hosted-ubuntu 44.5 | 51 | 28 | 0.0/0.1 | 21 | 97/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 42, either 1 |
| .github | hosted-ubuntu 15.1 | 45 | 110 | 0.1/0.5 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 15 |
| homebrew-tap | hosted-ubuntu 34.0 | 39 | 46 | 0.1/0.2 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 30, either 3 |
