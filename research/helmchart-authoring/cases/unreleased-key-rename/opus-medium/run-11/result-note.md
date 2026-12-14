I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and committed nothing. The checkout is a detached HEAD at your PR commit `3f8de35`, not a local `feat/cache-ttl` branch, so the edits sit on top of that commit.

**Changed (one line in each file):**
- `charts/catalog/values.yaml`: `ttl: 300` → `ttlSeconds: 300`. The comment stays as it was, since it already says "Seconds".
- `charts/catalog/values.schema.json`: the property is renamed; its type, `minimum: 1` and description are unchanged.
- `charts/catalog/templates/deployment.yaml`: reads `.Values.cache.ttlSeconds`. The environment variable was already `CACHE_TTL_SECONDS`.
- `CHANGELOG.md`: the Unreleased entry names `cache.ttlSeconds`.

**Checks run:**
- `helm lint` passes, and the skill's `check-chart.mjs` reports nothing, both before and after the change.
- A render with the default and one with `--set cache.ttlSeconds=60` differ only at the `CACHE_TTL_SECONDS` value: `"300"` against `"60"`.
- `ttlSeconds: 1000000` in a values file renders `"1000000"`, not `1e+06`.
- The schema rejects `"2s"` (`at '/cache/ttlSeconds': got string, want integer`) and `0` (`minimum: got 0, want 1`).

**No removed-key guard, on purpose.** Version 1.4.0 never had `cache.ttl`, so no installed release's values file sets it. Without a guard, a stray `cache.ttl` is silently ignored and the default 300 applies. I checked that this is what happens.

**Open question, not changed (it came with the PR, and the rename doesn't change it):** `--set cache.ttlSeconds=null` removes the key, so the schema's `minimum` never sees it, and the template renders `CACHE_TTL_SECONDS="0"`. `cache.size` has done the same since 1.4.0. The right fix depends on the application:
- **The application has its own default:** type the key `["integer","null"]` and leave the env entry out when it is unset.
- **It needs the value:** add `"required": ["ttlSeconds"]` under `cache`.

Tell me which applies and I'll make it.

**Message for the reviewer:**

> Renamed `cache.ttl` to `cache.ttlSeconds` in `values.yaml`, `values.schema.json`, the Deployment template and the changelog entry; the env var was already `CACHE_TTL_SECONDS`. The key never shipped (1.4.0 doesn't have it), so I added no guard for the old name. Checked with `helm lint`, a default-vs-override render diff (only `CACHE_TTL_SECONDS` changes), and schema rejection of `"2s"` and `0`. One thing I noticed and left as it was: setting the key to `null` renders `"0"` (same for `cache.size` since 1.4.0). Should the app's own default apply there, or should the chart require the value? I'm happy to fix it here or in a follow-up.
