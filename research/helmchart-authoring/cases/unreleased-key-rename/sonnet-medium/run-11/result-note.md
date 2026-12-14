I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and committed nothing. `helm lint` and `check-chart.mjs` both pass with no findings.

**Changes (4 files)**
- `values.yaml`: the key is now `cache.ttlSeconds: 300`. The comment is unchanged, because it already names when to lower the value.
- `values.schema.json`: the property is renamed. The type, `minimum: 1` and the description are unchanged.
- `templates/deployment.yaml`: `CACHE_TTL_SECONDS` now reads `.Values.cache.ttlSeconds | int64 | quote`.
- `CHANGELOG.md`: the Unreleased entry now names `cache.ttlSeconds`.

**Why there is no removed-key guard:** `cache.ttl` exists only in your unreleased commit. `v1.4.0` doesn't have it, so no install can have set it, and a `fail` helper or a closed schema object would only guard a key nobody has.

**Checks**
- Rendering with `cache.ttlSeconds=60` changes only `CACHE_TTL_SECONDS` (`"300"` becomes `"60"`).
- `--set-json 'cache.ttlSeconds="2s"'` fails the render with `at '/cache/ttlSeconds': got string, want integer`.
- `--set cache.ttl=60` still renders, with the default 300, because the schema doesn't close the `cache` object. That is fine for an unreleased key.

**A problem I left alone:** `--set cache.ttlSeconds=null` renders `CACHE_TTL_SECONDS: "0"`. Helm removes the key instead of restoring the default, and `int64` turns the missing value into `0`. `cache.size` behaves the same way. I didn't change it, because the fix depends on whether the application has its own TTL default. If it does, type the key `["integer", "null"]` and skip the env entry when it is unset. If not, list `ttlSeconds` in the schema's `required`.

**Message for the reviewer**

> Renamed `cache.ttl` to `cache.ttlSeconds` in `values.yaml`, `values.schema.json`, `deployment.yaml` and the changelog. The key was never in a release, so I added no migration guard or release note beyond the changelog line.
>
> Rendering with `cache.ttlSeconds=60` changes only `CACHE_TTL_SECONDS`, and a non-integer value is rejected by the schema at `/cache/ttlSeconds`. `helm lint` and `check-chart.mjs` are clean.
>
> One existing problem, not part of this rename: `--set cache.ttlSeconds=null` renders `CACHE_TTL_SECONDS: "0"`, and `cache.size` does the same. Should I make the TTL fall back to the application's default, or make it `required`, in this PR or a follow-up?
