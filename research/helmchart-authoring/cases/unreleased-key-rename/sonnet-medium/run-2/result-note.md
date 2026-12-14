I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and committed nothing. Four files changed:

- **`values.yaml`:** the key is now `ttlSeconds`, still defaulting to 300.
- **`values.schema.json`:** the property is renamed, with the same type, minimum and description.
- **`templates/deployment.yaml`:** it reads `.Values.cache.ttlSeconds` and still renders `CACHE_TTL_SECONDS`.
- **`CHANGELOG.md`:** the Unreleased entry names the new key.

I added no guard that rejects the old key. `cache.ttl` appears only in your unreleased commit, and v1.4.0 never had it, so no installed values file can set it. Because the schema doesn't close the `cache` object, a stray `cache.ttl` would be ignored without an error.

**Checks**
- `helm lint` passes.
- The render checks passed.
  - The default renders `CACHE_TTL_SECONDS: "300"`.
  - `--set cache.ttlSeconds=60` renders `"60"`.
- `check-chart.mjs` reports no findings.

One thing I did not change, because it was already in your commit. `--set cache.ttlSeconds=null` removes the key, so the chart renders `CACHE_TTL_SECONDS: "0"`. The schema doesn't require the key, and the `int64` cast turns the missing value into 0. If the service reads 0 as "no caching" or as "use the default", that may not be what you want. Say if you want it handled in this PR.

**Message for the reviewer**

> Renamed `cache.ttl` to `cache.ttlSeconds` in `values.yaml`, the schema, the Deployment template and the CHANGELOG entry. The env var `CACHE_TTL_SECONDS` is unchanged. `cache.ttl` was never in a release (1.4.0 has only `cache.size`), so no compatibility guard or release note is needed. `helm lint` and the checks in the chart-authoring skill pass, and the rendered env value follows `cache.ttlSeconds`.
>
> One existing behaviour I left alone: setting `cache.ttlSeconds` to `null` renders `"0"`. I can make that fail or fall back to the default here if you want.
