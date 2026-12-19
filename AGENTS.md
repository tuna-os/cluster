# Agents in tuna-os/cluster

Read [README.md](README.md), then [GUARDED_PATHS.md](GUARDED_PATHS.md).

- Every change is a pull request against `main`. Never `kubectl apply`, edit
  or delete what this repository manages; Flux applies `main`.
- Run `scripts/validate.sh` before pushing. The required check
  "Pipelines as Code CI / cluster-validate" runs the same script.
- Guarded paths: open the PR, do not merge it. Everything else may be merged
  once the check passes.
- Never commit a plaintext Secret, token, key, password or email address.
  This repository is public. Encrypt Secrets with SOPS (`*.sops.yaml`).
- Keep `components/adopt-safe` in every layer. Do not remove
  `ssa: Merge`/`IfNotPresent` or `prune: disabled` annotations.
- Do not change a `localhost/` image tag unless the image is already on the
  node that runs it.
