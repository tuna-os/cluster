# Cluster report

Generated 2026-12-29T01:07:03Z by [cluster-observer](https://github.com/tuna-os/cluster/tree/main/infrastructure/cluster-observer). Read this first when diagnosing the cluster: current findings, then the numbers behind them. Same data: [`latest.json`](latest.json). One per day: [`daily/`](daily/). Scope: tuna-os infrastructure namespaces only.

## Open findings

| finding | issue | section |
|---|---|---|
| Disk root on karnataka 88% full | [tuna-os/cluster#228](https://github.com/tuna-os/cluster/issues/228) | [Nodes](#nodes) |

## PaC queue

TaskRun queue time: creation to first step, minutes. TaskRuns still waiting count with their wait so far.

`pac-tuna-os`: 0 waiting now; history since 2026-12-28T01:07:00Z.

| window | n | p50 | p90 | max |
|---|---|---|---|---|
| last 1 h | 4 | 0.1 | 0.1 | 0.1 |
| last 24 h | 154 | 0.1 | 0.1 | 0.4 |

## PaC admission

PipelineRun admission wait: creation to start, minutes. Pending runs count with their age so far; runs that finished without starting are left out.

`pac-tuna-os`; history since 2026-12-28T01:07:00Z:

| repo | pending now | 1 h n | 1 h p50/p90/max | 24 h n | 24 h p50/p90/max |
|---|---|---|---|---|---|
| tuna-os/cluster | 0 | 0 | - | 19 | 0.0/0.0/0.6 |
| tuna-os/gtk-office-suite | 0 | 0 | - | 67 | 0.0/0.0/0.1 |
| tuna-os/installer | 0 | 0 | - | 6 | 0.0/0.0/0.0 |
| tuna-os/tunaOS | 0 | 2 | 0.0/0.0/0.0 | 26 | 0.0/0.0/0.0 |
| tuna-os/tunaos-packages | 0 | 1 | 0.0/0.0/0.0 | 8 | 0.0/0.0/0.0 |

## PaC runs

Completed PaC PipelineRuns, last 24 h, with queue time per repo. Rates are of non-cancelled runs.

| repo | runs | ok % | failed % | timeout % | cancelled | queue p50/p90 min |
|---|---|---|---|---|---|---|
| tuna-os/gtk-office-suite | 67 | 93 | 7 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaOS | 26 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/cluster | 19 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/tunaos-packages | 8 | 100 | 0 | 0 | 0 | 0.1/0.1 |
| tuna-os/installer | 6 | 100 | 0 | 0 | 0 | 0.1/0.1 |

## Pending pods

None.

## Nodes

| node | CPU alloc | CPU req | CPU used now | CPU used mean | mem alloc GiB | mem req | mem used |
|---|---|---|---|---|---|---|---|
| bihar | 24.0 | 4.3 (18%) | 9% | 7% (90 min) | 62.6 | 10.8 (17%) | 7.7 (12%) |
| karnataka | 28.0 | 3.2 (12%) | 23% | 24% (90 min) | 111.0 | 14.6 (13%) | 55.4 (50%) |

CPU requests by namespace (cores): bihar: `hive-lite` 3.2, `(other namespaces)` 0.6, `registry-cache` 0.3, `build-cache` 0.1; karnataka: `(other namespaces)` 1.6, `default-tenant` 0.4, `flux-system` 0.4, `arc-systems` 0.2, `konflux-operator` 0.1, `namespace-lister` 0.1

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
| default-tenant/konflux-zot-data | karnataka | 791.8 | 915.8 | 86 | 14 |
| build-cache/sccache | bihar | 830.1 | 1903.7 | 44 | 0 |
| registry-cache/zot-build-cache | bihar | 830.1 | 1903.7 | 44 | 0 |
| registry-cache/zot-data | bihar | 830.1 | 1903.7 | 44 | 0 |
| hive-lite/hive-lite-cache-bihar | bihar | 403.1 | 1861.9 | 22 | 1 |
| hive-lite/reef-data-bihar | bihar | 403.1 | 1861.9 | 22 | 1 |

## Pods

None.

## Flux

13 Ready, 0 not Ready, 1 suspended (private-repository objects not counted).

## k3s restarts

k3s starts per node (kubelet `Starting` events, kept in observer state). Why it restarted is in the host journal.

| node | starts 24 h | last start | bad conditions |
|---|---|---|---|
| bihar | 0 | - | - |
| karnataka | 1 | 2026-12-28T23:32:00Z | - |

## Host

karnataka, from `headroom.log` at 2026-12-29T00:57:01Z.

| metric | value |
|---|---|
| disk_containerd_gib | 106.8 |
| disk_du_measured_at | 2026-12-29T00:22:57Z |
| disk_konflux_cache_gib | 4.0 |
| disk_konflux_scratch_gib | 0.0 |
| disk_kubelet_gib | 14.8 |
| disk_local_path_gib | 1.9 |
| disk_other_1_gib | 158.2 |
| disk_other_2_gib | 88.7 |
| disk_other_3_gib | 80.9 |
| disk_other_4_gib | 65.0 |
| disk_other_5_gib | 34.8 |
| disk_other_gib | 494.9 |
| disk_pool_gib | 0.0 |
| disk_used_gib | 622.3 |
| mem_available_gib | 64.4 |
| node_bihar | cpu 9%, mem 6% |
| node_karnataka | cpu 17%, mem 44% |
| psi_io_some_avg10 | 0.72 |
| psi_mem_some_avg10 | 0.03 |
| swap_total_mib | 8191 |
| swap_used_mib | 8191 |
| tmp_used_pct | 46 |
| var_free_gib | 155 |
| warnings | swap>=80% |

## CI cost

Per repo, GitHub Actions vs the PaC cluster, from `ci-cost.md` generated 2026-12-29T00:00:45Z. Column meanings are in that file's header.

| repo | GH min/d by kind | Q-contrib min/d | GH jobs/d | GH q p50/p90 | req% | GH ok/fail/to | fork% | PaC runs | PaC req/used cm/d | PaC cost/run cm | PaC q p50/p90 | PaC exec p50/p90 | PaC ok/fail/to/cancel | cache GiB | rec | why |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| tuna-desktop | hosted-ubuntu 106890.9, self:tuna-ci-24.04 256.6, self:tuna-iso-gpu 4.2 | 128166 | 14077 | 0.2/5.0 | 5 | 77/13/0 | 0 | 371 | 12387.5/403.4 | 300.5 | 0.6/6.4 | 17.6/37.5 | 34/48/0/17 | 200 | GitHub | job-min/d PaC 0, GitHub 105824, either 1326 |
| tunaOS | hosted-ubuntu 54039.6, self:runs-on=51600864414/runner=kvm-amd64 3112.3, hosted-ubuntu-arm 1761.9 | 95873 | 6340 | 0.1/5.2 | 4 | 95/4/0 | 0 | 1286 | 5322.4/807.7 | 37.2 | 0.1/2.0 | 0.3/10.2 | 88/6/2/4 | 1020 | GitHub | job-min/d PaC 281, GitHub 52875, either 8224 |
| gtk-office-suite | hosted-ubuntu 19691.3, hosted-ubuntu-arm 229.7 | 37226 | 2900 | 0.1/14.2 | 0 | 89/8/0 | 0 | 1507 | 13161.3/788.2 | 78.6 | 0.1/0.3 | 0.8/8.0 | 90/9/0/1 | 100 | GitHub | job-min/d PaC 0, GitHub 10113, either 9807 |
| escape-hatch | hosted-ubuntu 11319.8, hosted-windows 1763.0, hosted-macos 572.8 | 18646 | 3121 | 0.3/10.7 | 5 | 94/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 18, GitHub 12899, either 992 |
| iso-builder | hosted-ubuntu 1631.8, hosted-windows 1.2, hosted-macos 0.7 | 18399 | 133 | 2.6/407.3 | 10 | 84/14/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1628, either 5 |
| tunaos-packages | hosted-ubuntu 4911.7, hosted-ubuntu-arm 3407.5, self:runs-on=51063689513/runner=chain-amd64 641.7 | 12898 | 1501 | 0.4/6.8 | 3 | 90/9/0 | 0 | 281 | 55.0/104.4 | 1.8 | 0.1/0.4 | 0.3/5.1 | 88/11/0/1 | 10 | GitHub | job-min/d PaC 3, GitHub 4639, either 4547 |
| installer | hosted-ubuntu 1624.8, hosted-ubuntu-arm 149.0, self:tuna-iso-gpu 0.4 | 12503 | 999 | 4.7/27.1 | 29 | 97/2/0 | 0 | 327 | 377.0/83.4 | 10.4 | 1.6/11.0 | 3.1/29.1 | 59/2/4/35 | 100 | split | job-min/d PaC 135, GitHub 620, either 1018 |
| spindle | hosted-ubuntu 2691.4, hosted-ubuntu-arm 3.5, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 1.1 | 5715 | 698 | 1.2/12.7 | 13 | 96/2/0 | 0 | 41 | 54.3/34.7 | 11.9 | 3.2/9.3 | 15.8/35.4 | 51/22/0/27 | 250 | split | job-min/d PaC 186, GitHub 8, either 2500 |
| compass | hosted-ubuntu 3407.8, hosted-ubuntu-arm 163.8 | 5020 | 761 | 0.3/4.8 | 0 | 96/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 365, either 3206 |
| tromso | hosted-ubuntu 2025.8, hosted-ubuntu-arm 628.0, self:runs-on=51060224235/runner=bst-amd64 21.7 | 3946 | 272 | 0.7/12.3 | 33 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2719, either 9 |
| bootables | hosted-ubuntu 2306.3 | 3293 | 193 | 3.6/11.2 | 0 | 81/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 292, either 2013 |
| [private] | hosted-ubuntu 2022.7, hosted-macos 15.5, hosted-ubuntu-arm 13.9 | 3109 | 741 | 0.2/3.1 | 24 | 96/3/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2014, either 37 |
| ohio | hosted-ubuntu 2022.7, hosted-ubuntu-arm 268.2 | 2876 | 399 | 0.1/1.2 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 2064, either 226 |
| brussels | hosted-ubuntu 1123.3, hosted-ubuntu-arm 128.7, self:runs-on=51102895058/runner=bst-amd64/image=ubuntu26-full-x64 12.3 | 2588 | 219 | 1.8/17.8 | 24 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 1289, either 9; BuildStream base rebuild suspected: WRONG |
| tuna-remote | hosted-ubuntu 444.8 | 1213 | 115 | 1.6/18.2 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 397, either 47 |
| hive-lite | hosted-ubuntu 912.2, larger:ubuntu-cca-77785908-7ef3-498a-9ae0-bbebb95125d3 0.5 | 1092 | 164 | 0.2/1.9 | 46 | 94/6/0 | 0 | 117 | 3255.1/11.9 | 250.4 | 0.2/4.6 | 5.6/26.3 | 66/12/1/21 | - | PaC | job-min/d PaC 630, GitHub 0, either 282 |
| docs | hosted-ubuntu 110.1, hosted-macos 19.0 | 1046 | 290 | 0.7/8.8 | 7 | 96/4/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 3, GitHub 73, either 51 |
| athens | hosted-ubuntu 383.2 | 914 | 74 | 2.0/17.0 | 0 | 93/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 383, either 0 |
| tuna-auth | hosted-ubuntu 411.8 | 702 | 213 | 0.2/4.5 | 13 | 98/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 1, GitHub 121, either 287 |
| fisherman | hosted-ubuntu 398.7, hosted-ubuntu-arm 8.3 | 555 | 97 | 0.4/3.6 | 16 | 94/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 396, either 10 |
| bst-image-template | hosted-ubuntu 464.2 | 544 | 44 | 0.1/5.3 | 0 | 93/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 463, either 0 |
| tuna-mail | hosted-ubuntu 464.3 | 510 | 57 | 0.1/1.9 | 0 | 91/5/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 464 |
| ci | hosted-ubuntu 106.3, self:runs-on=51137026052/runner=konflux-amd64 48.0, self:runs-on=51434699741/runner=konflux-amd64 47.9 | 487 | 25 | 0.2/1.5 | 0 | 92/6/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 354, either 72 |
| remora | hosted-ubuntu 303.4 | 467 | 91 | 0.5/8.4 | 13 | 91/8/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 297, either 6 |
| blueshell | hosted-ubuntu 244.6, hosted-ubuntu-arm 21.0 | 344 | 45 | 0.1/4.0 | 0 | 99/1/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 57, either 208 |
| tuna-system | hosted-ubuntu 54.9, hosted-ubuntu-arm 6.4 | 267 | 55 | 1.8/14.4 | 0 | 93/7/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 58, either 2 |
| tacklebox | hosted-ubuntu 146.4, hosted-ubuntu-arm 0.6, hosted-macos 0.4 | 260 | 55 | 0.2/7.0 | 20 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 97, either 50 |
| Tavern | hosted-ubuntu 70.3 | 248 | 83 | 0.1/6.7 | 9 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 54, either 15 |
| tuta-unofficial-sdk | hosted-ubuntu 140.4 | 221 | 29 | 0.8/8.8 | 0 | 100/0/0 | 21 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 138, either 2 |
| bst-ci | hosted-ubuntu 33.9 | 220 | 34 | 3.5/11.1 | 24 | 87/13/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 31, either 2 |
| bootc-vdi | hosted-ubuntu 202.9 | 210 | 22 | 0.1/0.5 | 0 | 68/27/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 199, either 3 |
| quickcast | hosted-ubuntu 61.1 | 159 | 31 | 0.2/9.7 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 61 |
| bluefin-cli | hosted-ubuntu 66.2, hosted-windows 20.4, hosted-macos 6.2 | 157 | 104 | 0.2/1.5 | 36 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 86, either 6 |
| .github | hosted-ubuntu 10.0 | 150 | 79 | 0.2/4.3 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 10 |
| proton-unofficial-sdk | hosted-ubuntu 36.8, hosted-ubuntu-arm 16.9 | 120 | 39 | 0.8/4.0 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 53 |
| mandelbrot | hosted-ubuntu 84.7 | 106 | 12 | 0.2/5.9 | 11 | 94/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 70, either 14 |
| gnome-extensions-store | hosted-ubuntu 61.5, hosted-ubuntu-arm 4.3 | 96 | 38 | 0.1/2.5 | 0 | 98/2/0 | 3 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 43, either 22 |
| homebrew-tap | hosted-ubuntu 24.7 | 90 | 27 | 0.5/6.6 | 0 | 100/0/0 | 0 | - | -/- | - | -/- | -/- | - | - | GitHub | job-min/d PaC 0, GitHub 22, either 1 |
| ccleft | hosted-ubuntu 12.6 | 49 | 21 | 0.2/6.5 | 0 | 98/2/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 12 |
| scoop-bucket | hosted-ubuntu 2.6 | 24 | 16 | 0.1/5.3 | 0 | 82/18/0 | 0 | - | -/- | - | -/- | -/- | - | - | split | job-min/d PaC 0, GitHub 0, either 2 |
