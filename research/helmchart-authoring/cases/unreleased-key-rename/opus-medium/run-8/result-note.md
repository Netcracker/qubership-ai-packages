I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and did not commit. The change touches `values.yaml`, `values.schema.json`, `templates/deployment.yaml` and the Unreleased entry in `CHANGELOG.md`. The env var was already called `CACHE_TTL_SECONDS`, so the rendered Deployment is unchanged.

I also fixed a bug in my own new key. If someone set it to null (`--set cache.ttl=null`), Helm dropped the key before the schema check, and the template then rendered `CACHE_TTL_SECONDS="0"`. That got past `minimum: 1`. The schema now lists `ttlSeconds` as required under `cache`, so the render fails and names the key.

I tested by rendering the chart with `helm template`:
- **Default vs. another value:** 300 and 60 render differently, and only in that env value.
- **Null:** fails with `at '/cache': missing property 'ttlSeconds'`.
- **A string (`"2s"`):** fails with `at '/cache/ttlSeconds': got string, want integer`.
- **Zero:** fails with `minimum: got 0, want 1`.
- **A large value:** 1000000 renders as `"1000000"`, not in exponent form.
- **Old key:** `--set cache.ttl=60` is accepted silently and the default 300 is used. Making that fail would mean closing the `cache` object, which would also reject stray keys in values files that work with 1.4.0. I didn't do it, because `cache.ttl` was never released.

`helm lint` and the skill's `check-chart.mjs` both pass. These were one-off renders; the repository has no test setup to save them in.

**Message for the reviewer:**

> Renamed `cache.ttl` → `cache.ttlSeconds` in `values.yaml`, the schema, the template and the CHANGELOG entry. The rendered output is unchanged: the env var was already `CACHE_TTL_SECONDS`.
>
> While doing this I found a bug in the original commit. `--set cache.ttl=null` rendered `CACHE_TTL_SECONDS="0"`, because Helm removes a nulled key before the schema check, so `minimum: 1` never applied. `ttlSeconds` is now `required` under `cache`, so a null fails the render and names the key. If the app has its own default TTL, the alternative is to accept null and leave the env var out so the app's default applies. Tell me if you'd prefer that.
>
> I added no guard for the old name, because `cache.ttl` was never in a release, so no install's values file can set it.
>
> `cache.size` from 1.4.0 has the same null-renders-`"0"` problem. I left it alone to keep this PR to the rename; it should get its own issue.
