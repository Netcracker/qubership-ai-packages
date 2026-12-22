The chart now writes both provider files to `/etc/authz/providers`. Every default install produces files that the agent's own `keys.ReadDir` accepts. Nothing is committed and no Go file changed. I couldn't test any of this on a cluster, and I only ran Helm 4.3; CI also runs Helm 3.19.

## Message for the reviewer

**What changed** (`helm-templates/authz-agent`, `test/scripts/test-chart-render.sh`)

- **New `templates/providers-configmap.yaml`:** a ConfigMap `<SERVICE_NAME>-providers` holding `identity-provider.json` and `kubernetes.json`, in the format of `api/provider-file.v1.schema.json`. One helper, `authz-agent.providerFiles` in `_helpers.tpl`, builds both files. The ConfigMap, the volume's file list and the restart checksum all read that one helper, so they can't drift apart.
- **New value `AUTHZ_PROVIDERS`:** a map that Helm merges key by key across values files and `--set`. An operator sets only what changes.
  - `identity-provider`:
    - `issuerTemplate` and `jwksUri` are not set in `values.yaml`. Each one left unset is derived from `IDENTITY_PROVIDER_URL`, as `<base>/auth/realms/{realm}` and `…/protocol/openid-connect/certs`, with exactly one slash however the base ends.
    - `readinessRealms` defaults to `[cloud-common]`. A list in the values replaces it whole; `[]` requires no realm.
    - The audience mode is always `ignore`; no value can change it.
  - `kubernetes`: `issuer` and `jwksUri` have the defaults you specified. `jwksBearerToken: true` gives the Pod a projected token for the API server at `/var/run/secrets/tokens/kubernetes/token`, and the file points the agent at it.
  - Neither provider can be left out. Every object in the schema is closed (unknown keys fail the render), and its address patterns mirror the provider-file schema. Template guards catch the same mistakes when the schema is skipped.
- **Restart on change:** the Pod template carries a `checksum/providers` annotation, computed from the file contents only. Hashing the whole ConfigMap would restart the Pods on every deployment, because its session-id label changes each time. Tests check that an edit to the trusted providers does not change it.
- **Why `/etc/authz` is now a projected volume.** The kubelet mounts ConfigMap volumes read-only. A second volume mounted at `/etc/authz/providers` would need its mount point created inside that read-only volume, which I expect to fail at container start (I couldn't confirm this on a cluster). Instead, one projected volume at `/etc/authz` now carries:
  - the trusted-providers ConfigMap, whole and unchanged. The agent still reads `/etc/authz/trusted-providers.json`, and the kubelet still updates it in place, so reload without a restart keeps working.
  - the provider files under `providers/`. That directory holds only the `.json` files, which is what `ReadDir` requires.
- **Token volume:** `projected-tokens` now renders when either M2M or the API-server token is on, with one source for each. In client-credentials mode the agent keeps its token in memory and writes nothing to that directory, so a read-only mount there is safe.
- **`IDENTITY_PROVIDER_URL`:** its schema now refuses `?` and `#`, because the chart appends paths to it. Its comment and description now mention the provider files.
- **Tests:**
  - Five existing tests broke because they matched rendered text that my change altered (the first `path:` line, single-quoted labels, where the Pod-template labels end). I fixed them so they compare values instead.
  - Added a `decoded` helper, which parses the render with Helm's own YAML reader and needs only `helm` and `jq`.
  - About 40 new checks:
    - the exact content of both files;
    - each override alone, and overrides spread over two values files;
    - a value with quotes and a backslash arriving unchanged;
    - the volume layout and token file in all four token/M2M combinations;
    - when the checksum changes and when it doesn't;
    - each guard, rendered with the schema skipped;
    - the schema's refusals, each named at its key.

**Verified**

- The suite passes: 178 checks.
- Breaking the chart on purpose fails the tests: removing the checksum, ignoring an override, moving the token path, or dropping a guard each fails at least one check.
- `helm lint` passes with each resource profile.
- The skill's checker (`check-chart.mjs`) finds nothing new: 125 findings against 126 before. The one I removed was on a line I moved.
- I fed several renders to the agent's real `keys.ReadDir`, laid out the way the kubelet projects them, through a temporary test file outside the repo. All were accepted.
- One suite run during that checking showed a single failure I couldn't reproduce or explain; five runs since passed cleanly.

**Release note material**

- Pods now hold an API-server token by default. `automountServiceAccountToken` stays `false`, but the projected token gives the agent's ServiceAccount identity to the API server. Reading the keys needs only the default `system:service-account-issuer-discovery` binding.
- The first upgrade restarts the Pods.
- An `IDENTITY_PROVIDER_URL` containing `?` or `#` now fails the render. Such a value already produced broken issuer URLs.

**Proposed, not done**

1. A CI step that runs the rendered files through `keys.ReadDir`, as I did by hand. It needs a small Go test, and you asked for no Go changes.
2. A test of the derived defaults on a cluster where Keycloak's public address differs from `IDENTITY_PROVIDER_URL`. That's the case where operators must set `issuerTemplate`.
3. Once the wiring lands, remove the trusted-providers ConfigMap and the `AUTHZ_IDP_REALMS`, `AUTHZ_TRUSTED_PROVIDERS` and related values, with a guard that fails the render and names the replacement key. Ask an operator who upgrades with `--reuse-values` to use `--reset-then-reuse-values`.
4. The 125 existing checker findings, mostly values pasted between hand-written quotes, belong in an issue rather than this change.
