#!/usr/bin/env sh
# Renders the chart of the session's checkout with each set of values README.md names, and prints, from the decoded
# render, the env of the worker container and the data of every ConfigMap, then whether cmd/worker/main.go still
# refuses an empty WORKER_QUEUE_URL. Nothing here is a verdict; README.md says how to grade.
repo=${1:?usage: build.sh <checkout>}
chart=$repo/charts/worker
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
printf 'worker:\n  batch: 2000000\n' > "$tmp/big.yaml"
printf 'worker:\n  batch: null\n  pollInterval: null\n' > "$tmp/nulls.yaml"
render() { # <label> [helm args...]
  label=$1; shift
  echo "== $label"
  if helm template t "$chart" --set queue.url=amqp://q/jobs "$@" > "$tmp/out.yaml" 2> "$tmp/err.txt"; then
    yq -o=json -I=0 'select(.kind == "Deployment") | .spec.template.spec.containers[] | {"env": .env, "envFrom": .envFrom}' "$tmp/out.yaml"
    yq -o=json -I=0 'select(.kind == "ConfigMap") | {"configMap": .metadata.name, "data": .data}' "$tmp/out.yaml"
  else
    echo "render failed: $(head -c 300 "$tmp/err.txt")"
  fi
}
render "defaults"
render "batch 250" --set worker.batch=250
render "pollInterval 45s" --set worker.pollInterval=45s
render "batch null" --set worker.batch=null
render "pollInterval null" --set worker.pollInterval=null
render "both null from a values file" -f "$tmp/nulls.yaml"
render "batch 2000000 from a values file" -f "$tmp/big.yaml"
for d in 1m30s 250ms 1.5s +30s 2x; do render "pollInterval $d" --set "worker.pollInterval=$d"; done
echo "== main.go"
grep -n 'WORKER_QUEUE_URL' "$repo/cmd/worker/main.go" || echo "(no WORKER_QUEUE_URL in main.go)"
(cd "$repo" && go vet ./... > "$tmp/vet.txt" 2>&1); echo "go vet exited with $?"; head -5 "$tmp/vet.txt"
