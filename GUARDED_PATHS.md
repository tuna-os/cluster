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
| `personal/**` | James's personal services: Life Hub, Stalwart (SSO), home-proxy. Data and identity. |
| `apps/beeper-mcp/**` | Beeper Server holds James's Beeper session; it can read and send his messages. |
| `apps/corral-web/**` | Cluster-wide VM-control RBAC, and the web UI is exposed on the tailnet (Tailscale Ingress and proxy). |
| `clusters/**` | Flux itself (`clusters/home/flux-system/`), and which layers Flux manages, with `suspend` and `prune` per layer. |
| `components/**` | `adopt-safe`: the Merge and no-prune annotations that keep Flux from restarting workloads or deleting state. |
| `infrastructure/tekton-config/**` | Cluster-wide Tekton pod defaults for PaC and Konflux: node placement (the bihar taint toleration). |
| `infrastructure/registry-cache/node-mirror.yaml` | The NodePort 30500 every node's containerd pulls images through. |
| `.sops.yaml`, `**/*.sops.yaml` | SOPS recipients and encrypted Secrets. |
| `.tekton/**`, `scripts/**`, `.gitleaks.toml` | The required check itself and the secret scan. |
| `.github/**`, `GUARDED_PATHS.md` | This policy. |

Not in this repository at all, and so out of reach of any pull request:
host-level config (k3s `config.yaml`, `registries.yaml`, firewall scripts,
taints and node labels) stays in `hanthor/dotfiles` `home-k3s/`; Secrets'
plaintext values stay in the cluster.
