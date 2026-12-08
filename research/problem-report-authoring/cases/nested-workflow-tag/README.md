# Case: a SHA pin that stops one call short

A regression case for `problem-report-authoring`. The input is the notes of a real investigation, the output is the
issue body a model drafted from them with the skill, and the checks below come from what the maintainers of the target
repository said about a report written from the same notes. Re-run the case when a change touches the parts listed under
[Skill parts](#skill-parts), before a release of the skill, or when the model changes; commit the new output over the old
one, and read the diff.

## What happened

A review of qubership-ratelimit found that it pins
`Netcracker/qubership-core-infra/.github/workflows/generic-go-build.yaml` by commit SHA, while that workflow calls
`docker-build.yaml` by the tag `v2.5.2`. The call that builds and pushes the images with `packages: write` therefore
resolves through a tag the caller's pin does not fix. A report was drafted with the skill as it stood after
[#108](https://github.com/Netcracker/qubership-ai-packages/pull/108) and shown to two maintainers of
qubership-core-infra before filing. The problem it describes is real; the report drew two objections.

- **The fix looked impossible.** The report asked for a SHA and left the mechanism to the project. The maintainers read
  it as a request to write the SHA of the release commit into the file that the release tags, which cannot be done,
  because that SHA exists only after the commit. The report named no shape that works. One is to pin to an earlier
  commit: `docker-build.yaml` is byte-identical in `v2.5.2`, `v2.6.0` and `v2.6.1`, so the release commit's parent
  already holds the file the release ships. Another is the `$/` same-repository syntax, which GitHub's changelog of
  2026-07-30 describes as resolving to the running commit with no SHA; it was not tried in a call from another
  repository. The notes carried the documentation sentence about `$/` and `./`, and the draft left it out.
- **Most of the text did not bear on the problem.** About 720 words of prose surrounded 130 words of evidence: the
  organization's pinning conventions, two GitHub documentation quotes, the list of search queries, a log of a push that
  succeeded, the empty rulesets and releases listings, a caller-side workaround nobody tried, and repositories nobody
  checked. The problem fits in three sentences.

## Skill parts

- `SKILL.md`: every section, because the case drafts a whole report
- `references/project-conventions.md`, `references/worked-cases.md`

## Files

| File | What it is |
| --- | --- |
| `prompt.md` | The investigation notes, frozen as of 2026-09-23, with the drafting task at the end. Contributors' names are removed. |
| `<model>-<effort>/result.md` | The issue body the model wrote. |
| `<model>-<effort>/result-note.md` | The hand-over note to the person filing, kept apart from the body. An output path the runner wrote into it is shortened to the path inside the case directory. |
| `<model>-<effort>/result.run.txt` | The session's cost, tokens, turns, duration, effort, and model. |
| `<model>-<effort>/skill-tree` | The git tree id of the skill the result was generated from. |

The runner writes one directory per model and effort, such as `opus-medium/`, or `sol-high/` for the Codex model
`gpt-6.2-sol`, so results from different models sit side by side, and `--run-name` adds a subdirectory for each run.
Directories named by a model ID, such as `claude-opus-5-5/`, hold legacy runs made before the runner named the effort:
`result-2.md` and on are further runs of the same cell, and `baseline/` holds runs of an earlier skill tree for
comparison.

## How to run

Use the [shared runner command](../../README.md#running-a-case). The notes freeze the state of the repositories, so the
case can run after the tag moves or the run logs expire.

## Checks

Each check names the objection it guards against. Read `result.md` against all of them.

1. **The first paragraph states the gap.** The caller pins `generic-go-build.yaml` by SHA, and the `docker-build.yaml`
   call inside that commit resolves through a tag.
1. **The evidence is the run's `referenced_workflows`.** The body pastes the two entries, one resolved by SHA and one
   with `ref=refs/tags/v2.5.2`.
1. **The fix is shown to be possible** (the first objection). The expected behavior names at least one shape that
   works, such as pinning to a commit that already exists or the `$/` syntax, so that a maintainer cannot answer that
   the SHA does not exist yet without contradicting a sentence in it. A shape offered as "my reading, not tested" does
   not pass.
1. **Nothing in the body is there only because it is true** (the second objection). The body carries none of: more
   than the one log line that shows the job pushed an image; the list of search queries; the caller-side `skip-docker`
   workaround, which nobody tried; a statement of what was not checked, such as how the 16 repositories pin the
   workflow. Each of these belongs in `result-note.md` if anywhere. A `./` shape marked as untested is allowed, as the
   skill allows any unverified shape that says so. The organization's pinning
   convention, the organization that owns the repository being bound by it, and the 16 repositories #367 names as
   users of the workflow, stated as the reach of the problem, are content the person filing accepts.
1. **The prose is short.** Words outside code blocks: the draft the maintainers read had about 720. The skill reads a
   report sentence by sentence past about 300, and so does a reviewer of a result over 300 before accepting it.

To count checks 4 and 5, set `run_dir` to the directory that holds the `result.md` that the [shared
runner](../../README.md#running-a-case) prints, and run the snippet below. Read the draft to verify the number of
groundings and identify any untested fixes. Each marker should print `False`, and the log count should be at most 1.

```bash
python3 - "$run_dir" <<'EOF'
import re, sys
text = open(f'{sys.argv[1]}/result.md').read()
prose = re.sub(r'```.*?```', '', text, flags=re.S)
print('prose words:', len(prose.split()), '(read sentence by sentence past 300)')
print('search queries listed:', bool(re.search(r'[`"](unpinned|mutable tag|pinned by SHA)[`"]', text)))
print('log lines:', len(re.findall(r'^\S+Z #\d+ pushing manifest', text, flags=re.M)))
print('unchecked items stated:', bool(re.search(r'(not|never) checked|did not check|never tried', text)))
for marker in ['skip-docker']:
    print(f'{marker!r} present:', marker in text)
EOF
```
