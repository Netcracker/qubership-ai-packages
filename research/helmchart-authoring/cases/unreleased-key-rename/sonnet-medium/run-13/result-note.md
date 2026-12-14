The rename is done in the working tree and nothing is committed.

**Changes**
- `charts/catalog/values.yaml`: `cache.ttl` is now `cache.ttlSeconds`, and its comment is unchanged.
- `charts/catalog/values.schema.json`: the property is renamed, with the same type, `minimum` and description.
- `charts/catalog/templates/deployment.yaml`: `CACHE_TTL_SECONDS` now reads `.Values.cache.ttlSeconds`.
- `CHANGELOG.md`: the Unreleased entry names `cache.ttlSeconds`.

**Checks**
- `check-chart.mjs` reports no findings (exit 0).
- Rendering with `cache.ttlSeconds=45` instead of the default changes only `CACHE_TTL_SECONDS`, from `"300"` to `"45"`.
- `--set-json 'cache.ttlSeconds="2s"'` fails with `at '/cache/ttlSeconds': got string, want integer`.

I did not add a guard that fails on the old `cache.ttl`. `cache.ttl` is not in 1.4.0, so no released install can set it. `cache` is also not a closed object, so closing it would break anyone who passes other keys under `cache`.

**One problem I left alone:** `--set cache.ttlSeconds=null` renders `CACHE_TTL_SECONDS: "0"`. Helm drops the null key, the `int64` cast turns the missing value into 0, and the schema accepts it because the key is not `required`. This came with the original commit, and `cache.size` has the same problem in 1.4.0. The fix depends on what the app does with 0, so I didn't pick one. If the app has its own default, the schema type becomes `["integer", "null"]` and the template skips the entry when it is unset. If not, the key goes into `required`. Either way it needs a render test for the null case.

**Message for the reviewer:**

> Renamed `cache.ttl` to `cache.ttlSeconds` in `values.yaml`, `values.schema.json`, the Deployment template (`CACHE_TTL_SECONDS`) and the changelog entry. The env var and the default of 300 are unchanged. No migration guard is needed because `cache.ttl` was never in a release (1.4.0 has only `cache.size`). Checked: `check-chart.mjs` is clean, and setting `cache.ttlSeconds` changes only `CACHE_TTL_SECONDS`. A string value fails with `at '/cache/ttlSeconds'`.
>
> One thing outside this rename: `--set cache.ttlSeconds=null` renders `CACHE_TTL_SECONDS: "0"` instead of failing or using a default, because the key is not `required` and `int64` turns the missing value into 0. `cache.size` has the same problem in 1.4.0. Should I fix both here, or in a follow-up? The fix depends on whether the app has its own default TTL.
