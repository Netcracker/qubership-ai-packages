The chart now writes both provider files to `/etc/authz/providers` on every install. I checked the rendered files against the agent's own `keys.ReadDir` and it accepts them. `test/scripts/test-chart-render.sh` passes all 165 checks, including the new ones, and `helm lint` and the parity values files render. Nothing is committed and no Go code changed. There is no cluster here, so nothing has been deployed.

---

**Message for the reviewer**

**What changed**

- **New `templates/providers-configmap.yaml`**: a ConfigMap `<SERVICE_NAME>-providers` with two files, `identity-provider.json` and `kubernetes.json`. Their content comes from one helper, `authz-agent.providerFiles` in `_helpers.tpl`.
  - `identity-provider` is a `realms` provider with audience mode `ignore`.
    - By default, `issuerTemplate` is `<IDENTITY_PROVIDER_URL>/auth/realms/{realm}` and `jwksUri` is `…/auth/realms/{realm}/protocol/openid-connect/certs`. They are joined so there is always exactly one slash.
    - Each one is derived only when its value is empty or unset, so an override of one keeps the other derived.
    - `readinessRealms` defaults to `[cloud-common]`. A list replaces it whole; `[]` or `null` waits for no realm.
  - `kubernetes` uses the issuer and the address of the keys from the values (defaults as decided). When `jwksBearerToken: true` (the default), it also names `/var/run/secrets/tokens/kubernetes/token`.
- **New values block `AUTHZ_PROVIDERS`**, keyed by the provider names, so values files merge member by member. It has no switch that leaves a provider out.
  - The schema object is closed and both providers are `required`, so setting either one to `null` fails the render and names it.
  - The URL patterns are copied from `api/provider-file.v1.schema.json`: `{realm}` must be a whole path segment, and the Kubernetes `jwksUri` must be https. Realm names are checked by the agent's rules.
  - Template guards name the key when a render skips the schema: an unset Kubernetes issuer or `jwksUri`, a `jwksBearerToken` that isn't a boolean, and an `IDENTITY_PROVIDER_URL` that is empty or not an absolute URL when an address is derived from it.
- **How the files reach `/etc/authz/providers`**: the `trusted-providers` volume is now a projected volume.
  - It holds the unchanged trusted-providers ConfigMap at the top of `/etc/authz`, plus the provider files under `providers/`.
  - A second volume mounted at `/etc/authz/providers` would need the container runtime to create a mount point inside the read-only ConfigMap volume. I expect that to fail; I couldn't confirm it without a cluster.
  - `ReadDir` skips the dot-named entries the kubelet adds and follows the `providers` symlink. I tested that layout with the real `ReadDir` on a copy of the module.
  - `trusted-providers.json` is still a whole-directory mount, so editing it live still takes effect without a restart.
- **API server token**: the `projected-tokens` volume at `/var/run/secrets/tokens` now renders when M2M is on or `jwksBearerToken` is true.
  - It adds `kubernetes/token` with the API server's own audience and a one-hour expiry. The agent re-reads the file on each fetch.
  - `automountServiceAccountToken` stays `false`.
- **Restart on change**: the Pod template carries `checksum/providers`, a hash of the provider files only. Hashing the whole ConfigMap would also roll the Pods whenever `DEPLOYMENT_SESSION_ID` changes. A test confirms that the session id and trusted-providers edits don't change the hash.
- **Tests (`test/scripts/test-chart-render.sh`)**:
  - New checks cover:
    - the default files and the derived addresses
    - overrides from two values files
    - values containing quotes, a backslash and a colon reaching the files unchanged
    - `readinessRealms` set to `[]` and to `null`
    - the token file matching the token the Pod mounts, and switching the token off
    - the projected items
    - the checksum
    - every guard and schema rule
  - Four existing checks searched the rendered text and broke on the new ConfigMap's quoting, the new `path:` lines, the pod-template annotation and the token that is now on by default. They now parse the render with Helm's YAML reader and assert the same things.

**Release note owed**

`AUTHZ_PROVIDERS` is a new required key. An upgrade with `--reuse-values` keeps the old values, which lack the key, so the render fails with `missing property 'AUTHZ_PROVIDERS'`. Those installs should use `--reset-then-reuse-values`. Every install also gets a new ConfigMap and a new projected token, and its Pods roll once.

**Proposed, not done**

- `kubernetes.issuer` defaults to the kubeadm issuer. On managed clusters (EKS, GKE, AKS) the operator must set it to the cluster's `--service-account-issuer`, or every Kubernetes token will be refused once the wiring lands. Consider having the deployer inject it.
- Once `ReadDir` is wired in, retire `AUTHZ_TRUSTED_PROVIDERS`, `AUTHZ_IDP_REALMS`, `AUTHZ_TRUSTED_PROVIDERS_FILE` and the reload interval. Make removed keys fail the render, and simplify the projected volume to the provider files only.
- `check-chart.mjs` reports 125 findings that were already there, mostly values pasted between hand-written quotes in existing templates. I didn't fix them here; they belong in their own issue.
- Adding `$schema` to `IDENTITY_PROVIDER_URL`'s schema (`^[^?#]*$`) would catch a bad base URL earlier. I left it to the template guard, because tightening an existing key could fail current installs.
