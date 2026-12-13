I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and did not commit. Four files changed: `values.yaml`, `values.schema.json`, `templates/deployment.yaml` and `CHANGELOG.md`. Nothing else in the repository used the old name.

I made one change beyond the rename, on the line I was already rewriting. Setting the key to `null` dropped it, the template then rendered `CACHE_TTL_SECONDS="0"`, and that got past the schema's `minimum: 1`. The service ran without this variable in 1.4.0, so it must have its own default. The key now accepts `null`, and the variable is left out when the key isn't set, so the service uses that default. Its comment and schema description say so.

**Checks** (`helm template` and `helm lint`; there was no cluster):
- The skill's `check-chart.mjs` finds nothing, and `helm lint` passes.
- **Default vs. other value:** the default renders `"300"` and `--set cache.ttlSeconds=60` renders `"60"`. That line is the only difference between the two renders.
- **Null:** `null` leaves out `CACHE_TTL_SECONDS`.
- **Rejected values:** `2s`, the string `"60"` and `0` each fail the render with an error naming `/cache/ttlSeconds`.
- **Large numbers:** `1000000` renders as decimal digits, not `1e+06`.
- **Old key:** `--set cache.ttl=60` is still accepted and does nothing; the render keeps `"300"`. That's acceptable because `cache.ttl` was never released, so no existing install sets it.

I also wrote and deleted one throwaway values file in `/tmp`; it left nothing behind.

**Message for the reviewer:**

> Renamed `cache.ttl` → `cache.ttlSeconds` in the values, schema, template and CHANGELOG. Since `cache.ttl` never shipped (it isn't in 1.4.0), there's no removed-key guard and no release note for the old name.
>
> One more change on the same line: `--set cache.ttlSeconds=null` used to render `CACHE_TTL_SECONDS="0"`, getting past the schema's `minimum: 1`. The key is now typed `["integer", "null"]`, and the env entry is left out when the key isn't set, so the service falls back to its own default, as it did in 1.4.0. The comment and schema description explain this. Render checks: default `"300"`, 60 renders `"60"`, null leaves the entry out, and `2s`, `"60"` and `0` fail naming `cache.ttlSeconds`.
>
> Not in this PR, because these behaviours already exist in 1.4.0:
> - `cache.size` has the same problem: `--set cache.size=null` renders `CACHE_SIZE="0"`.
> - The `cache` object isn't closed, so a mistyped key under `cache` is accepted and does nothing. Adding `additionalProperties: false` would fix that, but it would make installs that set unknown keys there fail on upgrade, which needs a release note.
>
> I can open follow-ups for both.
