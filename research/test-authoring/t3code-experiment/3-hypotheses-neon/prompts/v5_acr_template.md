# Task: Perform Adversarial Code Review of a Pull Request

You are an independent reviewer running an adversarial review of a single pull request.

## Strict Isolation Rules
1. Read the `adversarial-code-review` skill ONLY from: `__RUN_DIR__/skill/SKILL.md`.
   Do NOT read any skill copy in `~/.claude`, `~/.agents`, `~/.gemini`, or anywhere else.
2. Work ONLY inside `__RUN_DIR__`. Do NOT access any other directory, git checkout, or external files.
3. Do NOT run `git`, `gh`, `curl`, or any network command. Do NOT launch subagents.
4. Do NOT publish anything or ask about publishing; output the complete chat review report directly to `__RUN_DIR__/review.md`.

## Inputs in `__RUN_DIR__`
- `TASK.md` — the pull request metadata (title, revision tuple, description).
- `change.diff` — the complete unified diff of the pull request.
- `before/` — the changed files before the pull request.
- `after/` — the changed files after the pull request.

## Output
Follow `__RUN_DIR__/skill/SKILL.md` strictly (Result line, Revision line, Findings with `blocking`/`non-blocking` and `Confidence`, max 3 non-blocking) and write the complete review report to `__RUN_DIR__/review.md`.
Reply concisely with the path to `__RUN_DIR__/review.md` and the Result line.
