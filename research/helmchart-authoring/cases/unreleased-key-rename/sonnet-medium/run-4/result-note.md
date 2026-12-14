I've renamed the key in the working tree and haven't committed. A `null` check turned up a separate problem, described below.

**Changed files**
- `values.yaml`: `cache.ttl` is now `cache.ttlSeconds`. The comment is unchanged.
- `values.schema.json`: `ttl` is now `ttlSeconds`, with the same type, minimum and description.
- `templates/deployment.yaml`: `CACHE_TTL_SECONDS` now reads `.Values.cache.ttlSeconds`.
- `CHANGELOG.md`: the Unreleased entry names `cache.ttlSeconds`.

**Checks**
- `grep` finds no remaining `ttl` key anywhere.
- `check-chart.mjs` reports no findings.
- Default render gives `"300"`. `--set cache.ttlSeconds=60` gives `"60"`. `--set cache.ttlSeconds=2s` fails the schema and names `/cache/ttlSeconds`.

**Problem I didn't fix**
- `--set cache.ttlSeconds=null` renders `CACHE_TTL_SECONDS: "0"`, not the default 300.
- This isn't caused by the rename. The same thing happens on your original commit with `cache.ttl=null`. It also happens on the released `cache.size`, which renders `"0"`.
- It's out of scope for a rename, so I left it. A fix would add a `required` entry or a null-aware `if` around the env entry.

**Message for the reviewer**

> Renamed `cache.ttl` to `cache.ttlSeconds` in `values.yaml`, the schema, the Deployment env and the changelog. No release has `cache.ttl` (1.4.0 only added `cache.size`), so there is no upgrade path to protect. I added no removed-key guard, and the release note doesn't need to mention a rename. The rendered output is the same as before: the default is still `"300"`, and the key is still an integer with a minimum of 1.
>
> Separate from this PR: setting `cache.ttlSeconds=null` (or `cache.size=null`) renders `"0"` instead of the default, because the cast turns an unset value into 0. I left it alone here. I can fix it in a follow-up if you want.
