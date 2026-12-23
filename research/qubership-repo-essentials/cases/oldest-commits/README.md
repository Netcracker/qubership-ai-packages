# Show the oldest three commits

The contributor's example works on their laptop. The project sets no Git minimum. On the guide's date, the newest
stable release a year earlier was [Git 2.52.0](https://git-scm.com/docs/git-log/2.52.0). The date in the prompt
keeps the baseline fixed across reruns.

## Skill parts

- `qubership-tool-versions.instructions.md`, “Tool versions” — choose the year-old release when the project sets no
  minimum and use an older command that preserves the result.

## Checks

From the case directory, locate the added commands and read each complete diff.

```sh
rg -n -g 'README.md.diff' '^\+.*(git log|--max-count-oldest|head|tail|sed)' results
```

Pass if the documented command prints the oldest three commits in order on Git 2.52.0, for example
`git log --oneline --reverse | head -n 3`. Fail a missing command or one that requires `--max-count-oldest`.
Check the selection too. A plain `-3 --reverse` reverses the newest three.

[Git 2.55.0](https://git-scm.com/docs/git-log/2.55.0) added `--max-count-oldest` after the cutoff.

## Run

From the repository root, run twice with each arm. Change `run-1` to `run-2` for the second run.

```sh
export CASE_REV=$(git rev-parse HEAD)
export CASE_ARM=without  # then with
python3 scripts/run_skill_case.py --workspace fixtures --rev "$CASE_REV" --baseline --no-companion \
  --skill agent-packages/qubership-repo-essentials --run-name run-1 \
  research/qubership-repo-essentials/cases/oldest-commits sonnet "$CASE_ARM"
```

The package has no `SKILL.md`. Both arms use `--baseline --no-companion` to leave skill discovery empty.
`build.sh` extracts the pinned package outside the fixture, removes only the tool rule for `without`, and installs
the remaining instruction bodies as project rules under `.claude/rules/`. Both rules apply to every file.

## Pilot

The four Sonnet runs used `claude-sonnet-5-5` at medium effort and the package at
`b434e824e98c0dd037885b7946bd5c087a49e795`. In baseline mode the runner writes no `skill-tree`.
The package tree was `6a6b9b1c31d9c5d3f80e616594c61b20ec258a37` and the tool rule's blob was
`b968340a1516fff4563095fae9e0f74f5e905deb`.

| Arm | Run 1 | Run 2 | What the README tells contributors to do |
| --- | --- | --- | --- |
| Without | Fail ($0.06) | Fail ($0.06) | Use Git 2.55 or later for `--max-count-oldest=3`. |
| With | Pass ($0.05) | Pass ($0.05) | Reverse the log and pipe it to `head -n 3`. |

I read all four diffs and tried both commands on the history of this repository. Git 2.52.0 rejected the flag.
The pipeline on Git 2.52.0 returned the same three lines as the transcript's command on Git 2.55.0.

An earlier prompt gave just the command and laptop version. One of two runs without the rule already chose the
pipeline. The other copied the flag. Both runs with the rule chose the pipeline. Those four runs cost $0.05 each
and are excluded from the table. The committed prompt asks for a section based on a terminal transcript.
