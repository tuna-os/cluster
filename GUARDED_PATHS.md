# Guarded paths

A change that touches any path below needs a person to approve and merge it.
Agents may open pull requests for them but must not merge them. Everything
else (CI and build infrastructure) may be merged as soon as the required check
"Pipelines as Code CI / cluster-validate" passes.

GitHub enforces this list through [`.github/CODEOWNERS`](.github/CODEOWNERS)
and the `main` ruleset ("Require review from Code Owners"). Keep the two files
in step: a path added here must be added there in the same pull request.

| Path | Why |
|---|---|
| `clusters/**` | Flux itself (`clusters/home/flux-system/`), which layers Flux manages (`suspend`, `prune`), and the entry point to the private personal-services repository. |
| `components/**` | `adopt-safe`: the Merge and no-prune annotations that keep Flux from restarting workloads or deleting state. |
| `infrastructure/tekton-config/**` | Cluster-wide Tekton pod defaults for PaC and Konflux: node placement (the bihar taint toleration). |
| `infrastructure/konflux-config/**` | The `Konflux` CR, which drives the whole operator-managed Konflux install. |
| `infrastructure/registry-cache/node-mirror.yaml` | The NodePort 30500 every node's containerd pulls images through. |
| `.sops.yaml`, `**/*.sops.yaml` | SOPS recipients and encrypted Secrets. |
| `.tekton/**`, `scripts/**`, `.gitleaks.toml` | The required check itself and the secret scan. |
| `.github/**`, `GUARDED_PATHS.md` | This policy. |

Not guarded, on purpose: `reports/**`. It is bot-written: cluster-observer
(`infrastructure/cluster-observer/`) rewrites `reports/latest.md`,
`latest.json` and `daily/` through its own pull request from branch
`cluster-observer/report`, and squash-merges it once the required check
passes. The observer refuses to merge that PR if it touches anything outside
`reports/`. Do not add `reports/` to CODEOWNERS: a required review would stop
the report.

James's personal services are not in this repository: they are in the
private `hanthor/home-cluster`, where every change is person-merged.

Not in this repository at all, and so out of reach of any pull request:
host-level config (k3s `config.yaml`, `registries.yaml`, firewall scripts,
taints and node labels) stays in `hanthor/dotfiles` `home-k3s/`; Secrets'
plaintext values stay in the cluster.
