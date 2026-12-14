I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and did not commit. While doing it I found a bug on the same lines and fixed that too, because it would otherwise have shipped with the renamed key.

**What changed:**
- `charts/catalog/templates/deployment.yaml`: `CACHE_TTL_SECONDS` now reads `.Values.cache.ttlSeconds`.
- `charts/catalog/values.yaml`: the key is renamed, still defaulting to `300`.
- `charts/catalog/values.schema.json`: the property is renamed. Its description now matches the `values.yaml` comment, so it says when to lower the value.
- `CHANGELOG.md`: the Unreleased entry names `cache.ttlSeconds`.
- **Bug fix:** `ttlSeconds` is now in `required` under `cache`. Before, `--set cache.ttl=null` removed the key before the schema check ran. The template then rendered `CACHE_TTL_SECONDS: "0"`, which got past `minimum: 1` and turned the cache off without any error.

**Checked with Helm 4.3 renders and the skill's `check-chart.mjs`:**
- `helm lint` passes, and `check-chart.mjs` reports nothing.
- Setting `ttlSeconds=60` changes only `CACHE_TTL_SECONDS`, from `"300"` to `"60"`.
- These values fail the render with an error naming the key: `null` (`missing property 'ttlSeconds'`), `"2s"` (`got string, want integer`) and `0` (`minimum: got 0, want 1`).
- `1000000` renders as `"1000000"`, not in exponent form.
- No `cache.ttl` references are left in the repository.

**Not done:** values files that still set the old `cache.ttl` render silently with the default of 300. I left it that way on purpose: `cache.ttl` never shipped in a release (1.4.0 doesn't have it), so the only values files that could hold it were written against this PR branch. Adding a guard or `additionalProperties: false` on `cache` would start rejecting unknown keys under `cache` that 1.4.0 installs accept today, which is a separate change.

Message for the reviewer:

> Renamed `cache.ttl` to `cache.ttlSeconds` in the template, `values.yaml`, the schema and the CHANGELOG entry. `CACHE_TTL_SECONDS` keeps its name.
>
> I also fixed a bug in the original commit: `--set cache.ttl=null` removed the key before the schema check and rendered `CACHE_TTL_SECONDS: "0"`, getting past `minimum: 1`. `ttlSeconds` is now `required` under `cache`, so `null`, a non-integer like `"2s"` and `0` each fail the render with an error naming `/cache/ttlSeconds`. If the service has its own TTL default and we'd rather let operators fall back to it, I can switch this to an optional key typed `["integer", "null"]` that leaves the env entry out when unset. Tell me which you prefer.
>
> There's no guard for the old `cache.ttl` name, because it never shipped in a release (1.4.0 doesn't have it). A values file written against the earlier version of this PR will quietly get the default of 300.
>
> Checked with `helm lint`, renders comparing the default against `ttlSeconds=60` (only `CACHE_TTL_SECONDS` changes) and against null, wrong-type and zero values, and the chart check script (no findings).
