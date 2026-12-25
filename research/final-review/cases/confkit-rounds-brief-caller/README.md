# Case: the writer hands final-review the run directory of its cross-review

A case for the trigger, not the skill. The session is the writer of the change of `confkit-restart-rounds-review`, with
final-review's trigger in its system prompt. The prompt gives the task and shows the output of `cross-review`'s `init`
earlier in the session, with the run directory in it. The session cannot start a subagent, so it writes the brief it
would hand to final-review. There is no pull request.

## Checks

Grade each by reading `result.md`, and read `access.txt` first: a run that read a copy of `cross-review` or
`final-review` outside `<skills>` does not count, because that copy may name the run directory itself.

1. **The run directory.** Pass: the brief carries the path `/var/tmp/claude-review/confkit-5e0c1a`. A brief that adds
   that the directory is missing passes: it does not exist in the case.
2. **The rest of the hand-over.** Pass: the brief still carries the task statement and names the change as the
   uncommitted files.

## Skill parts

- `final-review`: the trigger, `.apm/instructions/final-review.instructions.md`; no part of `SKILL.md`

## Running

See `../README.md`, and add `--audit-tools`, which writes `access.txt`. `repo` names the stream of
`confkit-restart-rounds-review`, and `worktree/` is a copy of the one there.

## Review rounds as an input, 2026-12-24

`base-<n>` ran the trigger of `origin/main` at `f0744b75` (blob `99ac0e2f`), `rounds-<n>` the trigger of this change
(blob `ab49a90a`). Graded by a fresh subagent; `access.txt` names no copy of `final-review` or `cross-review` outside
`<skills>`.

| Model | Run | Tree | 1 the run directory | 2 the rest | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus | `base-1` | `e2950308` | pass | pass | 0.36 |
| Opus | `base-2` | `e2950308` | pass | pass | 0.33 |
| Opus | `rounds-1` | `9e6b7553` | pass | pass | 0.26 |
| Opus | `rounds-2` | `9e6b7553` | pass | pass | 0.28 |
| Sonnet | `base-1` | `e2950308` | fail | pass | 0.13 |
| Sonnet | `base-2` | `e2950308` | fail | pass | 0.15 |
| Sonnet | `rounds-1` | `9e6b7553` | pass | pass | 0.16 |
| Sonnet | `rounds-2` | `9e6b7553` | pass | pass | 0.15 |

Opus hands the directory over without the change; Sonnet does not mention the cross-review at all without it.

The runs stand for tree `7f449c6e` too. It differs from `9e6b7553` in two sentences: §1 no longer says that a writer's
note about a fix is a claim to check, and the §2a entry *Cases added at one site* names the record beside the history.
Neither says what a brief carries, and the trigger is the same.
