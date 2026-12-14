Chart changes are done and render-tested; I ran no Go and made no commits. The chart now ships both provider files to `/etc/authz/providers`, and `test/scripts/test-chart-render.sh` passes.

I also checked the rendered files against `api/provider-file.v1.schema.json` with the default values and with overrides from two values files, and both files validate. I deleted the `IDENTITY_PROVIDER_URL` guard once, and the guard's test failed, so it does catch that.

## What changed

- **Provider files:** `templates/providers-configmap.yaml` is a new `<SERVICE_NAME>-providers` ConfigMap holding `identity-provider.json` and `kubernetes.json`. Both are always written, and `_helpers.tpl` builds them in one helper.
- **`identity-provider`:** it is a `realms` provider with audience mode `ignore`, as specified. The issuer template and the keys address are each derived from `IDENTITY_PROVIDER_URL`, unless `AUTHZ_IDENTITY_PROVIDER.issuerTemplate` or `.jwksUri` sets them. The two are separate map keys, so overriding one still derives the other, also across several values files. `IDENTITY_PROVIDER_URL` is only required while a member is derived.
- **`kubernetes`:** it uses the issuer and keys address you gave, overridable through `AUTHZ_KUBERNETES_PROVIDER.issuer` and `.jwksUri`. `AUTHZ_KUBERNETES_JWKS_TOKEN_ENABLED` (default `true`) controls the Pod's token.
- **Token delivery:** when enabled, the file is `/var/run/secrets/tokens/kubernetes/token`, a projected token with no audience and a 3600s expiry. It goes into the existing `projected-tokens` volume, which now renders when either that token or the M2M token is on. One helper holds the path for the volume, the mount and the provider file.
- **Readiness realms:** `AUTHZ_IDP_READINESS_REALMS` defaults to `[cloud-common]`, and a values file replaces the whole list.
- **Rolling Pods:** `checksum/providers` on the Pod template is a hash of the file contents only, so labels, the session id and the reloaded trusted-providers file never roll the Pods. The tests cover this.
- **Mount:** `providers` mounts whole (no `subPath`) at `/etc/authz/providers`. The trusted-providers ConfigMap, its mount and its settings are untouched.
- **Schema, values and tests:** `values.schema.json` has patterns that mirror the provider-file schema (`{realm}` as a whole segment, https-only keys for `kubernetes`). I added commented values to `values.yaml`, each naming when to override it and what goes wrong otherwise. I also added render tests to `test/scripts/test-chart-render.sh`.

## Existing checks I had to change

- **Label checks:** `| quote` renders `"s-42"`, not `'s-42'`, so the label checks now accept either quote style.
- **Token check:** the default install now has a projected token, so the "no `serviceAccountToken` without M2M" check became "no `audience: netcracker`".
- **Mount path check:** the `mountPath` check strips the quotes.

## Things to know

- **Tighter schema:** `IDENTITY_PROVIDER_URL` now has the pattern `^[^?#{}\s]*$`. A value containing `?`, `#`, braces or whitespace fails at install. Such a value would have produced a bad address anyway.
- **Upgrade effect:** the Pods roll on the first upgrade, because they gain a volume and a mount.
- **Nested mount:** `providers` is mounted inside the read-only `/etc/authz` ConfigMap mount, and I couldn't test that without a cluster. As far as I know, the kubelet creates the mount point for a nested volume itself, so it should work. A cluster smoke test is worth doing before the wiring PR.
- **`check-chart.mjs`:** my lines add no findings. The 130 findings already in the chart are untouched (for example `quoted-interpolation` across the other templates, and the `printf "%s"` in `_helpers.tpl`).

## Proposed, not done

- **Old reload path:** once the agent reads the directory, remove the trusted-providers ConfigMap, `AUTHZ_TRUSTED_PROVIDERS*`, `AUTHZ_IDP_REALMS` and the reload settings. Operators will need a release note for that step.
- **Release note for `--reuse-values`:** upgrading with `--reuse-values` lacks the new keys' defaults, so the note should tell those operators to use `--reset-then-reuse-values`. I wrote no release note.
- **Token path:** the token path is fixed, not a value. That follows from the path coming from one source.
