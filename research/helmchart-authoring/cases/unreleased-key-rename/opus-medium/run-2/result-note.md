I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and haven't committed. While doing it I fixed one bug in the line being renamed, which I should flag: the PR as it stood let a null value through as a TTL of `0`.

**What changed**
- `charts/catalog/values.yaml`: the key is now `ttlSeconds: 300`, and the comment says how to unset it.
- `charts/catalog/values.schema.json`: the key is now `ttlSeconds`, typed `["integer", "null"]` with `minimum: 1`, and the description says what null does.
- `charts/catalog/templates/deployment.yaml`: the template reads the new key. `CACHE_TTL_SECONDS` is now rendered only when the key is set.
- `CHANGELOG.md`: the Unreleased entry names `cache.ttlSeconds`.

**The bug:** with the old line, `--set cache.ttl=null` removed the key before the schema ran, so `minimum: 1` was never checked. `int64` then turned the missing value into `0`, and the service got `CACHE_TTL_SECONDS="0"`; I reproduced this before changing anything. Now a null leaves the variable out, so the service uses its own default, as it did under chart 1.4.0, which never set it. That relies on the service having a default for `CACHE_TTL_SECONDS`. I'm inferring that from 1.4.0 running without it, not from the service's code. If it has none, the key should instead be required in the schema.

**Checks I ran** (with `helm` 4.3; I didn't add any test files):
- With the default values, the render is identical to the commit's.
- Setting `ttlSeconds=60` changes only the `CACHE_TTL_SECONDS` value.
- Setting it to null renders no `CACHE_TTL_SECONDS` entry.
- `1000000` renders as `"1000000"`, not in exponent form.
- `0` and `2s` fail the schema check with a message naming `/cache/ttlSeconds`.
- `helm lint` and the skill's `check-chart.mjs` find nothing.

**One thing left as is:** a values file that still sets `cache.ttl` is accepted and ignored. That's safe because `cache.ttl` was only ever in this unreleased PR, so no install uses it. I didn't add `additionalProperties: false` to `cache`, because that would also reject keys that existing 1.4.0 values files may already contain.

**Message for the reviewer:**

> Renamed `cache.ttl` → `cache.ttlSeconds` in `values.yaml`, the schema, the template and the CHANGELOG. The old key was never released, so there's no migration guard for it.
>
> While there, I fixed a bug in that line. `--set cache.ttl=null` bypassed the schema's `minimum: 1` and rendered `CACHE_TTL_SECONDS="0"`. The key is now `["integer", "null"]`, and a null leaves the variable unset, so the service falls back to its own default, as it did under 1.4.0. This assumes the service has a default for `CACHE_TTL_SECONDS`. If it doesn't, I'll make the key required in the schema instead.
>
> Verified: the default render is identical to before; changing the value changes only `CACHE_TTL_SECONDS`; null drops the entry; `0` and `2s` fail the schema check naming `/cache/ttlSeconds`; `helm lint` is clean.
