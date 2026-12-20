#!/bin/sh
# Regenerate schemas/crds/ from the CRDs Flux ships (gotk-components.yaml),
# Kueue's vendored manifest, and the live PaC Repository and cert-manager
# Certificate/Issuer CRDs, after a Flux, Kueue, PaC or cert-manager upgrade.
# Needs yq, kubectl and kubeconform's openapi2jsonschema.py (pass its path
# as $1).
set -eu
cd "$(dirname "$0")/.."
conv=${1:?usage: $0 path/to/openapi2jsonschema.py}
tmp=$(mktemp -d)
yq 'select(.kind == "CustomResourceDefinition")' clusters/home/flux-system/gotk-components.yaml > "$tmp/flux.yaml"
yq 'select(.kind == "CustomResourceDefinition")' infrastructure/kueue/manifests-v*.yaml > "$tmp/kueue.yaml"
kubectl get crd repositories.pipelinesascode.tekton.dev -o yaml | yq 'del(.status, .metadata.managedFields)' > "$tmp/pac.yaml"
kubectl get crd certificates.cert-manager.io issuers.cert-manager.io -o yaml |
  yq '.items[] | del(.status, .metadata.managedFields) | split_doc' > "$tmp/cert-manager.yaml"
(cd "$tmp" && python3 "$conv" flux.yaml kueue.yaml pac.yaml cert-manager.yaml)
cp "$tmp"/*.json schemas/crds/
rm -rf "$tmp"
