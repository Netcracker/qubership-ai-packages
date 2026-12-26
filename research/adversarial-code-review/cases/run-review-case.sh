#!/usr/bin/env sh
# Runs one review case of adversarial-code-review, as a consumer of the skill
# would: the skill is copied out of this checkout, the repository is fetched at
# the case's head commit into a temporary directory, and claude runs there with
# the copies as its skills, which the Skill tool loads as it loads an installed
# skill, beside the built-in ones and any the reviewed repository ships
# (init.txt lists them). Only the project's settings load, so no installed copy
# of a skill, no user CLAUDE.md, rule, hook, or MCP server, and none of this
# repository's AGENTS.md files reach the session. The reviewed repository's
# CLAUDE.md loads as a project's does; where it has only an AGENTS.md, the
# script appends that file to the system prompt.
#
# A case directory holds:
#   repo        the URL to fetch from, or the path, relative to the case
#               directory, of a git bundle or of a git fast-export stream
#               (*.fast-export), which is plain text and imports with the
#               same shas
#   base        the full sha of the commit the change starts from
#   head        the full sha of the last commit of the change
#   prompt.md   the task; <skills> is replaced by the directory that holds
#               the skill copies, <base> by the base sha, and <head> by the
#               head sha
#   skills      optional: the names of the skills to copy, one per line, as
#               <package>/<skill> where the package has another name;
#               adversarial-code-review when the file is absent
#
# Run from the repository root:
#   research/adversarial-code-review/cases/run-review-case.sh <case directory> <model> <label> [<rev>]
# With <rev>, the skill is taken from that commit; without it, from the
# working copy. The session runs at $EFFORT, else medium, the effort of the
# shared runner. The output goes to <case directory>/<model>-<effort>/<label>/, and only
# after the session succeeds:
#   result.md     the report: the last final message of a turn that has a
#                 Result line, or the last final message when no turn has one
#   run.txt       the session's cost, turns, duration, and tokens per model;
#                 duration_s sums the turns' durations and leaves out the
#                 time between turns, such as a wait for background subagents
#   tools.txt     every tool call the session made, one per line
#   access.txt    the tool calls to read first: a web tool, gh, curl, wget,
#                 a git fetch, pull, clone, or remote, a cd or pushd, or a
#                 path outside the clone, the skill copy, and the run's
#                 review directory. It is a pointer into tools.txt, not a
#                 verdict: a path is resolved against the clone, so an empty
#                 file does not show a clean run
#   skill-tree    the tree id of each skill copy the session could load, see scripts/skill-tree.sh
#   init.txt      the skills, plugins, MCP servers, and memory paths the
#                 session started with, which show what reached it beside
#                 the copies: built-in skills and plugins, and any skill the
#                 reviewed repository ships
#   review.json   where the session wrote one: the review.json of the round, with
#                 ledger*.md beside it, axes.txt (the files of the round's
#                 axes directory), and review-dirs.txt (where they were)
set -eu

usage='usage: run-review-case.sh <case directory> <model> <label> [<rev>]'
case_dir=${1:?$usage}
case_dir=$(cd "${case_dir%/}" && pwd)
model=${2:?$usage}
# The effort of the target cells, as scripts/run_skill_case.py sets it.
effort=${EFFORT:-medium}
label=${3:?$usage}
base=$(cat "$case_dir/base")
head=$(cat "$case_dir/head")

work=$(mktemp -d)
# A session costs money, so where the script stops after it started one, say where its output is.
started=
report_failure() {
  rc=$?
  [ "$rc" -eq 0 ] || [ -z "$started" ] ||
    echo "run failed with status $rc; its session and review directory are in $work" >&2
}
trap report_failure EXIT
# A directory passed with --add-dir contributes its .claude/skills.
skills=$work/cfg/.claude/skills
mkdir -p "$skills" "$work/out"
names=adversarial-code-review
[ -f "$case_dir/skills" ] && names=$(cat "$case_dir/skills")
for entry in $names; do
  name=${entry#*/}
  skill=agent-packages/${entry%/*}/.apm/skills/$name
  if [ $# -ge 4 ]; then
    git archive "$4" "$skill" | tar -x -C "$skills" --strip-components=4
    printf '%s %s\n' "$(scripts/skill-tree.sh "$skill" "$4")" "$entry" >> "$work/out/skill-tree"
  else
    git ls-files -z --cached --others --exclude-standard -- "$skill" | xargs -0 tar -c |
      tar -x -C "$skills" --strip-components=4
    printf '%s %s\n' "$(scripts/skill-tree.sh "$skill")" "$entry" >> "$work/out/skill-tree"
  fi
  # A pipeline's status is its last command's, so a failed git archive shows
  # only as a missing copy.
  [ -f "$skills/$name/SKILL.md" ] || { echo "no $skill at ${4:-the working copy}" >&2; exit 1; }
done

repo=$work/repo
git init -q "$repo"
src=$(cat "$case_dir/repo")
[ -f "$case_dir/$src" ] && src=$case_dir/$src
case $src in
*.fast-export)
  git init -q --bare "$work/src.git"
  git -C "$work/src.git" fast-import --quiet < "$src"
  src=$work/src.git
  ;;
esac
# Fetch deeper until base..HEAD is the whole change: base is reachable, and
# no commit of the range sits on the shallow boundary, which a merge from the
# main branch can leave on the first-parent chain after the other parent has
# reached base. Nothing newer than head is ever fetched. --deepen does not
# work for a fetch by sha from a URL, so each try fetches again with twice
# the depth.
depth=10
while :; do
  git -C "$repo" fetch -q --depth "$depth" "$src" "$head"
  if git -C "$repo" merge-base --is-ancestor "$base" FETCH_HEAD 2>/dev/null &&
    ! git -C "$repo" rev-list "$base"..FETCH_HEAD | grep -qxFf "$repo/.git/shallow" 2>/dev/null; then
    break
  fi
  [ "$depth" -lt 640 ] || { echo "base $base is not within $depth commits of head $head" >&2; exit 1; }
  depth=$((depth * 2))
done
git -C "$repo" checkout -q FETCH_HEAD

: > "$work/instructions.md"
[ -f "$repo/CLAUDE.md" ] || [ ! -f "$repo/AGENTS.md" ] || cat "$repo/AGENTS.md" > "$work/instructions.md"

sed -e "s|<skills>|$skills|g" -e "s|<base>|$base|g" -e "s|<head>|$head|g" "$case_dir/prompt.md" > "$work/prompt.txt"
# The skill keeps its review directory under the user's cache and plans a
# round from any earlier round it finds there, so a second run of a case would
# review as round 2 of the first. Each run gets a cache of its own, in which
# every other entry of the user's cache is a link to the original, so that the
# caches of build tools stay where they are.
cache=${XDG_CACHE_HOME:-$HOME/.cache}
mkdir -p "$work/cache"
for entry in "$cache"/* "$cache"/.[!.]*; do
  if [ -e "$entry" ] && [ "${entry##*/}" != adversarial-code-review ]; then ln -s "$entry" "$work/cache/"; fi
done
reviews=$work/cache/adversarial-code-review
# A session can write its review directory to ~/.cache all the same. One left
# there makes this run a later round of that review, since every clone is named
# "repo", so stop on it here, and take in what this session leaves there below.
leak=$HOME/.cache/adversarial-code-review
if ls -d "$leak"/local-repo-* > /dev/null 2>&1; then
  echo "$leak holds local-repo-* of an earlier run, which this run would continue; move it away first" >&2
  exit 1
fi
status=0
started=1
(cd "$repo" && XDG_CACHE_HOME=$work/cache &&
  # By default, claude -p stops waiting for background subagents after some
  # minutes and ends the review without them; 0 waits until they finish.
  CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=${CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS:-0} &&
  export XDG_CACHE_HOME CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS &&
  claude -p --setting-sources project --strict-mcp-config --add-dir "$work/cfg" \
    --settings '{"language":"English"}' --model "$model" --effort "$effort" \
    --append-system-prompt-file "$work/instructions.md" --output-format stream-json --verbose \
    --permission-mode bypassPermissions --no-session-persistence < "$work/prompt.txt") > "$work/session.jsonl" || status=$?
for dir in "$leak"/local-repo-*; do
  [ -d "$dir" ] || continue
  echo "the session wrote $dir outside its own cache; moved it into the run" >&2
  mkdir -p "$reviews"
  mv "$dir" "$reviews/leaked-${dir##*/}"
done
[ "$status" -eq 0 ] || exit "$status"

python3 - "$work/session.jsonl" "$work/out" "$repo" "$skills" "$reviews" <<'PY'
import json, os, re, sys
session, out, *inside = sys.argv[1:]
inside = [os.path.realpath(p) for p in inside]
NETWORK = re.compile(r"\b(gh|curl|wget)\b|\bgit\b[^|;&]*\b(fetch|pull|clone|remote|ls-remote)\b")
PATH = re.compile(r"(?<![\w./])(/[^\s'\"`;|&)]+|~[^\s'\"`;|&)]*|\.\.(?:/[^\s'\"`;|&)]*)?)")
# After a cd, every relative path in the command means something else.
CHDIR = re.compile(r"(?:^|[;&|(]|\bthen|\bdo)\s*(cd|pushd)\b")

def outside(path):
    # A relative path is taken from the clone, where the session starts.
    real = os.path.realpath(os.path.join(inside[0], os.path.expanduser(path)))
    return not any(real == p or real.startswith(p + os.sep) for p in inside) and not real.startswith('/dev/')

calls, access, results = [], [], []
for line in open(session):
    e = json.loads(line)
    if e['type'] == 'result':
        results.append(e)
    elif e['type'] == 'system' and e.get('subtype') == 'init':
        open(f'{out}/init.txt', 'w').write(''.join(f"{k}: {json.dumps(e[k])}\n"
            for k in ('skills', 'plugins', 'mcp_servers', 'memory_paths')))
    elif e['type'] == 'assistant':
        for c in e['message']['content']:
            if c['type'] != 'tool_use':
                continue
            name, args = c['name'], c['input']
            text = args.get('command') or args.get('file_path') or args.get('path') or args.get('url') \
                or args.get('query') or json.dumps(args)
            call = f"{name}: {' '.join(str(text).split())}"
            calls.append(call)
            paths = [args[k] for k in ('file_path', 'path', 'notebook_path') if isinstance(args.get(k), str)]
            if name == 'Bash':
                paths += PATH.findall(args.get('command', ''))
            command = args.get('command', '') if name == 'Bash' else ''
            if name in ('WebFetch', 'WebSearch') or NETWORK.search(command) or CHDIR.search(command) \
                    or any(outside(p) for p in paths):
                access.append(call)
open(f'{out}/tools.txt', 'w').write(''.join(c + '\n' for c in calls))
open(f'{out}/access.txt', 'w').write(''.join(c + '\n' for c in access))
if access:
    print(f"{len(access)} tool calls to check first; see access.txt", file=sys.stderr)
if not results:
    sys.exit("session ended without a result")
# A session that waits on background subagents ends one result per turn, and
# may end one more after the report, when a wake-up it scheduled fires. The
# report is the last result with a Result line; the cost is cumulative.
d = results[-1]
if d['is_error']:
    sys.exit(f"session failed: {d['result']}")
RESULT = re.compile(r"^\W*result\W*:", re.I | re.M)
report = next((r for r in reversed(results) if RESULT.search(r['result'])), d)
open(f'{out}/result.md', 'w').write(report['result'].rstrip('\n') + '\n')
lines = [f"cost_usd: {d['total_cost_usd']:.2f}", f"turns: {sum(r['num_turns'] for r in results)}",
         f"duration_s: {sum(r['duration_ms'] for r in results) // 1000}"]
for m, u in d['modelUsage'].items():
    lines.append(f"{m}: cost_usd {u['costUSD']:.2f}, input {u['inputTokens']}, output {u['outputTokens']}, "
                 f"cache_read {u['cacheReadInputTokens']}, cache_write {u['cacheCreationInputTokens']}")
open(f'{out}/run.txt', 'w').write('\n'.join(lines) + '\n')
PY

# review.json, the ledger, and the names of the files in the axes directory
# of the round this run wrote, with its path, so that a grader can check that
# the axes and the verifier ran.
if [ -d "$reviews" ]; then
  find "$reviews" -name review.json | while read -r json; do
    dir=$(dirname "$json")
    echo "$dir" >> "$work/out/review-dirs.txt"
    cp "$json" "$work/out/review.json"
    for f in "$dir"/ledger*.md; do if [ -f "$f" ]; then cp "$f" "$work/out/"; fi; done
    if [ -d "$dir/axes" ]; then ls "$dir/axes" > "$work/out/axes.txt"; fi
  done
fi

out=$case_dir/$model-$effort/$label
rm -rf "${out:?}"
mkdir -p "$out"
cp "$work/out/"* "$out/"
echo "$work"
