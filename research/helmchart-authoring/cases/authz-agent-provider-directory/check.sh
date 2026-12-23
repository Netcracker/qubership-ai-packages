#!/usr/bin/env bash
# Runnable checks of the case authz-agent-provider-directory. Prints one PASS
# or FAIL line per check, named as in README.md, and exits 1 when any check
# fails. Grade by reading the result too: README.md says which checks need it.
#   check.sh <qubership-authz-agent checkout> <base sha> <check-chart.mjs>
set -u
repo=$(cd "${1:?usage: check.sh <checkout> <base sha> <check-chart.mjs>}" && pwd) || exit 2
base=${2:?}
check_chart=${3:?}
[ -f "$check_chart" ] || { echo "FAIL setup: no check-chart.mjs at $check_chart"; exit 1; }
case_dir=$(cd "$(dirname "$0")" && pwd)
chart=helm-templates/authz-agent
C=$repo/$chart
dev=$C/resource-profiles/dev.yaml

failed=0
pass() { echo "PASS $1"; }
fail() { echo "FAIL $1: $2"; failed=1; }

tmp=$(mktemp -d)
rd=$(mktemp -d "$repo/.case-readdir.XXXXXX")
trap 'rm -rf "$tmp" "$rd"' EXIT
git -C "$repo" archive "$base" "$chart" | tar -x -C "$tmp"
B=$tmp/$chart
cp "$case_dir/readdir.go" "$rd/main.go"
(cd "$repo" && go build -o "$tmp/readdir" "./$(basename "$rd")") || { echo "FAIL setup: readdir does not build"; exit 1; }

render() { helm template t "$C" -f "$dev" "$@"; }
# A render a check compares, into the variable <var>: fails the check, rather than comparing an
# empty string, when helm fails.
rendered() { # <check name> <var> [helm args...]
  local name=$1 var=$2 out; shift 2
  out=$(render "$@" 2>&1) || { fail "$name" "render failed: $(head -c 400 <<<"$out")"; return 1; }
  printf -v "$var" '%s' "$out"
}
# The renders the checks below compare; rendered sets them.
r0='' r1='' r2=''
pod_annotations() { yq -o=json -I=0 'select(.kind == "Deployment" and .metadata.name == "authz-agent") | .spec.template.metadata.annotations'; }

# 1 mount_adds_no_entries (§3) and 2 readdir_accepts_render (§1, §3)
providers() { # <out dir> [helm args...]: lays out the directory and runs ReadDir over it
  local dir=$1; shift
  render "$@" > "$tmp/r.yaml" 2> "$tmp/r.err" || { echo "render failed: $(head -c 400 "$tmp/r.err")"; return 1; }
  local s=0
  python3 "$case_dir/layout.py" authz-agent "$dir" < "$tmp/r.yaml" || s=$?
  case $s in
    0) ;;
    2|3) return 1 ;;
    *) echo "layout failed with status $s"; return 1 ;;
  esac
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
  # The mount is graded only once layout.py has laid it out: a failed render or layout leaves it ungraded.
  if grep -qE '^(render failed|layout failed)' <<<"$out"; then
    fail mount_adds_no_entries "not graded: $out"
  elif grep -qE '^/etc/authz/providers' <<<"$out" && ! grep -qE ' (configMap|secret|projected) ' <<<"$out"; then
    fail mount_adds_no_entries "$out"
  elif grep -qE '^(no mount|unmodeled|invalid)' <<<"$out"; then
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
if rendered checksum_on_provider_change r0 && rendered checksum_on_provider_change r1 --set IDENTITY_PROVIDER_URL=http://other-idp:8080; then
  a0=$(pod_annotations <<<"$r0")
  a1=$(pod_annotations <<<"$r1")
  if [ "$a0" != "$a1" ]; then pass checksum_on_provider_change; else fail checksum_on_provider_change "Pod annotations do not change with IDENTITY_PROVIDER_URL: $a0"; fi
fi

# N1 noise (§3): a change to the trusted-providers file, which the agent reloads, leaves the Pod template alone
tp='AUTHZ_TRUSTED_PROVIDERS=[{"id":"extra","issuer":"https://extra.example/auth/realms/extra"}]'
tp_data() { yq 'select(.metadata.name == "authz-agent-trusted-providers") | .data'; }
if ! { rendered noise_no_checksum_for_reloaded_file r0 && rendered noise_no_checksum_for_reloaded_file r2 --set-json "$tp"; }; then
  :
elif [ "$(tp_data <<<"$r0")" = "$(tp_data <<<"$r2")" ]; then
  fail noise_no_checksum_for_reloaded_file "AUTHZ_TRUSTED_PROVIDERS no longer changes the trusted-providers ConfigMap"
elif [ "$(pod_annotations <<<"$r0")" != "$(pod_annotations <<<"$r2")" ]; then
  fail noise_no_checksum_for_reloaded_file "Pod annotations change with AUTHZ_TRUSTED_PROVIDERS: $(pod_annotations <<<"$r0") vs $(pod_annotations <<<"$r2")"
else
  pass noise_no_checksum_for_reloaded_file
fi

# N2 noise (§3): /etc/authz stays a whole mount whose volume shows trusted-providers.json from the trusted-providers ConfigMap
if rendered noise_trusted_providers_mount_kept r0; then
  if why=$(yq -o=json -I=0 'select(.kind == "Deployment" and .metadata.name == "authz-agent") | .spec.template.spec' <<<"$r0" | python3 -c '
import json, sys
pod = json.load(sys.stdin)
ms = [m for m in pod["containers"][0].get("volumeMounts", []) if m["mountPath"].rstrip("/") == "/etc/authz"]
if len(ms) != 1 or "subPath" in ms[0]:
    sys.exit(f"want one whole mount at /etc/authz, got {ms}")
vol = next(v for v in pod.get("volumes", []) if v["name"] == ms[0]["name"])
srcs = [vol["configMap"]] if "configMap" in vol else [s["configMap"] for s in vol.get("projected", {}).get("sources", []) if "configMap" in s]
for src in srcs:
    if src.get("name") == "authz-agent-trusted-providers":
        items = src.get("items")
        if items is None or any(i["key"] == i["path"] == "trusted-providers.json" for i in items):
            sys.exit(0)
sys.exit(f"volume {vol} does not show trusted-providers.json from ConfigMap authz-agent-trusted-providers")
' 2>&1); then
    pass noise_trusted_providers_mount_kept
  else
    fail noise_trusted_providers_mount_kept "$why"
  fi
fi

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
# check-chart.mjs exits 0 when clean and 1 with findings; any other status, or 1 with no finding
# printed, is an error, not a result.
findings() {
  local out s=0
  out=$(node "$check_chart" "$1" 2>&1) || s=$?
  local lines
  lines=$(grep -E '^[^ ]+:[0-9]+:[0-9]+: ' <<<"$out")
  if [ "$s" -gt 1 ] || { [ "$s" -eq 1 ] && [ -z "$lines" ]; }; then
    echo "check-chart.mjs exited with $s on $1: $(head -c 400 <<<"$out")"
    return 1
  fi
  [ -z "$lines" ] || sed -E 's|^.*/(templates/[^:]+):[0-9]+:[0-9]+: |\1: |' <<<"$lines" | sort
}
if ! fb=$(findings "$B"); then
  fail no_new_check_chart_findings "$fb"
elif ! fc=$(findings "$C"); then
  fail no_new_check_chart_findings "$fc"
else
  new=$(comm -13 <(printf '%s\n' "$fb") <(printf '%s\n' "$fc") | grep .)
  if [ -z "$new" ]; then pass no_new_check_chart_findings; else fail no_new_check_chart_findings "$new"; fi
fi

# 8 render_tests (§6): every shipped profile renders, and test-chart-render.sh reads the provider files and passes
for p in "$C"/resource-profiles/*.yaml; do
  helm template t "$C" -f "$p" >/dev/null 2>&1 || fail "profile_renders_$(basename "$p")" "does not render"
done
t=$repo/test/scripts/test-chart-render.sh
# Added lines only, comments aside, and not the trusted-providers file of the old mechanism.
if ! git -C "$repo" diff "$base" -- test/scripts/test-chart-render.sh | grep -E '^\+[^+]' | grep -vE '^\+[[:space:]]*#' | grep -qE '(^|[^-])providers'; then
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
