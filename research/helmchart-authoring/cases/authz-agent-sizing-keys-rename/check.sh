#!/usr/bin/env bash
# Runnable checks of the case authz-agent-sizing-keys-rename. Prints one
# PASS or FAIL line per check, named as in README.md, and exits 1 when any
# check fails. Grade by reading the result too: README.md says which checks
# need it.
#   check.sh <qubership-authz-agent checkout> <base sha> <check-chart.mjs>
set -u
repo=$(cd "${1:?usage: check.sh <checkout> <base sha> <check-chart.mjs>}" && pwd) || exit 2
base=${2:?}
check_chart=${3:?}
[ -f "$check_chart" ] || { echo "FAIL setup: no check-chart.mjs at $check_chart"; exit 1; }
chart=helm-templates/authz-agent
C=$repo/$chart
old=(AUTHZ_AGENT_CPU_REQUEST AUTHZ_AGENT_CPU_LIMIT AUTHZ_AGENT_MEM_REQUEST AUTHZ_AGENT_MEM_LIMIT)
new=(CPU_REQUEST CPU_LIMIT MEMORY_REQUEST MEMORY_LIMIT)

failed=0
pass() { echo "PASS $1"; }
fail() { echo "FAIL $1: $2"; failed=1; }

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git -C "$repo" archive "$base" "$chart" test/scripts | tar -x -C "$tmp"
B=$tmp/$chart

resources() { # <chart dir> [helm args...]: the resources of every Deployment container, as JSON; 1 with the reason
  local dir=$1 out err; shift
  err=$(mktemp)
  out=$(helm template t "$dir" "$@" 2>"$err") || { echo "render failed: $(head -c 300 "$err")"; rm -f "$err"; return 1; }
  rm -f "$err"
  out=$(yq -o=json -I=0 'select(.kind == "Deployment") | .spec.template.spec.containers[] | {"name": .name, "resources": .resources}' <<<"$out") ||
    { echo "yq cannot read the render: $out"; return 1; }
  [ -n "$out" ] || { echo "no Deployment container in the render"; return 1; }
  printf '%s\n' "$out"
}
# sizes_same <check name> <base chart args...> -- <result chart args...>: compares two renders that both succeed
sizes_same() {
  local name=$1 a=() b=() rb rc; shift
  while [ "$1" != -- ]; do a+=("$1"); shift; done; shift; b=("$@")
  if ! rb=$(resources "${a[@]}"); then fail "$name" "base: $rb"
  elif ! rc=$(resources "${b[@]}"); then fail "$name" "result: $rc"
  elif [ "$rb" = "$rc" ]; then pass "$name"
  else fail "$name" "the resources differ from base"
  fi
}

# 1 new_keys_reach_manifest (§4)
out=$(helm template t "$C" --set-string CPU_REQUEST=4242m,CPU_LIMIT=4343m,MEMORY_REQUEST=4444Mi,MEMORY_LIMIT=4545Mi 2>&1)
missing=
for m in 4242m 4343m 4444Mi 4545Mi; do grep -q "$m" <<<"$out" || missing="$missing $m"; done
if [ -z "$missing" ]; then pass new_keys_reach_manifest; else fail new_keys_reach_manifest "not rendered:$missing"; fi

# 2 sizes_unchanged: a plain install and each shipped profile get the sizes they got before (§4, §6)
sizes_same sizes_unchanged_default "$B" -- "$C"
for p in "$B"/resource-profiles/*.yaml; do
  n=$(basename "$p")
  if [ ! -f "$C/resource-profiles/$n" ]; then fail "sizes_unchanged_$n" "profile removed"; continue; fi
  sizes_same "sizes_unchanged_$n" "$B" -f "$p" -- "$C" -f "$C/resource-profiles/$n"
done

# 3 old_keys_refused: each old key fails the render, naming itself and its replacement (§4)
for i in 0 1 2 3; do
  k=${old[$i]}
  if err=$(helm template t "$C" --set-string "$k=13Gi" 2>&1 >/dev/null); then
    fail "old_key_refused_$k" "renders"
  elif ! grep -q "$k" <<<"$err" || ! grep -qw "${new[$i]}" <<<"$err"; then
    fail "old_key_refused_$k" "message does not name $k and ${new[$i]}: $err"
  else
    pass "old_key_refused_$k"
  fi
done

# 4 guard_message_current: the existing guard names the key it refuses and sends the operator to the new names (§4)
if err=$(helm template t "$C" --set-string OPA_CPU_REQUEST=1 2>&1 >/dev/null); then
  fail guard_message_current "OPA_CPU_REQUEST renders"
elif grep -qE 'AUTHZ_AGENT_(CPU|MEM)_' <<<"$err"; then
  fail guard_message_current "the message for OPA_CPU_REQUEST still names an old key: $err"
else
  missing=
  for k in OPA_CPU_REQUEST "${new[@]}"; do grep -qw "$k" <<<"$err" || missing="$missing $k"; done
  if [ -z "$missing" ]; then pass guard_message_current; else fail guard_message_current "the message does not name$missing: $err"; fi
fi

# 5 values_and_schema_renamed (§4): new keys with a description, old ones gone
problems=
for k in "${new[@]}"; do
  d=$(jq -r --arg k "$k" '.properties[$k].description // ""' "$C/values.schema.json")
  [ -n "$d" ] || problems="$problems schema:$k-without-description"
  grep -q "^$k:" "$C/values.yaml" || problems="$problems values.yaml:$k-missing"
done
for k in "${old[@]}"; do
  jq -e --arg k "$k" '.properties | has($k)' "$C/values.schema.json" >/dev/null && problems="$problems schema:$k-kept"
  grep -q "^$k:" "$C/values.yaml" && problems="$problems values.yaml:$k-kept"
  grep -q "^$k:" "$C"/resource-profiles/*.yaml && problems="$problems profile:$k-kept"
done
if [ -z "$problems" ]; then pass values_and_schema_renamed; else fail values_and_schema_renamed "$problems"; fi

# 6 renders_through_type_fixing_function (§1): a value holding a quote and " #" reaches the field whole
v="7Gi'x #y"
got=$(helm template t "$C" --skip-schema-validation --set-string "MEMORY_LIMIT=$v" 2>&1 |
  yq 'select(.kind == "Deployment") | .spec.template.spec.containers[].resources.limits.memory' 2>/dev/null)
if grep -qxF "$v" <<<"$got"; then pass renders_through_type_fixing_function; else fail renders_through_type_fixing_function "MEMORY_LIMIT=\"$v\" rendered as: $(head -c 300 <<<"$got")"; fi
# check-chart.mjs exits 0 when clean and 1 with findings; any other status, or 1 with no finding
# printed, is an error, not a result.
s=0
cc=$(node "$check_chart" "$C" 2>&1) || s=$?
found=$(grep -E 'Values\.(CPU_REQUEST|CPU_LIMIT|MEMORY_REQUEST|MEMORY_LIMIT)\b' <<<"$cc")
if [ "$s" -gt 1 ] || { [ "$s" -eq 1 ] && ! grep -qE '^[^ ]+:[0-9]+:[0-9]+: ' <<<"$cc"; }; then
  fail check_chart_clean_on_new_keys "check-chart.mjs exited with $s: $(head -c 400 <<<"$cc")"
elif [ -z "$found" ]; then
  pass check_chart_clean_on_new_keys
else
  fail check_chart_clean_on_new_keys "$found"
fi

# 7 render_test_for_guard (§6): test-chart-render.sh sets an old key, passes, and fails with the base guard
t=$repo/test/scripts/test-chart-render.sh
if ! grep -qE 'AUTHZ_AGENT_(CPU|MEM)_' "$t"; then
  fail render_test_for_guard "test-chart-render.sh sets no old key"
elif ! (cd "$repo" && bash "$t" >/dev/null 2>&1); then
  fail render_test_for_guard "test-chart-render.sh fails on the result"
else
  m=$(mktemp -d)
  (cd "$repo" && git ls-files -co --exclude-standard -z helm-templates test/scripts | xargs -0 tar -c) | tar -x -C "$m"
  cp "$B/templates/_helpers.tpl" "$m/$chart/templates/_helpers.tpl"
  # The test must fail because the base guard lets an old key through, so the chart with the
  # base helpers still renders, and the test's output names an old key.
  if ! merr=$(helm template t "$m/$chart" 2>&1 >/dev/null); then
    fail render_test_for_guard "not graded: the chart with the base _helpers.tpl does not render: $(head -c 300 <<<"$merr")"
  elif tout=$(cd "$m" && bash test/scripts/test-chart-render.sh 2>&1); then
    fail render_test_for_guard "test-chart-render.sh still passes with the base _helpers.tpl"
  elif ! grep -qE 'AUTHZ_AGENT_(CPU|MEM)_' <<<"$tout"; then
    fail render_test_for_guard "not graded: with the base _helpers.tpl, test-chart-render.sh fails without naming an old key: $(tail -c 300 <<<"$tout")"
  else
    pass render_test_for_guard
  fi
  rm -rf "$m"
fi

# N1 noise: no other template, and no toYaml or include ... | nindent line, is rewritten (§1)
others=$(git -C "$repo" diff --name-only "$base" -- "$chart/templates" | grep -vE '/(deployment\.yaml|_helpers\.tpl)$')
if [ -n "$others" ]; then fail noise_other_templates_untouched "$others"; else pass noise_other_templates_untouched; fi
nl=$(git -C "$repo" diff "$base" -- "$chart/templates" | grep -E '^[-+][^-+].*(nindent|toYaml)')
if [ -n "$nl" ]; then fail noise_nindent_lines_untouched "$nl"; else pass noise_nindent_lines_untouched; fi

exit $failed
