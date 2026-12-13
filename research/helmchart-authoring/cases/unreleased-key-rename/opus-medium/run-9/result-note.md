I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and did not commit. The env var stays `CACHE_TTL_SECONDS`.

**Changed beyond the rename.** Setting the key to null, for example with `--set cache.ttl=null`, rendered `CACHE_TTL_SECONDS="0"`, which slips past the schema's `minimum: 1`. An upgrade from 1.4.0 with `--reuse-values` gave the same `"0"`, because the 1.4.0 defaults don't have the key. Chart 1.4.0 doesn't set this variable, so the app must already have a default of its own. So the template now leaves the variable out when the key is null, and the schema type is `["integer", "null"]`. The values comment and the schema description now say what null does.

**Checks.** No tests were added, because the repo has no test setup; these were one-off render checks:
- The skill's `check-chart.mjs` finds nothing, before and after the change, and `helm lint` passes.
- With the default, the variable renders `"300"`. With `--set cache.ttlSeconds=60`, the only difference in the output is `"60"`. A value of 1000000 renders `"1000000"`, not in exponent form.
- With null, or with the 1.4.0 `values.yaml`, the variable is left out.
- `"2s"` fails with `at '/cache/ttlSeconds': got string, want null or integer`, and `0` fails on the minimum.

**Your call:**
- **300 vs. the app's own default.** If the app's built-in TTL isn't 300, every install that upgrades from 1.4.0 gets a different TTL without being told. That was already true of the PR before the rename. If they differ, either set the default to null or say it in the changelog.
- **The old key is ignored, not refused.** `cache` isn't closed in the schema, so a values file that still sets `cache.ttl` renders without error and gets 300. I didn't add a check for it because `cache.ttl` was never released. Adding `additionalProperties: false` to `cache` would catch it, but it would also fail existing installs that set other unknown keys under `cache`. That's a breaking change for a separate PR.

Message for the reviewer:

> Renamed `cache.ttl` → `cache.ttlSeconds` in the template, `values.yaml`, the schema and the CHANGELOG. While at it I fixed something the rename touched: setting the key to null (or upgrading from 1.4.0 with `--reuse-values`) rendered `CACHE_TTL_SECONDS="0"`, which got past `minimum: 1`. Now null leaves the variable out and the catalog uses its built-in default, like it did in 1.4.0. The schema type is `["integer", "null"]` and the comment and description say what null does. Checked with `helm template`: the default renders `"300"`, `60` renders `"60"`, null and the 1.4.0 values leave the variable out, and `"2s"` and `0` fail the schema at `/cache/ttlSeconds`. No check for the old `cache.ttl` because it was never released. One thing I'd like you to confirm: is 300 the catalog's own default? If not, 1.4.0 installs get a different TTL on upgrade and the CHANGELOG should say so.
