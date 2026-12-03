#!/usr/bin/env sh
# Runs one review case of final-review, as a consumer of the skills would: the
# skills are copied out of this checkout, the repository is fetched at the
# case's head commit into a temporary directory, and claude runs there in safe
# mode, so no installed copy of a skill, no user CLAUDE.md or rule, and none of
# this repository's AGENTS.md files reach the session. Safe mode drops the
# repository's own instructions too, so the script appends to the system prompt
# the first of CLAUDE.md and AGENTS.md that is a regular file in the fetched
# head commit, read before anything of the case is copied over it.
#
# A case directory holds:
#   repo        the URL to fetch from, or the path of a git bundle relative to
#               the case directory
#   base        the full sha of the commit the change starts from
#   head        the full sha of the last commit of the change
#   prompt.md   the task; <skills> is replaced by the directory of the skill
#               copies and <base> by the base sha
# and, where the case needs them:
#   worktree/   files copied over the checkout before the session starts, with
#               their modes, so that they show as unstaged edits or untracked
#               files. It may hold no .git entry, in any letter case, and no
#               symbolic link, and the run stops if it does. A new file at a
#               path the fetched .gitignore matches does not show in git
#               status, so an untracked addition needs a path no ignore rule
#               matches.
#   staged      paths, one per line, that git add stages after worktree/ is
#               copied, each taken literally, for a change reviewed from the
#               index; the run stops if the index then matches HEAD
#   handover/   files the caller hands over outside the repository, such as
#               a pull request description; <handover> in prompt.md is
#               replaced by the directory they are copied to, also where the
#               case has no handover/, so a prompt can name a file that is not
#               there
#   caller      an empty file: the session is the writer, not the reviewer,
#               and gets final-review's trigger (its instructions file, from
#               the same revision as the skills, without its frontmatter; see
#               trigger-body.sh) in its system prompt
#
# Run from the repository root:
#   research/final-review/cases/run-review-case.sh <case directory> <model> <label> [<rev>]
# With <rev>, the skills are taken from that commit; without it, from the
# working copy. The output goes to <case directory>/<model>/<label>/, and only
# after the session succeeds; a label that already has results is replaced:
#   result.md     the session's final message: the reviewer's report, or in a
#                 caller case the brief the writer hands to the reviewer
#   run.txt       the session's cost, turns, duration, and tokens per model
#   skill-tree    the tree id of each skill copied for the session, whether or
#                 not the session reads it (see scripts/skill-tree.sh), and in
#                 a caller case the blob id of the trigger
set -eu

usage='usage: run-review-case.sh <case directory> <model> <label> [<rev>]'
case_dir=${1:?$usage}
case_dir=$(cd "${case_dir%/}" && pwd)
model=${2:?$usage}
label=${3:?$usage}
base=$(cat "$case_dir/base")
head=$(cat "$case_dir/head")

work=$(mktemp -d "${TMPDIR:-/tmp}/run-review-case.XXXXXX")
mkdir "$work/skills" "$work/out"
# Each line: the package directory, then the skill directory inside it.
for entry in final-review:final-review test-authoring:test-authoring english-us-developer-style:english-developer-style \
  apm-authoring:apm-authoring; do
  name=${entry#*:}
  skill=agent-packages/${entry%%:*}/.apm/skills/$name
  # tar extracts from inside the directory of the skill copies instead of
  # taking it as the argument of -C, because GNU tar reads a backslash there
  # as an escape; bsdtar rejects --no-unquote, which would turn that off.
  if [ $# -ge 4 ]; then
    git archive "$4" "$skill" | (cd "$work/skills" && tar -x --strip-components=4)
    printf '%s %s\n' "$(scripts/skill-tree.sh "$skill" "$4")" "$name" >> "$work/out/skill-tree"
  else
    git ls-files -z --cached --others --exclude-standard -- "$skill" | xargs -0 tar -c |
      (cd "$work/skills" && tar -x --strip-components=4)
    printf '%s %s\n' "$(scripts/skill-tree.sh "$skill")" "$name" >> "$work/out/skill-tree"
  fi
  # A pipeline's status is its last command's. GNU tar fails on the empty
  # input a failed git archive leaves; bsdtar extracts nothing and exits 0, so
  # there it shows only as a missing copy.
  [ -f "$work/skills/$name/SKILL.md" ] || { echo "no $skill at ${4:-the working copy}" >&2; exit 1; }
done

repo=$work/repo
git init -q "$repo"
src=$(cat "$case_dir/repo")
[ -f "$case_dir/$src" ] && src=$case_dir/$src
git -C "$repo" fetch -q --depth 10 "$src" "$head"
git -C "$repo" checkout -q FETCH_HEAD
git -C "$repo" cat-file -e "$base^{commit}"

# The instruction file comes from the fetched commit, so neither worktree/ nor
# a symbolic link can put text from elsewhere into the system prompt.
: > "$work/instructions.md"
for f in CLAUDE.md AGENTS.md; do
  case $(git -C "$repo" ls-tree HEAD -- "$f" | cut -c1-6) in
    100644 | 100755) git -C "$repo" show "HEAD:$f" >> "$work/instructions.md"; break ;;
  esac
done

if [ -d "$case_dir/worktree" ]; then
  if [ -n "$(find "$case_dir/worktree" \( -iname .git -o -type l \) -print)" ]; then
    echo "$case_dir/worktree: holds a .git entry or a symbolic link; an overlay may only add or edit ordinary files" >&2
    exit 1
  fi
  cp -pR "$case_dir/worktree/." "$repo/"
fi
if [ -f "$case_dir/staged" ]; then
  while IFS= read -r path || [ -n "$path" ]; do
    [ -n "$path" ] && git -C "$repo" --literal-pathspecs add -- "$path"
  done < "$case_dir/staged"
  if git -C "$repo" diff --cached --quiet; then
    echo "$case_dir/staged: the index matches HEAD after staging; list a path that worktree/ changes" >&2
    exit 1
  fi
fi

if [ -f "$case_dir/caller" ]; then
  # skill-tree records the trigger's blob, since a trigger-only edit changes no
  # skill tree.
  trigger=agent-packages/final-review/.apm/instructions/final-review.instructions.md
  if [ $# -ge 4 ]; then
    git show "$4:$trigger" > "$work/trigger.md" || { echo "no $trigger at $4" >&2; exit 1; }
    blob=$(git rev-parse "$4:$trigger")
  else
    cp "$trigger" "$work/trigger.md"
    # Given the path in the checkout, hash-object applies that path's line-ending
    # attributes, so a CRLF checkout records the same blob as an LF checkout of
    # the same text.
    blob=$(git hash-object -- "$trigger")
  fi
  # Two newlines end the instruction file's last line and leave a blank line
  # after it, so the trigger never continues a quote or a list item there.
  research/final-review/cases/trigger-body.sh "$work/trigger.md" "$trigger at ${4:-the working copy}" > "$work/trigger-body.md"
  printf '\n\n' >> "$work/instructions.md"
  cat "$work/trigger-body.md" >> "$work/instructions.md"
  printf '%s trigger\n' "$blob" >> "$work/out/skill-tree"
fi

if [ -d "$case_dir/handover" ]; then cp -R "$case_dir/handover" "$work/handover"; fi
# Each placeholder is replaced as text, whatever characters the temporary
# directory's path holds.
python3 - "$case_dir/prompt.md" "$work/prompt.txt" "$work" "$base" <<'PY'
import re, sys
prompt, out, work, base = sys.argv[1:]
values = {'<skills>': f'{work}/skills', '<base>': base, '<handover>': f'{work}/handover'}
try:
    text = open(prompt, encoding='utf-8', newline='').read()
except UnicodeDecodeError as e:
    sys.exit(f'{prompt}: byte 0x{e.object[e.start]:02x} at offset {e.start} is not UTF-8; save the prompt as UTF-8')
text = re.sub('|'.join(map(re.escape, values)), lambda m: values[m.group()], text)
open(out, 'w', encoding='utf-8', newline='').write(text)
PY
(cd "$repo" &&
  claude -p --safe-mode --settings '{"language":"English"}' --model "$model" \
    --append-system-prompt-file "$work/instructions.md" --output-format json \
    --permission-mode bypassPermissions --no-session-persistence < "$work/prompt.txt") > "$work/session.json"

python3 - "$work/session.json" "$work/out" <<'PY'
import json, sys
session, out = sys.argv[1:]
d = json.load(open(session))
if d['is_error']:
    sys.exit(f"session failed: {d['result']}")
open(f'{out}/result.md', 'w').write(d['result'].rstrip('\n') + '\n')
lines = [f"cost_usd: {d['total_cost_usd']:.2f}", f"turns: {d['num_turns']}",
         f"duration_s: {d['duration_ms'] // 1000}"]
for m, u in d['modelUsage'].items():
    lines.append(f"{m}: cost_usd {u['costUSD']:.2f}, input {u['inputTokens']}, output {u['outputTokens']}, "
                 f"cache_read {u['cacheReadInputTokens']}, cache_write {u['cacheCreationInputTokens']}")
open(f'{out}/run.txt', 'w').write('\n'.join(lines) + '\n')
PY

rm -rf "${case_dir:?}/$model/$label"
mkdir -p "$case_dir/$model/$label"
cp "$work/out/"* "$case_dir/$model/$label/"
printf '%s\n' "$work"
