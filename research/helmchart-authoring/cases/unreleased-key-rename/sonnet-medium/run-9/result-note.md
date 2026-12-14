I've renamed the key in the working tree and haven't committed anything. The last check I ran also turned up a null problem that was already in your commit.

**What changed** (4 files):
- `values.yaml`: `cache.ttl` is now `cache.ttlSeconds`.
- `values.schema.json`: the property is now `ttlSeconds`.
- `templates/deployment.yaml`: the `CACHE_TTL_SECONDS` env var now reads `.Values.cache.ttlSeconds`.
- `CHANGELOG.md`: the Unreleased entry now names `cache.ttlSeconds`.

I added no guard for the old name. `cache.ttl` appears only in your unreleased commit and not in v1.4.0, so no install can have it set.

**Checks:**
- **Default render:** it gives `CACHE_TTL_SECONDS: "300"`.
- **Rendering twice:** `--set cache.ttlSeconds=60` changes only that env value, so the key reaches the manifest.
- **Wrong type:** `--set-json 'cache.ttlSeconds="2s"'` fails with ``at '/cache/ttlSeconds': got string, want integer``.
- **`check-chart.mjs`:** it exits 0 with no findings.
- **Setting the key to null:** `--set cache.ttlSeconds=null` renders `"0"`. The old `cache.ttl=null` did the same on the base commit, so the rename didn't cause it. A TTL of 0 is probably not what an operator wants. Fixing it means typing the key as `["integer", "null"]` and omitting the env entry when it is unset. I left it out of this rename.

**Message for the reviewer:**

> Renamed `cache.ttl` to `cache.ttlSeconds` in `values.yaml`, the schema, the Deployment template and the changelog. I did not add a removed-key guard or a release note for the old name: `cache.ttl` was never in a release (v1.4.0 has only `cache.size`), so no existing values file can set it. With the default values the render still gives `CACHE_TTL_SECONDS: "300"`, setting `ttlSeconds` changes that env value, and a non-integer value is rejected by the schema at `/cache/ttlSeconds`. `check-chart.mjs` reports nothing.
>
> One issue was already in the original commit and I left it alone: `--set cache.ttlSeconds=null` renders `CACHE_TTL_SECONDS: "0"`. If you want null to mean "use the application's default", I'll make a follow-up change that types the key `["integer", "null"]` and omits the env entry when it is unset.
