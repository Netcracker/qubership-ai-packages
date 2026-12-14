I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and didn't commit. `helm lint` passes and `check-chart.mjs` reports no findings.

I changed four places:
- `values.yaml`: the key.
- `values.schema.json`: the key.
- `deployment.yaml`: the template reference. The container env var stays `CACHE_TTL_SECONDS`.
- `CHANGELOG.md`: the Unreleased entry.

To check that the new key reaches the manifest, I rendered the chart at the default and with `--set cache.ttlSeconds=60`. The only difference is `CACHE_TTL_SECONDS` going from `"300"` to `"60"`. No other file refers to the old key.

`cache.ttl` was never in a release, because 1.4.0 only has `cache.size`. So I added no removed-key guard and no upgrade note. Any values file that still sets `cache.ttl` is silently ignored, because the `cache` schema object isn't closed. That only affects anyone who has been running this branch.

Message for the reviewer:

> Renamed `cache.ttl` to `cache.ttlSeconds` in `values.yaml`, `values.schema.json`, the Deployment template and the CHANGELOG entry. The container env var is still `CACHE_TTL_SECONDS`. `cache.ttl` isn't in any release (1.4.0 only has `cache.size`), so there is no migration or removed-key guard. I rendered the chart at the default and with `cache.ttlSeconds=60`, and the only difference is that env value. `helm lint` and `check-chart.mjs` are clean.
