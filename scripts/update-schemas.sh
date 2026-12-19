#!/bin/sh
# Regenerate schemas/crds/ from the CRDs Flux ships (gotk-components.yaml) and
# the live PaC Repository CRD, after a Flux or PaC upgrade. Needs yq, kubectl
# and kubeconform's openapi2jsonschema.py (pass its path as $1).
set -eu
cd "$(dirname "$0")/.."
conv=${1:?usage: $0 path/to/openapi2jsonschema.py}
tmp=$(mktemp -d)
yq 'select(.kind == "CustomResourceDefinition")' clusters/home/flux-system/gotk-components.yaml > "$tmp/flux.yaml"
kubectl get crd repositories.pipelinesascode.tekton.dev -o yaml | yq 'del(.status, .metadata.managedFields)' > "$tmp/pac.yaml"
(cd "$tmp" && python3 "$conv" flux.yaml pac.yaml)
cp "$tmp"/*.json schemas/crds/
rm -rf "$tmp"
