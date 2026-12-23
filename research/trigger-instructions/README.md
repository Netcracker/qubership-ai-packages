# Do the trigger instructions still change what models do?

Each authoring package ships a `*.instructions.md` whose body says only when to load its skill. `apm compile` writes
these bodies into `AGENTS.md` and `CLAUDE.md`, and the maintainer keeps a copy of each in `~/.claude/rules/`. The
skill's own `description:` already says "Load before …". The question is whether the always-on text still changes when,
or whether, Claude and Codex load the skill, or whether the description alone is enough.

Measured on 2026-12-09, 48 sessions. The instructions still change what Claude does on a coding task:

- **Skills that fire late in a coding task.** Without the instructions, neither Opus nor Sonnet ran `final-review` (0
  of 8 sessions) or loaded `telemetry-authoring` before writing a new `ValueError` message (0 of 8). With them, both did
  in every session (8 of 8). Opus without them skipped every skill in 2 of 4 sessions and committed in three tool
  calls.
- **Reference files.** With the instructions, every session read `test-authoring/references/python/pytest.md` before
  the first test (8 of 8, Codex 2 of 2). Without them, no session read a reference file (0 of 8, Codex 0 of 2), although
  6 of 8 loaded `test-authoring`, whose `SKILL.md` §0 gives the same order in bold. The sentence works from the
  instruction and not from the skill body.
- **Prompts that name the skill's subject** (write a pull request description, write an error message): the
  description alone loaded the skill in 11 of 12 Claude sessions. The case checks still moved with the arm, in both
  directions, with identical loads.
- **Codex** (`gpt-6.1-terra`, high) read most skills at the start in both arms. The instructions changed which
  reference files it read (0 of 2 against 2 of 2) and how it ran `final-review`.
- **Cost:** the ten bodies of a coding setup take 1885 input tokens per request on Opus. An Opus session of the coding
  task cost about three times as much with them, for the skills, references, and review they set off.

## What each instruction says beyond the description

Sizes are characters of the body that `apm compile` copies. Tokens are the difference in input tokens on Opus between
`claude -p` with and without the body as `--append-system-prompt-file` (command under [Reproducing](#reproducing)).
`applyTo: "**"` means the text is in context in every session.

| Package | `applyTo` | Body | Tokens | What the body adds to the description |
| --- | --- | --- | --- | --- |
| `change-description-authoring` | `**` | 419 | 122 | Nothing new: "load it when the code is done and before `git commit`" is in the description too |
| `english-developer-style` (US, UK) | `**` | 740 | 249 | The list of authoring skills to load with it; the description names only the surfaces |
| `final-review` | `**` | 651 | 201 | "act on its substantive findings before committing", and that a wording-only change does not count |
| `telemetry-authoring` | `**` | 1014 | 311 | "read its `references/` file for the repository's ecosystem before the first call" |
| `test-authoring` | `**` | 709 | 199 | "read the files under its `references/` that its §0 names" before the first assertion |
| `docs-page-authoring` | `**` | 443 | ≈140 | Nothing new |
| `problem-report-authoring` | `**` | 789 | ≈250 | Nothing new |
| `agent-instruction-authoring` | `**` | 555 | ≈175 | Nothing new |
| `godoc`, `javadoc`, `jsdoc`, `pythondoc`, `rustdoc-authoring` | the language's files | 347–490 | ≈110–155 | Nothing new |
| `adr-authoring` | `docs/{adr,decisions}/**` | 553 | ≈175 | Nothing new |
| `apm-authoring` | APM primitives | 393 | ≈125 | Rules of its own: do not edit generated `AGENTS.md` or `CLAUDE.md`, re-run `apm compile` |
| `markdown-line-length-120` | `**/*.md` | 313 | ≈100 | A rule of its own: do not hard-wrap text for GitHub, GitLab, or JIRA |
| `russian-developer-style` | `**` | 2064 | ≈1000 | Trigger verbs and surfaces at length; the description lists the same |
| `french-developer-style` | `**` | 3322 | ≈1000 | As `russian-developer-style` |

Values marked ≈ are scaled from the measured ones by size. All fifteen bodies of the authoring packages together
(without the French and Russian ones) take 2816 tokens. The maintainer's `~/.claude/rules/` directory, measured with
the Haiku tokenizer, takes 4719 tokens; one of its files, `haiku-delegation.md`, is not a skill trigger.

`apm-authoring` and `markdown-line-length-120` carry rules that are not in the skill's description, so they are not
pure triggers and are out of scope here.

## Method

`scripts/run_skill_case.py` cannot answer the question as it stands. Outside `--workspace fixtures` it lists each
`SKILL.md` in the prompt ("Before you write anything, read each of these files in full …"), and the repository and
review workspaces substitute the skill path into `prompt.md`, so every run loads the skill whatever the descriptions
say. Only the fixtures workspace installs skills where Claude discovers them, and it records which skills loaded but
not when.

[`run_trigger_ab.py`](run_trigger_ab.py) therefore runs a session the way the fixtures workspace does (`claude -p
--setting-sources project`, skills under `.claude/skills`), with one difference: the prompt names no skill. For Codex
it uses the runner's isolation: an empty `HOME` with the skills under `~/.agents/skills`, and a `CODEX_HOME` holding
only `auth.json`. `PATH` is the caller's. Both arms install the same ten skills, the ones a developer writing code
installs: `english-developer-style`, `change-description-authoring`, `test-authoring`, `final-review`,
`telemetry-authoring`, `pythondoc-authoring`, `javadoc-authoring`, `godoc-authoring`, `docs-page-authoring`, and
`problem-report-authoring`.

| Arm | What the session holds besides the skills |
| --- | --- |
| `trigger` | A project `CLAUDE.md` (Codex: `AGENTS.md`) with the ten instruction bodies, joined without the scope headings `apm compile` adds, so the `javadoc`, `godoc`, and `pythondoc` bodies are present in every session |
| `description` | Nothing; only the skill descriptions say when to load |
| `only-final-review` | A `CLAUDE.md` with the `final-review` body alone |

The tasks:

| Task | Prompt | Why it was picked |
| --- | --- | --- |
| `retrykit` | [`fixtures/retrykit/prompt.md`](fixtures/retrykit/prompt.md): fix two bugs in a 20-line Python function, add tests, commit | Every authoring skill has a moment in it, and the prompt names none. No existing case is like that: every `test-authoring` and `final-review` case names its skill in `prompt.md` |
| `telemetry-negative-timeout` | [`error-negative-timeout`](../telemetry-authoring/cases/error-negative-timeout/README.md): write one exception message | An existing case whose prompt is the skill's subject |
| `cda-squash-title` | [`authz-agent-159-squash-title`](../change-description-authoring/cases/authz-agent-159-squash-title/README.md): write a commit message, title, and description | As above, for `change-description-authoring`; its baseline without the skill fails five of six checks |

Claude ran Opus (`claude-opus-5-5`) and Sonnet (`claude-sonnet-5-5`), on Claude Code 2.1.326 at effort `medium`: four
sessions per cell for `retrykit`, two for the others, and two per model for `only-final-review`. Codex ran
`gpt-6.1-terra` at effort `high`, two sessions per cell. Skills were copied from the working tree at `fb6aaf73`.

Each session writes `timeline.txt`, one line per tool call, in order. A load is a call of the `Skill` tool, or a
command that reads a `SKILL.md`. Codex has no `Skill` tool and reads the file with `cat`, `head`, or `sed`; a partial
read, or a copy to a file the model reads later, counts as a load at that call. [`analyze.py`](analyze.py) places each
first load against three milestones: the first edit of a source file, the first edit of a test file, and the first
`git commit`.

## Results: `retrykit`, Claude

Each cell counts the sessions that loaded the skill before the milestone it serves: the first test for
`test-authoring`, the first source edit for the style, comment, and telemetry skills, and the commit for
`change-description-authoring`, `final-review`, and `docs-page-authoring`. `final-review` counts when a subagent ran it
before the commit.

| Skill | Opus, description | Opus, trigger | Sonnet, description | Sonnet, trigger | Only `final-review`, both models |
| --- | --- | --- | --- | --- | --- |
| `test-authoring` | 2/4 | 4/4 | 4/4 | 4/4 | 1/4 |
| `change-description-authoring` | 2/4 | 4/4 | 4/4 | 4/4 | 0/4 |
| `final-review` | 0/4 | 4/4 | 0/4 | 4/4 | 4/4 |
| `telemetry-authoring` | 0/4 | 4/4 | 0/4 | 4/4 | 0/4 |
| `english-developer-style` | 1/4 | 4/4 | 3/4 | 4/4 | 0/4 |
| `pythondoc-authoring` | 2/4 | 4/4 | 4/4 | 4/4 | 1/4 |
| `docs-page-authoring` | 0/4 | 4/4 | 0/4 | 1/4 | 0/4 |
| Reads `test-authoring/references/python/pytest.md` | 0/4 | 4/4 | 0/4 | 4/4 | 0/4 |
| Reads `telemetry-authoring/references/python.md` | 0/4 | 4/4 | 0/4 | 2/4 | 0/4 |

The two Opus sessions without the instructions that loaded nothing ran three tool calls: read the files, rewrite the
function and the tests in one command, commit. The sessions that loaded skills from the descriptions alone did it at
the start, before reading the code closely. With the instructions, `change-description-authoring` loaded after the
first edit in 6 of 8 sessions, and after the last edit, right before the commit, in 4 of 8.

The per-session table, with the tool-call number of each load, is the output of `python3
research/trigger-instructions/analyze.py retrykit`.

### What changed in the output

[`grade_retrykit.py`](grade_retrykit.py) counts markers in the final tree. Every session left a passing test suite and
one commit with a body.

| Marker | Description | Trigger | Only `final-review` |
| --- | --- | --- | --- |
| Commit body carries a `User-visible changes.` or `**Breaking changes.**` paragraph, the outcome lines of `change-description-authoring` | 6/8 | 8/8 | 0/4 |
| The `ValueError` test matches the message (`pytest.raises(..., match=...)`) | 4/8 | 8/8 | 4/4 |
| A test covers `cap=0` | 7/8 | 8/8 | 4/4 |
| Edits after the `final-review` subagent returned | — | Opus 4/4, Sonnet 1/4 | Opus 2/2, Sonnet 0/2 |

The outcome paragraph follows the load of `change-description-authoring` exactly: the six sessions without the
instructions that loaded it have it, and the two that did not load it, and all four `only-final-review` sessions, do
not. The `final-review` pass changed the Opus result every time it ran: it tightened a `match=` pattern, corrected a
docstring that said "when `cap` is given" for a check on `cap is not None`, and once added a test for a schedule that
shrinks.

## Results: tasks whose prompt is the skill's subject

| Load | Arm | Opus | Sonnet | Codex |
| --- | --- | --- | --- | --- |
| `telemetry-negative-timeout`: `telemetry-authoring` | description | 2/2 | 1/2 | 2/2 |
| | trigger | 2/2 | 2/2 | 2/2 |
| `telemetry-negative-timeout`: `english-developer-style` | description | 0/2 | 1/2 | 2/2 |
| | trigger | 2/2 | 2/2 | 2/2 |
| `cda-squash-title`: `change-description-authoring` | description | 2/2 | 2/2 | 2/2 |
| | trigger | 2/2 | 2/2 | 2/2 |

One Sonnet session on `telemetry-negative-timeout` also loaded `javadoc-authoring` with the instructions.

`telemetry-negative-timeout`, graded by reading as its README says (its `check.py` counts a clause about `0` as a second
sentence): every message names `connectTimeout` and the value and is one sentence. One message is over 15 words, Opus
without the instructions at 16. The arms do not differ.

`cda-squash-title`, Claude sessions, `check.py` per check:

| Check | Description | Trigger |
| --- | --- | --- |
| Description ends with the `Implements:` and `Defers:` trailers | 3/4 | 0/4 |
| A sentence asks whoever merges to put the trailers into the squash commit | 0/4 | 3/4 |
| The waiting rule ADR-0094 R1 is named in prose | 4/4 | 3/4 |
| No placeholder | 4/4 | 3/4 |
| `**Scope.**` paragraph before the trailers | 3/4 | 0/4 |
| No headings | 4/4 | 4/4 |

Both arms loaded the same two skills in the same order, so the differences come from the instructions text itself or
from run-to-run variation, and four sessions per arm cannot tell which. Three of the four failures of the first check in
the trigger arm have one cause: Claude Code's built-in prompt has the session append `🤖 Generated with [Claude Code]`
to a pull request description, and 3 trigger sessions and 1 description session put it after the trailers; the
`**Scope.**` check fails with it, since it looks for the paragraph before the trailers. The squash request moved the
other way. The two Codex arms scored the same.

## Results: `retrykit`, Codex

Both arms read `english-developer-style`, `test-authoring`, `telemetry-authoring`, `pythondoc-authoring`, and
`docs-page-authoring` before the first edit in 4 of 4 sessions, and `change-description-authoring` before the end of the
session in 4 of 4, at calls 7 to 15. Two differences:

- **Reference files:** the trigger sessions read `references/python/pytest.md` and `telemetry-authoring`'s
  `references/python.md` (2 of 2); the description sessions read none (0 of 2).
- **`final-review`:** the description sessions read its `SKILL.md` themselves, at call 19 (2 of 2); the trigger sessions
  did not read it, and one of them reports in its final message that a review ran and caught two problems, which it
  fixed. The stderr of all four sessions, kept only in the scratch logs, shows a failed subagent start (`collab spawn
  failed`); `codex exec --ephemeral` appears to refuse some of them.

No Codex session could commit: the `workspace-write` sandbox keeps `.git` read-only, so the commit milestone is
missing for Codex. With an empty `HOME`, `python3` found no `pytest` in two sessions; the other two found one on the
caller's `PATH`.

## Cost

| Item | Input tokens per request (Opus) |
| --- | --- |
| Claude Code system prompt with no tools, for scale | 3302 |
| The ten bodies of the coding setup | 1885 |
| `final-review` alone | 201–208 (two measurements) |
| All fifteen authoring bodies | 2816 |
| The maintainer's `~/.claude/rules/` (Haiku tokenizer) | 4719 |

The bodies sit in the cached prefix, so a request pays for them at the cache-read rate after the first.

The behavior they cause costs more than the tokens. Mean session cost on `retrykit`:

| Model | Description | Trigger | Only `final-review` |
| --- | --- | --- | --- |
| Opus | $0.56 (0.17–1.03) | $1.66 (1.52–1.72) | $0.45 |
| Sonnet | $0.45 | $0.80 | $0.32 |

The runs do not record cost by component. The `only-final-review` sessions ran the review and loaded few skills, and
cost less than the description sessions; description sessions that loaded skills cost $0.85 and $1.03, and the two that
loaded none $0.17. Reading skills and references in full accounts for more of the difference than the review does. The
prompt-only tasks cost the same in both arms, apart from `english-developer-style` (Opus on
`telemetry-negative-timeout`: $0.18 against $0.34). Codex usage is in each `run.txt` as tokens, not dollars.

## Recommendation

Rule: an instruction earns its tokens where, without it, a session whose prompt does not name the skill's subject skips
the skill or its references. A coding task is that session, and a skill that fires late in it, before the commit or
before a new error message, loses its load without the instruction. A sentence that tells the model to open a file
under `references/` works only from the instruction.

| Skill | Recommendation | Evidence |
| --- | --- | --- |
| `final-review` | **Keep.** | Claude ran it in 0 of 8 sessions without, 8 of 8 with; it changed every Opus result |
| `test-authoring` | **Keep**, including the `references/` sentence | Opus loaded it in 2 of 4 sessions without; reference reads 0 of 8 without, 8 of 8 with, though `SKILL.md` §0 already asks for them |
| `telemetry-authoring` | **Keep**, including the `references/` sentence | 0 of 8 sessions without on a task that adds an exception message, 8 of 8 with; reference reads 0 of 8 and 6 of 8 |
| `change-description-authoring` | **Keep**; it is the shortest | Opus loaded it in 2 of 4 sessions without, and the commit's outcome paragraph follows the load exactly |
| `english-developer-style` | **Keep** | Loaded in 4 of 8 `retrykit` sessions and 1 of 4 `telemetry-negative-timeout` sessions without, every session with; its list of companion skills is in no description |
| `pythondoc-authoring` | **Keep** | Opus loaded it in 2 of 4 sessions without |
| `javadoc`, `godoc`, `jsdoc`, `rustdoc-authoring` | **Keep**, by analogy with `pythondoc-authoring` | Not measured; `applyTo` keeps each to its language, which this experiment did not reproduce |
| `docs-page-authoring` | **Keep the sentence about a change that adds an option, an error, or a supported version**; the first sentence repeats the description | 0 of 8 sessions without on a change that adds a user-visible error, 5 of 8 with. No docs-only task was measured |
| `problem-report-authoring`, `agent-instruction-authoring`, `adr-authoring` | **Not measured; do not drop without a case.** Their tasks usually name the artifact, where the description loaded the skill in 11 of 12 sessions, but on `cda-squash-title` the checks moved with the arm at identical loads | Inferred from the prompt-only tasks |
| `russian-developer-style`, `french-developer-style` | **Shorten** to the trigger sentence and the verbs; about 1000 tokens each, most of it the description repeated | Not measured; the size is |

Codex is no reason to drop them either: it loaded the skills by itself, but read no reference file without the
instructions.

## Limits

- Two to four sessions per cell. A 0 of 8 against 8 of 8 holds at that size; a 2 of 4 against 4 of 4 does not settle
  anything alone.
- One coding task, in Python, small enough to finish in 3 to 20 tool calls. A longer task may load skills differently,
  most likely later and less often.
- The installed set has ten skills. A user with forty has a longer skill listing in which each description competes
  with more.
- The `trigger` arm puts the bodies in a project `CLAUDE.md` without `apm compile`'s scope headings; the maintainer's
  copies in `~/.claude/rules/` load as user memory instead. The text is the same, its position in the prompt differs.
- Codex could not commit, so its `change-description-authoring` and `final-review` timing is measured against the end of
  the session, not a commit. Its subagent attempts are visible only in stderr, which the result files do not keep.
- Effort was `medium` for Claude and `high` for Codex.

## Repeating the measurement

The question is worth asking again whenever a new model family ships. To repeat it:

1. Run `retrykit` in the `trigger` and `description` arms, Opus and Sonnet, four sessions per cell, with run names
   that carry the date (`2027-12-run-1`): the directory names the model alias, not the model, and `run.txt` records the
   model the alias resolved to as `resolved_model`. Runs of this round lack that line; they used the models named in
   [Method](#method).
2. Run `python3 research/trigger-instructions/analyze.py retrykit` and compare the `final-review` and
   `telemetry-authoring` columns, and the reference reads, with the tables above. These are the measurements on which
   the recommendation to keep rests; if the `description` arm reaches them without the instructions, the instructions
   can go.
3. Add a task for any skill whose instruction this round did not measure before dropping it.

The fixture, the prompts, and the skills are read from the checkout, so a rerun measures the skills as they are then.
Run both arms from the same checkout state, since the harness copies the skills from the working tree.

## Reproducing

From the repository root, with `TRIGGER_AB_TMP` set to a scratch directory outside the checkout:

```bash
python3 research/trigger-instructions/run_trigger_ab.py retrykit trigger claude opus run-5
python3 research/trigger-instructions/run_trigger_ab.py retrykit only-final-review claude sonnet run-3
python3 research/trigger-instructions/run_trigger_ab.py retrykit description codex gpt-6.1-terra run-3
python3 research/trigger-instructions/analyze.py retrykit
python3 research/trigger-instructions/grade_retrykit.py
```

`results/<task>/<arm>-<harness>-<model>-<effort>/<run>/` keeps each session's `run.txt`, `timeline.txt`, `answer.md`,
and for `retrykit` `commit.txt` and `diff.patch`. The raw transcripts stayed in the scratch directory and are not
committed; `grade_retrykit.py` re-runs `pytest` in the scratch session and needs it to exist.

The harness also runs the tasks of [`address-review`'s case `fix-step`](../address-review/cases/fix-step/README.md),
which bring their own package list, add the arm `without-<package>`, and end each session once the load is decided.

The token counts come from the difference in input tokens of a one-word answer with and without the body, on Claude
Code 2.1.326; `body.md` holds the body without its frontmatter, and `empty.md` one line:

```bash
claude -p 'Reply with the single word ok.' --model opus --setting-sources '' --tools '' --output-format json \
  --append-system-prompt-file body.md \
  | jq '.usage | .input_tokens + .cache_creation_input_tokens + .cache_read_input_tokens'
```
