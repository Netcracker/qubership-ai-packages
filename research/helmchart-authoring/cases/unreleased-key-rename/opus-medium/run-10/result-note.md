I renamed `cache.ttl` to `cache.ttlSeconds` in the working tree and did not commit. The change touches `values.yaml`, `values.schema.json`, `templates/deployment.yaml` and the `Unreleased` entry in `CHANGELOG.md`, and no reference to the old name is left.

The PR's original line had a bug, which I fixed while rewriting it. `--set cache.ttl=null` removed the key before the schema check ran, so `int64` rendered `CACHE_TTL_SECONDS: "0"`. That got past the schema's `minimum: 1`. The new key accepts `null`, and the template now leaves the variable out when the key is null. I went that way because the 1.4.0 image runs without `CACHE_TTL_SECONDS`, so the service must have a built-in default. Making the key required would have rejected a value the service accepts.

The checks I ran on the chart:
- **Rename works:** the default render gives `"300"`; `--set cache.ttlSeconds=60` changes only that line, to `"60"`.
- **Null:** `--set cache.ttlSeconds=null` renders no `CACHE_TTL_SECONDS` entry.
- **Bad values are rejected:** `--set-json 'cache.ttlSeconds="2s"'` fails with `at '/cache/ttlSeconds': got string, want null or integer`, and `0` fails on `minimum`.
- **Large numbers:** `1000000` from a values file renders as `"1000000"`, not `1e+06`.
- **Tooling:** `helm lint` and the skill's `check-chart.mjs` report no problems.

The repo has no render-test setup, so I ran these by hand and none of them are saved as tests.

Decision for you: I did not add a guard that fails when someone still sets the old `cache.ttl`. That key never shipped in a release, so no install should have it. As things stand, a values file written against the earlier version of this PR would have `cache.ttl` silently ignored. If you want it to fail instead, the fix is `additionalProperties: false` on the `cache` object. But that would also reject any other unknown key under `cache`, which 1.4.0 ignores, so it's a change to 1.4.0 behaviour.

**Message for the reviewer:**

> Renamed `cache.ttl` to `cache.ttlSeconds` in the values, the schema, the template and the changelog.
>
> While rewriting that line I fixed a bug in it: `--set cache.ttl=null` removed the key before the schema ran, and `int64` turned it into `CACHE_TTL_SECONDS: "0"`, getting past `minimum: 1`. The key now accepts `null`, which leaves the variable unset so the service falls back to its built-in TTL (1.4.0 runs without this variable, so it has one). The comment and the schema description say so.
>
> Checked by rendering: the default gives `"300"`, `--set cache.ttlSeconds=60` changes only that line, `null` leaves the entry out, and `"2s"` and `0` fail with the schema error at `/cache/ttlSeconds`. `helm lint` passes.
>
> I didn't add a check that rejects the old `cache.ttl`, since it was never released. A values file that still sets it is ignored silently. If you'd rather it fail, I can close the `cache` object with `additionalProperties: false`.
>
> Not changed here: `cache.size`, which shipped in 1.4.0, has the same null-to-`"0"` problem. I can raise it as a separate issue.
