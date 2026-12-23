The chart now writes both provider files into `/etc/authz/providers`. `test/scripts/test-chart-render.sh` passes with my additions. `helm lint` passes, and `check-chart.mjs` reports the same 130 findings as before my change, none on the lines I wrote. I changed no Go and made no commit.

I couldn't test the nested mount below, because there is no cluster.

**What changed** (all under `helm-templates/authz-agent` unless noted)
- **Provider files:** the new `templates/providers-configmap.yaml` holds `identity-provider.json` and `kubernetes.json`, one provider each. Both are always written, and the renders match `api/examples/provider-file/valid`. The Deployment mounts that ConfigMap whole, with no `subPath`, at `/etc/authz/providers`.
- **Existing mount:** the trusted-providers ConfigMap, its mount at `/etc/authz` and its settings are unchanged.
- **Overrides:** two new values maps, `AUTHZ_IDENTITY_PROVIDER` (`issuerTemplate`, `jwksUri`, `readinessRealms`) and `AUTHZ_KUBERNETES_PROVIDER` (`issuer`, `jwksUri`, `jwksBearerToken`).
  - Every key defaults to null, which means the documented default. Each key overrides independently across several `-f` files, and the key left out is still derived. A later null puts a key back to its default.
  - The schema closes both maps and types each key. `kubernetes.jwksUri` must be https, and `issuerTemplate` and the identity `jwksUri` must contain `{realm}`.
- **Identity provider defaults:** the issuer template and key address come from `IDENTITY_PROVIDER_URL` through one `joinURL` helper. `readinessRealms` defaults to `["cloud-common"]` and a list replaces it. The audience mode is always `ignore`. I added `^[^?#]*$` to `IDENTITY_PROVIDER_URL`, because a query or fragment would corrupt the derived URLs.
- **Kubernetes provider token:** by default the Pod gets a projected token at `/var/run/secrets/tokens/kubernetes/token`, with the API server's own audience. It shares the `projected-tokens` volume with the M2M token when that is on. `jwksBearerToken: false` removes both the token and `jwksBearerTokenFile` from the file. The mount directory and token path each come from one helper, used by both the Deployment and the provider file.
- **Upgrades:** a `checksum/providers` annotation on the Pod template restarts the Pods when a provider file changes. The agent reads the directory once at start, so the old Pods would not pick up a change otherwise.
- **Tests:** I added render tests to `test/scripts/test-chart-render.sh` for these cases:
  - defaults and each override;
  - overrides across values files and null resets;
  - `jwksBearerToken` on and off, with and without M2M tokens;
  - mounts;
  - checksum changes;
  - the schema refusals;
  - the empty-URL failure.
- **Edited existing assertions:** I changed three existing assertions to keep them passing. Two now accept the double quotes that `quote` renders. The third checks `path: netcracker/token` instead of "no `serviceAccountToken`", since the default Pod now has the Kubernetes token.

**Needs your decision**
- **Nested mount:** `/etc/authz/providers` is mounted inside the read-only `/etc/authz` ConfigMap mount. Some container runtimes can't create a mountpoint inside a read-only mount, and the Pod would then fail to start. I think the safer fix is to move the trusted-providers mount, but you said to keep it, so I left it. Please try it on a real cluster before merging.

**Proposed, not done**
- **Old helper's URL requirement:** the trusted-providers helper still requires `IDENTITY_PROVIDER_URL` while `AUTHZ_TRUSTED_PROVIDERS` is empty. The new provider file needs the URL only when it derives something from it. Dropping the old requirement belongs to the wiring PR that retires that file.
- **Release note for the `IDENTITY_PROVIDER_URL` pattern:** the new `^[^?#]*$` pattern rejects an existing values file that put a query or fragment in the URL. Say so in the release note.
- **Later pull request:** have the agent read `keys.Dir`. Until then the provider files are delivered but unused.
