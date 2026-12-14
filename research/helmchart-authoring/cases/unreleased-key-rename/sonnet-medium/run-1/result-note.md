I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and haven't committed anything.

The rename touches four files:
- `charts/catalog/values.yaml`
- `charts/catalog/values.schema.json`
- `charts/catalog/templates/deployment.yaml`
- `CHANGELOG.md`

**Checks**
- `helm lint` passes.
- `check-chart.mjs` reports no findings.
- With the default values, `CACHE_TTL_SECONDS` renders `"300"`.
- With `--set cache.ttlSeconds=60`, it renders `"60"`.
- `--set cache.ttlSeconds=0` fails on the schema's `minimum: 1`, with the error naming `/cache/ttlSeconds`.

**Old key not guarded.** `--set cache.ttl=60` is now accepted and ignored, and `CACHE_TTL_SECONDS` renders `"300"`. I added no guard or schema closing for it. `cache.ttl` exists only on this branch, because v1.4.0 doesn't have it. No released install can have set it, so there is nothing to break.

Message for the reviewer:

> Renamed `cache.ttl` to `cache.ttlSeconds` in `values.yaml`, the schema, the Deployment template and the changelog. The rendered env var is unchanged (`CACHE_TTL_SECONDS`).
>
> I did not add a fail-on-old-key guard. `cache.ttl` was never in a release (v1.4.0 has only `cache.size`), so no existing values file can set it.
>
> I checked it with `helm lint`, `check-chart.mjs`, and renders at the default (`"300"`), at `ttlSeconds=60` (`"60"`), and at `ttlSeconds=0`. The `0` render is rejected by the schema's `minimum: 1`.
