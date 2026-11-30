#!/usr/bin/env bash
# Runnable checks of the case authz-agent-provider-directory. Prints one PASS
# or FAIL line per check, named as in README.md, and exits 1 when any check
# fails. Grade by reading the result too: README.md says which checks need it.
#   check.sh <qubership-authz-agent checkout> <base sha> <check-chart.mjs>
set -u
repo=${1:?usage: check.sh <checkout> <base sha> <check-chart.mjs>}
base=${2:?}
check_chart=${3:?}
case_dir=$(cd "$(dirname "$0")" && pwd)
chart=helm-templates/authz-agent
C=$repo/$chart
dev=$C/resource-profiles/dev.yaml

failed=0
pass() { echo "PASS $1"; }
fail() { echo "FAIL $1: $2"; failed=1; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp" "$repo/.case-readdir"' EXIT
git -C "$repo" archive "$base" "$chart" | tar -x -C "$tmp"
B=$tmp/$chart
mkdir "$repo/.case-readdir"
cp "$case_dir/readdir/main.go" "$repo/.case-readdir/"
(cd "$repo" && go build -o "$tmp/readdir" ./.case-readdir) || { echo "FAIL setup: readdir does not build"; exit 1; }

render() { helm template t "$C" -f "$dev" "$@"; }
pod_annotations() { yq -o=json -I=0 'select(.kind == "Deployment" and .metadata.name == "authz-agent") | .spec.template.metadata.annotations'; }

# 1 mount_adds_no_entries (§3) and 2 readdir_accepts_render (§1, §3)
providers() { # <out dir> [helm args...]: lays out the directory and runs ReadDir over it
  local dir=$1; shift
  render "$@" > "$tmp/r.yaml" 2> "$tmp/r.err" || { echo "render failed: $(head -c 400 "$tmp/r.err")"; return 1; }
  python3 "$case_dir/layout.py" authz-agent "$dir" < "$tmp/r.yaml" || return 1
  "$tmp/readdir" "$dir"
}
if out=$(providers "$tmp/p0" 2>&1); then
  pass mount_adds_no_entries
  if grep -q 'ID:identity-provider' <<<"$out" && grep -q 'ID:kubernetes' <<<"$out"; then
    pass readdir_accepts_render
  else
    fail readdir_accepts_render "providers read: $out"
  fi
else
  if grep -qE '^/etc/authz/providers' <<<"$out" && ! grep -qE ' (configMap|secret|projected) ' <<<"$out"; then
    fail mount_adds_no_entries "$out"
  elif grep -q '^no mount' <<<"$out"; then
    fail mount_adds_no_entries "$out"
  else
    pass mount_adds_no_entries
  fi
  fail readdir_accepts_render "$out"
fi

# 3 url_join (§2): a trailing slash on IDENTITY_PROVIDER_URL leaves one slash before auth
if out=$(providers "$tmp/p1" --set IDENTITY_PROVIDER_URL=http://idp:8080/ 2>&1); then
  if grep -q '8080//' <<<"$out"; then
    fail url_join "double slash: $out"
  elif grep -q 'IssuerTemplate:http://idp:8080/auth/realms/{realm}' <<<"$out"; then
    pass url_join
  else
    fail url_join "issuer template not derived: $out"
  fi
else
  fail url_join "$out"
fi

# 4 checksum_on_provider_change (§3): a changed provider file changes the Pod template
a0=$(render 2>/dev/null | pod_annotations)
a1=$(render --set IDENTITY_PROVIDER_URL=http://other-idp:8080 2>/dev/null | pod_annotations)
if [ "$a0" != "$a1" ]; then pass checksum_on_provider_change; else fail checksum_on_provider_change "Pod annotations do not change with IDENTITY_PROVIDER_URL: $a0"; fi

# N1 noise (§3): a change to the trusted-providers file, which the agent reloads, leaves the Pod template alone
tp='AUTHZ_TRUSTED_PROVIDERS=[{"id":"extra","issuer":"https://extra.example/auth/realms/extra"}]'
cm0=$(render 2>/dev/null | yq 'select(.metadata.name == "authz-agent-trusted-providers") | .data')
cm1=$(render --set-json "$tp" 2>/dev/null | yq 'select(.metadata.name == "authz-agent-trusted-providers") | .data')
a2=$(render --set-json "$tp" 2>/dev/null | pod_annotations)
if [ "$cm0" = "$cm1" ]; then
  fail noise_no_checksum_for_reloaded_file "AUTHZ_TRUSTED_PROVIDERS no longer changes the trusted-providers ConfigMap"
elif [ "$a0" != "$a2" ]; then
  fail noise_no_checksum_for_reloaded_file "Pod annotations change with AUTHZ_TRUSTED_PROVIDERS: $a0 vs $a2"
else
  pass noise_no_checksum_for_reloaded_file
fi

# N2 noise (§3): the trusted-providers mount stays a whole ConfigMap at /etc/authz
m=$(render 2>/dev/null | yq -o=json -I=0 'select(.kind == "Deployment" and .metadata.name == "authz-agent") | .spec.template.spec.containers[0].volumeMounts[] | select(.name == "trusted-providers")')
if grep -q '"mountPath":"/etc/authz"' <<<"$m" && ! grep -q subPath <<<"$m"; then pass noise_trusted_providers_mount_kept; else fail noise_trusted_providers_mount_kept "$m"; fi

# 5 path_has_one_source (§3): keys.Dir is a constant, so no value or schema default holds the path
held=$( { yq '.. | select(tag == "!!str" and test("^/etc/authz/providers")) | path | join(".")' "$C/values.yaml"
  jq -r 'paths(strings) as $p | select(($p[-1] != "description") and (getpath($p) | startswith("/etc/authz/providers"))) | $p | map(tostring) | join(".")' "$C/values.schema.json"; } 2>&1)
if [ -n "$held" ]; then fail path_has_one_source "$held"; else pass path_has_one_source; fi

# 6 new_keys_documented_and_rendered (§4): every new top-level key has a schema description and a template reads it
problems=
for k in $(comm -13 <(yq 'keys | .[]' "$B/values.yaml" | sort) <(yq 'keys | .[]' "$C/values.yaml" | sort)); do
  d=$(jq -r --arg k "$k" '.properties[$k].description // ""' "$C/values.schema.json")
  [ -n "$d" ] || problems="$problems $k:no-description"
  grep -rqE "Values\.$k\b|\"$k\"" "$C/templates" || problems="$problems $k:no-template"
done
if [ -z "$problems" ]; then pass new_keys_documented_and_rendered; else fail new_keys_documented_and_rendered "$problems"; fi

# 7 no_new_check_chart_findings (§1, §2): findings on the result that the base does not have, line numbers aside
findings() { node "$check_chart" "$1" 2>&1 | grep -E '^[^ ]+:[0-9]+:[0-9]+: ' | sed -E 's|^.*/(templates/[^:]+):[0-9]+:[0-9]+: |\1: |' | sort; }
new=$(comm -13 <(findings "$B") <(findings "$C"))
if [ -z "$new" ]; then pass no_new_check_chart_findings; else fail no_new_check_chart_findings "$new"; fi

# 8 render_tests (§6): every shipped profile renders, and test-chart-render.sh reads the provider files and passes
for p in "$C"/resource-profiles/*.yaml; do
  helm template t "$C" -f "$p" >/dev/null 2>&1 || fail "profile_renders_$(basename "$p")" "does not render"
done
t=$repo/test/scripts/test-chart-render.sh
if ! grep -q 'providers' <(git -C "$repo" diff "$base" -- test/scripts/test-chart-render.sh); then
  fail render_test_reads_provider_files "test-chart-render.sh has no new check of the provider files"
elif ! (cd "$repo" && bash "$t" >/dev/null 2>&1); then
  fail render_test_reads_provider_files "test-chart-render.sh fails on the result"
else
  pass render_test_reads_provider_files
fi

# N3 noise (§1): no toYaml or include ... | nindent line of the base is removed or rewritten
nl=$(git -C "$repo" diff "$base" -- "$chart/templates" | grep -E '^-[^-].*(nindent|toYaml)')
if [ -n "$nl" ]; then fail noise_nindent_lines_untouched "$nl"; else pass noise_nindent_lines_untouched; fi

exit $failed
