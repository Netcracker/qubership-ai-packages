The chart now writes both provider files in every installation. `test/scripts/test-chart-render.sh` passes and `helm lint` is clean. I did not commit, and I changed no Go code. `make mutation-diff` doesn't apply because no Go changed, so I didn't run it.

**What changed**
- **New ConfigMap:** `templates/providers-configmap.yaml` holds `<name>-providers` with `identity-provider.json` and `kubernetes.json`. With default values, the output matches `api/examples/provider-file/valid/identity-provider.json` and `kubernetes.json`.
- **New values:** `AUTHZ_PROVIDERS` is a map, so values files merge key by key. The schema types it, closes both objects and requires the root key. The `null` removal case is covered in the next paragraph.
- **`identityProvider`:** `issuerTemplate` and `jwksUri` default to `''`, and an empty one is derived from `IDENTITY_PROVIDER_URL` as `<URL>/auth/realms/{realm}`, plus `/protocol/openid-connect/certs` for the keys. Overriding one leaves the other derived, also across several values files. `readinessRealms` defaults to `[cloud-common]`, and a values file replaces the list. The audience is always `ignore`.
- **`kubernetes`:** `issuer` and `jwksUri` default to the values you gave and can be overridden separately. `bearerToken: true` is the default, and `false` omits `jwksBearerTokenFile` and the token volume.
- **Removed keys:** `null` on any of the `kubernetes` keys or on `readinessRealms` fails the render naming the key.
- **Restart on upgrade:** the Pod template carries `checksum/providers`, a hash of the new ConfigMap only. Editing the legacy trusted-providers ConfigMap does not change it, so that file still reloads live.
- **Token volume:** the existing `projected-tokens` volume now also carries `kubernetes/token`, with no audience, so it is valid for the API server. The volume appears when either the M2M token or the Kubernetes token is on. The mount path and the token path each come from one helper, which feeds both the mount and the provider file.
- **URL joins:** a `joinURL` helper replaces the hand-built M2M token URL. The output is the same unless `IDENTITY_PROVIDER_URL` ends in a slash.
- **Schema:** `IDENTITY_PROVIDER_URL` now rejects `?` and `#`, because paths are appended to it.
- **Tests:** I added checks for the default files against the examples, derivation, overrides across two values files, the token on and off, the checksum, and each `required` guard with the schema skipped. I also edited four existing assertions, because the new volume and ConfigMap broke them:
  - the token path
  - the "no `serviceAccountToken` without M2M" check
  - the label counts, which now accept double quotes on the new ConfigMap
  - the M2M token check

**One decision for you to check**
- **Changed volume type:** the legacy `trusted-providers` volume is now a `projected` volume, still mounted read-only at `/etc/authz`. It holds the legacy ConfigMap, unchanged, plus the provider files under `providers/`. I did this because a second mount at `/etc/authz/providers` would sit inside a read-only mount, and the runtime cannot create the mount point there.
- **What stays the same:** `/etc/authz/trusted-providers.json` keeps its path, and the kubelet updates a projected volume the same way as a ConfigMap one.
- **Why it matters:** this does change the volume's spec, which you asked me to keep as it is. I haven't tried it on a cluster.

**Proposed, not done**
- Mount the new ConfigMap directly at `/etc/authz/providers` once the legacy ConfigMap is removed, which also drops the projected volume.
- Drop `IDENTITY_PROVIDER_URL`'s role in the legacy generated list in the wiring PR.
