I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and committed nothing.

**Changes**
- `charts/catalog/values.yaml`: the key is now `ttlSeconds`. The default is still 300 and the comment is unchanged.
- `charts/catalog/values.schema.json`: the property is now `ttlSeconds`, with the same type, minimum and description.
- `charts/catalog/templates/deployment.yaml`: `CACHE_TTL_SECONDS` now reads `.Values.cache.ttlSeconds`.
- `CHANGELOG.md`: the Unreleased entry now names `cache.ttlSeconds`.

**Checks**
- Nothing is left that still refers to `cache.ttl`.
- Rendering with `--set cache.ttlSeconds=60` changes only `CACHE_TTL_SECONDS`, from `"300"` to `"60"`, so the key reaches the manifest.
- `--set-json 'cache.ttlSeconds="abc"'` fails with `at '/cache/ttlSeconds': got string, want integer`.
- `check-chart.mjs` finds nothing and exits 0, and `helm lint` passes.

I added no guard for the old key, because `cache.ttl` only exists in this unreleased commit and the 1.4.0 chart never had it. The only possible leftover is someone who tried the branch build, and for them the default 300 applies silently.

One gap I left alone because it isn't part of the rename: the schema doesn't list `ttlSeconds` in `required`. A values file that sets it to `null` would render `CACHE_TTL_SECONDS="0"`, because `int64` turns a missing value into 0. If 0 isn't a valid TTL, that needs its own fix.

**Message for the reviewer**

> Renamed `cache.ttl` to `cache.ttlSeconds` in `values.yaml`, the schema, the Deployment template and the changelog entry. `cache.ttl` was never in a release (it isn't in 1.4.0), so I added no fail-on-old-key guard and no upgrade note. I checked that setting `cache.ttlSeconds` changes only `CACHE_TTL_SECONDS` in the render and that a non-integer value is rejected by the schema at `/cache/ttlSeconds`. `helm lint` and `check-chart.mjs` are clean. Not changed here: `ttlSeconds` isn't `required`, so `--set cache.ttlSeconds=null` renders `"0"`. Tell me if you want that tightened in this PR.
