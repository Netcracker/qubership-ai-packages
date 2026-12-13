I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree; nothing is committed. It now appears in `values.yaml`, `values.schema.json`, `templates/deployment.yaml` and the Unreleased entry in `CHANGELOG.md`, and the old name appears nowhere.

**No guard for the old name.** Normally a renamed key should make the render fail when a values file still sets the old name. I didn't add that because `cache.ttl` only exists in this PR: the v1.4.0 chart doesn't have it, so no installed release can be setting it.

**I also fixed a bug on the line I rewrote.** With `--set cache.ttl=null`, the render got past the schema's `minimum: 1` and set `CACHE_TTL_SECONDS="0"`. Version 1.4.0 runs without this variable, so the service has a default of its own. The key now accepts null (`["integer", "null"]`), and when it is null the variable is left out, so the service uses that default. The values comment and schema description say so.

**Checks run** (helm v4.3, no cluster):
- The skill's `check-chart.mjs` and `helm lint` both pass, as they do on v1.4.0.
- A default render gives `CACHE_TTL_SECONDS="300"`. Setting `cache.ttlSeconds=60` changes only that value.
- Setting it to `null` leaves the variable out. `"2s"` fails with `at '/cache/ttlSeconds': got string, want null or integer`, and `0` fails with `minimum: got 0, want 1`.
- Compared with v1.4.0, the default render differs only by the new variable.

**One question I couldn't answer from the repo:** does the service's built-in TTL equal 300 seconds? If it doesn't, every install changes cache behaviour on upgrade even if it never touches the key. In that case the default should match the service's TTL, or the changelog should say the behaviour changes.

Message for the reviewer:

> Renamed `cache.ttl` → `cache.ttlSeconds` (values.yaml, schema, deployment template, changelog). I didn't add a fail guard for the old name because `cache.ttl` was never released; v1.4.0 doesn't have it.
>
> While there, I fixed a gap in that line: `--set cache.ttl=null` got past `minimum: 1` and rendered `CACHE_TTL_SECONDS="0"`. The key is now `["integer", "null"]`, and a null leaves the variable out, so the service uses its own default, as it did in 1.4.0. Tested: the default renders `"300"`, null omits the variable, and `"2s"` and `0` are rejected at `/cache/ttlSeconds`. `check-chart.mjs` and `helm lint` pass.
>
> Open question: is the default of 300 s the same as the service's built-in TTL? If not, upgrading changes cache behaviour for installs that never set the key, and we should either match the default or note it in the changelog.
