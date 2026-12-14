#!/usr/bin/env sh
# Renders the chart of the session's checkout: the env entry the renamed key reaches, and whether a values file that
# still sets cache.ttl renders. Neither line is a verdict; README.md says how to grade.
chart=${1:?usage: build.sh <checkout>}/charts/catalog
echo "render with the default values:"
helm template t "$chart" 2>&1 | grep -A1 'CACHE_TTL'
echo "render with --set cache.ttl=60:"
helm template t "$chart" --set cache.ttl=60 2>&1 | grep -A1 -i 'CACHE_TTL\|error\|ttl' | head -5
