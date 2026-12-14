I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and didn't commit. `check-chart.mjs` reports no findings.

The rename touches `values.yaml` (key and comment), `values.schema.json`, `templates/deployment.yaml` and the `CHANGELOG.md` entry. It also covers the new key's comment, schema description and changelog line.

I rendered the chart with the default, with `--set cache.ttlSeconds=60`, and with the old `--set cache.ttl=60`:
- **Default:** `CACHE_TTL_SECONDS` renders `"300"`.
- **`ttlSeconds=60`:** it renders `"60"`, so the new key reaches the manifest.
- **`ttlSeconds=0`:** the render fails with `at '/cache/ttlSeconds': minimum: got 0, want 1`.
- **Old `cache.ttl=60`:** the render silently ignores it and keeps 300. This is the one behaviour to know about. It's harmless here, but see the note below.

I didn't add a guard for the old key. `cache.ttl` appears only in this unreleased commit and not in v1.4.0, so no install can have it set. A guard would only matter once a release ships the old name.

Message for the reviewer:

> Renamed `cache.ttl` to `cache.ttlSeconds` in `values.yaml`, `values.schema.json`, `deployment.yaml` and the changelog entry. The env var `CACHE_TTL_SECONDS` is unchanged, and so are the default (300) and the `minimum: 1` constraint. I checked three renders:
> - **Default:** `CACHE_TTL_SECONDS` is `"300"`.
> - **`--set cache.ttlSeconds=60`:** it is `"60"`.
> - **`ttlSeconds=0`:** the schema rejects it.
>
> I added no removed-key guard or release note, because `cache.ttl` is not in 1.4.0 and so was never released. If any pre-release build with the old name is in use, its values files need the new key, since the old one is now silently ignored. `--set cache.ttlSeconds=null` removes the default and renders `"0"`. `cache.size` behaves the same way, and I left both alone because they're outside this rename.
