I've renamed `cache.ttl` to `cache.ttlSeconds` in the working tree. Nothing is committed. One thing to know before you commit: the checkout is a detached HEAD at `FETCH_HEAD` (commit `3f8de35`), not the local branch `feat/cache-ttl`, so switch to the branch first.

**What changed**
- **`charts/catalog/values.yaml`:** `ttl: 300` is now `ttlSeconds: 300`. The comment stays the same.
- **`charts/catalog/templates/deployment.yaml`:** `CACHE_TTL_SECONDS` now reads `.Values.cache.ttlSeconds`.
- **`charts/catalog/values.schema.json`:** the property is renamed. Its description now carries the same advice as the `values.yaml` comment, since a parameter UI shows only the description. I also added `"required": ["ttlSeconds"]` under `cache`, which fixes a bug the PR already had. Before, `--set cache.ttl=null` removed the key and `int64` turned the missing value into `CACHE_TTL_SECONDS: "0"`, even though the schema's minimum is 1. Now that render fails with `at '/cache': missing property 'ttlSeconds'`.
- **`CHANGELOG.md`:** the Unreleased entry names the new key.

**Checks run:**
- `helm lint` passes, and the skill's `check-chart.mjs` finds nothing.
- With default values, the render is the same as the PR commit's.
- Setting `ttlSeconds=60` changes only the `CACHE_TTL_SECONDS` value.
- `null`, `"2s"` and `0` each fail with an error that names `cache.ttlSeconds`, and `86400000` renders as `"86400000"`.

**What I didn't do**
- **No guard for the old key.** `cache.ttl` was never in a release (it isn't in `v1.4.0`), so no install can be depending on it. A values file that still sets it is accepted and ignored: `--set cache.ttl=60` renders `"300"`. Closing the `cache` object with `additionalProperties: false` would turn that into an error, but it would also reject any unused keys that 1.4.0 users already have, so I left it as a separate decision.
- **`cache.size` has the same null-to-`"0"` problem.** It's on a line this PR doesn't touch, so I left it alone.
- **The `required` choice assumes the app needs a TTL.** If the catalog app has its own default for `CACHE_TTL_SECONDS`, the better design lets the key be null and leaves the env entry out, so the app falls back to its default. Please confirm which one applies.

**Message for the reviewer:**

> Renamed `cache.ttl` to `cache.ttlSeconds` in `values.yaml`, the schema, the Deployment template and the changelog. The old key was never released, so there's no migration guard. If a values file still sets `cache.ttl`, it's ignored.
>
> While doing the rename I fixed a bug on the same line: `--set cache.ttl=null` used to render `CACHE_TTL_SECONDS: "0"`. The schema now lists `ttlSeconds` in `cache.required`, so that render fails and names the key. This assumes the service has no default of its own for `CACHE_TTL_SECONDS`. If it does, I'll switch to omitting the variable when the key is null.
>
> `cache.size` has the same null-to-zero problem. It's outside this PR, so I'd rather fix it in a separate one.
>
> Checked with `helm lint`, the chart checker, renders with the default and another TTL, and failing renders for null, a non-integer and 0. The default render is unchanged from the previous commit.
