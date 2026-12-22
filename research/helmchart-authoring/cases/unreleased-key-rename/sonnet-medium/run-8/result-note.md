I've renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and haven't committed anything. The rename touches four files:

- `values.yaml`
- `values.schema.json`
- `templates/deployment.yaml`
- `CHANGELOG.md`

I checked it with `helm` and the skill's `check-chart.mjs`:

- **Rename takes effect:** rendering with `--set cache.ttlSeconds=42` changes `CACHE_TTL_SECONDS` from `"300"` to `"42"`. Nothing else differs between the two renders.
- **Schema:** `--set-json 'cache.ttlSeconds="2s"'` fails with `at '/cache/ttlSeconds': got string, want integer`.
- **Script:** `check-chart.mjs` reports no findings.
- **Leftovers:** no `cache.ttl` reference remains in the repo.

I didn't add a `fail` guard or a release note about a removed key. `cache.ttl` appears only in this unreleased commit, not in 1.4.0, so no installed values file can set the old name.

One problem was already in the PR, and I left it alone. `--set cache.ttlSeconds=null` renders `CACHE_TTL_SECONDS: "0"`, because the template turns an unset key into `0`. The application has its own TTL default, so the schema should probably allow null (`["integer", "null"]`). The template should then leave the env entry out when the key is unset. I can add that if you want it.

Message for the reviewer:

> Renamed `cache.ttl` to `cache.ttlSeconds` in `values.yaml`, `values.schema.json`, the Deployment template and the changelog. The env var is still `CACHE_TTL_SECONDS`. The old name was never in a release (1.4.0 has only `cache.size`), so there is no compatibility shim or removed-key guard. I checked that `--set cache.ttlSeconds=42` changes the rendered env value from 300 to 42, and that a non-integer value is rejected by the schema at `/cache/ttlSeconds`.
>
> Separate from the rename: `--set cache.ttlSeconds=null` currently renders `CACHE_TTL_SECONDS: "0"`. If the application has its own default TTL, the key should allow null and the template should omit the env entry when it is unset. Do you want that in this PR?
