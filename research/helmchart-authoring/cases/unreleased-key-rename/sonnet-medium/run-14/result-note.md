I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and committed nothing.

**Files changed**
- `charts/catalog/values.yaml`: `ttlSeconds: 300`. The comment is unchanged.
- `charts/catalog/values.schema.json`: the property is now `ttlSeconds`, with the same type, minimum and description.
- `charts/catalog/templates/deployment.yaml`: `CACHE_TTL_SECONDS` reads `.Values.cache.ttlSeconds | int64 | quote`.
- `CHANGELOG.md`: the Unreleased entry names `cache.ttlSeconds`.

**Checks**
- `helm lint` passes, and `check-chart.mjs` reports no findings.
- Rendering with `cache.ttlSeconds=60` changes only `CACHE_TTL_SECONDS`, from `"300"` to `"60"`.
- `--set-json 'cache.ttlSeconds="2s"'` fails the schema with `at '/cache/ttlSeconds': got string, want integer`.
- `--set cache.ttl=5` is now silently ignored, and the default `"300"` renders.

**Message for the reviewer**

> Renamed `cache.ttl` to `cache.ttlSeconds` in `values.yaml`, `values.schema.json`, the `CACHE_TTL_SECONDS` env entry in `deployment.yaml` and the changelog entry. The env variable name is unchanged.
>
> I added no removed-key guard and no upgrade note. `cache.ttl` exists only in this unreleased commit, because 1.4.0 has no such key, so no released values file can set it.
>
> Checked: `helm lint` passes, `check-chart.mjs` is clean, and setting `cache.ttlSeconds=60` changes only the `CACHE_TTL_SECONDS` entry. A string value fails the schema naming `/cache/ttlSeconds`.
>
> A question on code this PR adds, which I left alone because it is outside the rename. `--set cache.ttlSeconds=null` renders `CACHE_TTL_SECONDS: "0"`. Helm drops the null key before the schema runs, so the `minimum: 1` check never sees it, and `int64` turns the missing key into 0. `cache.size` behaves the same way, giving `"0"`. If the application has its own default TTL, the key should be typed `["integer", "null"]` and the env entry left out when it is unset. If it doesn't, the key should be `required` so the render fails naming it. Which do you prefer? I can add either, with a render test for the null case.
