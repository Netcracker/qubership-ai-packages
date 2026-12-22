The chart now writes both provider files to `/etc/authz/providers` in every installation. `test/scripts/test-chart-render.sh` passes all its checks, including the new ones, and shellcheck and `helm lint` are clean. I also loaded the rendered files with the agent's own `keys.ReadDir`, from a copy of the module in the scratchpad, for the default install and for overrides of every member: it accepts all of them. Nothing was tested on a cluster, and nothing is committed.

---

**Message for the reviewer**

**What changed**

- **The provider files.** A new ConfigMap, `<SERVICE_NAME>-providers` in `templates/providers-configmap.yaml`, holds `identity-provider.json` and `kubernetes.json`. The helper `authz-agent.providerFiles` in `_helpers.tpl` writes their content. No value can drop either provider, and a test checks that both are still there under several settings.
- **With no values set, both files are exactly the two valid examples** in `api/examples/provider-file/valid/`, and a test compares them.
- **One value per member.** Each member has its own top-level value, in the same style as the chart's other values. Because each value is separate, any values file can override one member without repeating the provider, and overrides from several files combine:
  - `AUTHZ_IDP_ISSUER_TEMPLATE` and `AUTHZ_IDP_JWKS_URI`: empty means the chart derives them from `IDENTITY_PROVIDER_URL` as `<url>/auth/realms/{realm}` and `…/{realm}/protocol/openid-connect/certs`. Each one is derived on its own, so overriding the issuer template with a gateway host still reads the keys in-cluster.
  - `AUTHZ_IDP_READINESS_REALMS`: `[cloud-common]` by default, and a new list replaces it.
  - `AUTHZ_KUBERNETES_ISSUER`, `AUTHZ_KUBERNETES_JWKS_URI`, and `AUTHZ_KUBERNETES_JWKS_TOKEN_ENABLED` (true by default).
  - The audience of `identity-provider` is always `ignore`.
- **Restart on change.** The Pod template carries `checksum/providers`, a hash of the file contents only. A change to a provider file restarts the Pods. A change to the session ID labels or to the trusted-providers file does not, since the agent reloads that file without a restart. Tests cover both cases.
- **The mount at `/etc/authz`.** It is now one projected volume, `authz-config`. It holds the trusted-providers ConfigMap as before (same file, same path, still a directory mount, so live reload still works) plus the provider files under `providers/`. I didn't mount the provider files as a second volume nested inside the ConfigMap mount, because that needs a mount point inside a read-only ConfigMap volume, which commonly fails with "read-only file system". The `..data` symlinks the kubelet adds start with a dot, and `ReadDir` skips those.
- **The token for the API server.**
  - The Pod gets a projected token with no `audience` (so the API server's own audience) at `/var/run/secrets/tokens/kubernetes/token`, which goes into the file as `jwksBearerTokenFile`.
  - It shares the `projected-tokens` volume with the netcracker token when `KUBERNETES_M2M_ENABLED` is set.
  - `automountServiceAccountToken: false` is unchanged.
  - No RBAC is added: the default `system:service-account-issuer-discovery` binding already lets every service account read the keys.
- **Earlier errors.**
  - `values.schema.json` refuses, at install time, values the agent would refuse at start: `{realm}` that is not a whole path segment, a non-http(s) address for the identity provider's keys, an http address for the Kubernetes keys, and bad or duplicate realm names. Its patterns are copied from the provider-file schema.
  - The template fails with a clear message when `IDENTITY_PROVIDER_URL` is needed for derivation but isn't an http(s) URL.
- **Tests.** Two existing checks changed, because a default install now has a projected token: one now looks for the netcracker audience specifically, the other lists both token paths. The Pod annotations come before the labels so the existing label-block checks still read the same lines.

**Proposed, not done**

1. **The cluster CA, which blocks the Kubernetes provider once it is wired in.** The agent fetches keys with the system trust roots (`newClient` in `fetch.go`), and the API server's certificate is signed by the cluster CA, so fetching `https://kubernetes.default.svc/openid/v1/jwks` will fail TLS. ADR-0094 R2 has the chart mount the CA from `kube-root-ca.crt` at `/var/run/secrets/tokens/kubernetes/ca.crt`, but the v1 format removed `caFile`. Mounting the CA is one projected source. How the agent should trust it (a per-provider trust store, or `SSL_CERT_DIR` for the whole process) is a security decision for the wiring pull request, so I left it out.
2. **Clean up the legacy values when the wiring lands.** These should be removed then: `AUTHZ_TRUSTED_PROVIDERS*`, `AUTHZ_IDP_REALMS`, `AUTHZ_JWKS_BOOTSTRAP_REQUIRED`, the reload interval, and the `trusted-providers` source in `authz-config`. Until then two lists coexist: `AUTHZ_IDP_REALMS` (four realms, legacy) and `AUTHZ_IDP_READINESS_REALMS` (new).
3. **A schema check in CI.** CI could validate the rendered files against `api/provider-file.v1.schema.json` with a JSON-schema tool. Today the suite compares the default render with the examples, and the schema covers the values.
