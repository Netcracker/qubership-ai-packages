The chart now delivers both provider files to `/etc/authz/providers`, and `keys.ReadDir` accepts what it renders. The render suite passes (184 checks, 45 of them new, up from 139). `helm lint` is clean, and the skill's `check-chart.mjs` finds nothing on any line I wrote (125 findings, down from 126). There's no cluster here, so the mount and the token were checked only by rendering, never in a running Pod. No Go code changed and nothing is committed.

Here is the message I'd leave for the reviewer:

---

**Chart: deliver the provider files to `/etc/authz/providers`**

**What changed**

- **New ConfigMap `<SERVICE_NAME>-providers`** (`templates/providers-configmap.yaml`) holds `identity-provider.json` and `kubernetes.json`. Every render writes both, and no value removes either. Each file sets `$schema` to the provider-file schema. With the default values, the two files are the same as `api/examples/provider-file/valid/{identity-provider,kubernetes}.json`.
- **identity-provider** is a `realms` provider with audience mode `ignore`:
  - The issuer template and the address of the keys are each derived from `IDENTITY_PROVIDER_URL`, as `<url>/auth/realms/{realm}` and `<url>/auth/realms/{realm}/protocol/openid-connect/certs`. A new `authz-agent.joinURL` helper keeps exactly one slash between the URL and the path.
  - `AUTHZ_IDENTITY_PROVIDER_ISSUER_TEMPLATE` and `AUTHZ_IDENTITY_PROVIDER_JWKS_URI` override them. Each is a separate top-level key, so overrides from several values files merge, and the one left empty or null is still derived.
  - `AUTHZ_IDENTITY_PROVIDER_READINESS_REALMS` defaults to `[cloud-common]`, and a value replaces the whole list.
  - If the `IDENTITY_PROVIDER_URL` value can't produce a valid template (for example it has a query, or isn't http), the render fails with a message naming that key.
- **kubernetes**:
  - `AUTHZ_KUBERNETES_ISSUER` defaults to `https://kubernetes.default.svc.cluster.local`, and `AUTHZ_KUBERNETES_JWKS_URI` defaults to `https://kubernetes.default.svc/openid/v1/jwks`.
  - `AUTHZ_KUBERNETES_JWKS_TOKEN_ENABLED` (default `true`) adds a projected service-account token with no `audience`, which makes it a token for the API server. It is written to `/var/run/secrets/tokens/kubernetes/token`, and the provider names that file as `jwksBearerTokenFile`. One helper supplies the path to both places.
  - The `projected-tokens` volume now renders whenever either token is enabled: the M2M `netcracker` token, or this one.
- **The `/etc/authz` volume changed from `configMap` to `projected`.** It holds the whole trusted-providers ConfigMap, as before, plus the provider files as `items` under `providers/`.
  - Why: `/etc/authz/providers` can't be a separate mount. ConfigMap volumes are always read-only, so the container runtime can't create a mount point inside one.
  - What stays the same: the mount path, the `readOnly` setting, the name `trusted-providers.json`, and no `subPath`. A projected volume updates in place just like a ConfigMap volume, so the trusted-providers reload is unaffected.
  - What the agent sees: `providers/` contains only the two `.json` files. I ran the rendered files through `keys.ReadDir`, laid out with the kubelet's `..data` symlinks, for every resource profile, with the token on, with it off, and with overrides. All passed. The test file lived only in the scratchpad and was loaded with `go test -overlay`.
- **Upgrades restart the Pods when a provider file changes.** `checksum/providers` on the Pod template is the hash of the provider files' content only. It ignores the ConfigMap's labels, so a new `DEPLOYMENT_SESSION_ID` doesn't restart Pods, and it ignores the trusted-providers file, which the agent still reloads in place.
- **Schema**:
  - The new keys use the same patterns as the provider-file schema: `{realm}` as a whole path segment, printable ASCII, https for the kubernetes keys, and realm names without `/?#`, control characters, `.` or `..`.
  - `AUTHZ_IDENTITY_PROVIDER_READINESS_REALMS`, `AUTHZ_KUBERNETES_ISSUER`, `AUTHZ_KUBERNETES_JWKS_URI` and `AUTHZ_KUBERNETES_JWKS_TOKEN_ENABLED` are now in the root `required` list. The templates also fail on these keys when the schema is skipped. Otherwise `--set KEY=null`, which deletes a key, would silently turn the token off or leave no readiness realms.
- **Tests** (`test/scripts/test-chart-render.sh`):
  - The new section reads the render through Helm's own YAML parser. It covers the defaults, each override on its own, overrides merged from two values files, values containing quotes, backslashes and colons, the token on and off with and without M2M, the volume layout, the checksum changing (and not changing) when it should, every guard, and the schema refusals.
  - I deleted three things in turn (a guard, the checksum, one derived path), and each time at least one test failed.
  - Four existing checks needed updating: they compared text with hand-written single quotes, or treated any `serviceAccountToken` as the M2M token.

**For the reviewer and the release note**

- **New `required` keys break `--reuse-values` upgrades.** That flag ignores the new chart's defaults, so the four new required keys would be missing and the render fails. The release note should tell operators to use `--reset-then-reuse-values`, or to pass their values files again.
- **The first upgrade restarts every Pod**, because the volume, the token and the annotation all change the Pod template.
- **The keys endpoint needs RBAC.** The API-server token is enough for `/openid/v1/jwks` only if the cluster keeps the default `system:service-account-issuer-discovery` binding for service accounts. Without it, set `AUTHZ_KUBERNETES_JWKS_TOKEN_ENABLED=false` and use an address that needs no authentication. I didn't add RBAC to the chart.
- **Before you merge:** this has never been mounted in a real Pod, since there was no cluster. A kind install would confirm the projected `/etc/authz` layout and the token.

**Proposed, not done**

- When the wiring lands: remove the trusted-providers ConfigMap, its settings, and `AUTHZ_IDP_REALMS`/`AUTHZ_TRUSTED_PROVIDERS` and their keys, with a render guard that names any removed key still set. Then mount `<SERVICE_NAME>-providers` straight at `/etc/authz/providers` as a plain ConfigMap.
- The 125 existing `check-chart.mjs` findings are on lines I didn't write, mostly hand-quoted `'{{ .Values.X }}'`. They are left as they were and belong in a separate issue or PR.
