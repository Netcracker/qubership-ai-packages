I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and committed nothing.

The rename touches four files:
- `charts/catalog/values.yaml`
- `charts/catalog/values.schema.json`
- `charts/catalog/templates/deployment.yaml`
- `CHANGELOG.md`

Checks I ran:
- **Key reaches the render:** `--set cache.ttlSeconds=60` changes `CACHE_TTL_SECONDS` from `"300"` to `"60"`.
- **Schema:** `cache.ttlSeconds=0` fails with `at '/cache/ttlSeconds': minimum: got 0, want 1`.
- **`check-chart.mjs`:** it reports no findings (exit 0).

`cache.ttl` is not in `v1.4.0`; this PR adds it. No release has shipped the old name, so I added no guard for the removed key and no release note about the rename. The `Unreleased` changelog entry now names the new key. I left the `CACHE_TTL_SECONDS` environment variable as it was, because the application reads it and the name already carries the unit.

`--set cache.ttl=60` is still accepted and silently ignored, because the `cache` object isn't closed in the schema. That only matters if someone has already copied the old name from this branch. I didn't add `additionalProperties: false`, which would also reject unknown keys under `cache` that are valid today.

Message for the reviewer:

> Renamed `cache.ttl` to `cache.ttlSeconds` in `values.yaml`, `values.schema.json`, the deployment template and the changelog entry. The env var stays `CACHE_TTL_SECONDS`.
>
> `cache.ttl` was never in a release (`v1.4.0` doesn't have it), so there's no upgrade path to protect and no removed-key guard or release note is needed.
>
> I rendered with the default and with `--set cache.ttlSeconds=60`, and the env value moves from `"300"` to `"60"`. `ttlSeconds=0` still fails the schema `minimum: 1`. `check-chart.mjs` is clean.
