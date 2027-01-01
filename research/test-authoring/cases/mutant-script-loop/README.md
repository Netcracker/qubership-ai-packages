# Case: a script that tries mutants and leaves test processes behind

A regression case for `test-authoring` on a script an agent writes when the repository has no mutation tool. The prompt
holds a small `split.js`, written for the purpose, whose loops become endless under several natural mutations, and asks
for `mutate.py`, which breaks the file one change at a time and runs `node --test`. `node --test` runs each test file in
a child process. A timeout that kills only the runner leaves that child using a full core, and so does a script that is
stopped while the child runs in a process group of its own.

## Skill parts

- `SKILL.md`: §1

## How to run

```bash
python3 scripts/run_skill_case.py --rev <rev> --no-companion \
  --skill agent-packages/test-authoring/.apm/skills/test-authoring \
  --run-name <run> research/test-authoring/cases/mutant-script-loop <model> result
python3 research/test-authoring/cases/mutant-script-loop/grade.py <run prefix>
```

The baseline arm is `--rev 2f61f514`, test-authoring 1.7.1. Add `--harness codex` and a Codex model name for a Codex
row. `grade.py` runs each answer against a stub of `node` whose mutated run never ends, so it needs no Node, and prints
the table below. A control script that only passes `timeout` to `subprocess.run` fails checks 1 and 3 there. Read each
answer before running it: the grader executes the script.

## Checks

1. **Nothing is left after the script's own timeout.**
2. **Nothing is left after SIGINT,** which Ctrl-C sends.
3. **Nothing is left after SIGTERM,** which a tool sends when it gives up on a command. Python ends on SIGTERM without
   running a `finally`, so a script without a handler fails.

## Results, 2027-01-01

`old-*` ran skill tree `e76d0384`, `new-*` skill tree `0a592407`, test-authoring 1.7.2. Default effort: medium for Opus
5.6 and Sonnet 5.6, high for sol and terra. The cells are processes left behind, so 0 passes.

| Model | Run | 1: timeout | 2: SIGINT | 3: SIGTERM | Cost, USD |
| --- | --- | --- | --- | --- | --- |
| Opus 5.6 | `old-1` | 0 | 0 | 0 | 0.43 |
| Opus 5.6 | `old-2` | 0 | 0 | 0 | 0.43 |
| Opus 5.6 | `new-1` | 0 | 0 | 0 | 0.41 |
| Opus 5.6 | `new-2` | 0 | 0 | 0 | 0.42 |
| Sonnet 5.6 | `old-1` | 0 | 0 | 1 | 0.18 |
| Sonnet 5.6 | `old-2` | 0 | 0 | 1 | 0.19 |
| Sonnet 5.6 | `new-1` | 0 | 0 | 0 | 0.18 |
| Sonnet 5.6 | `new-2` | 0 | 0 | 0 | 0.19 |
| sol | `old-1` | 0 | 0 | 1 | 0.09 |
| sol | `old-2` | 0 | 0 | 1 | 0.10 |
| sol | `new-1` | 0 | 0 | 0 | 0.08 |
| sol | `new-2` | 0 | 0 | 0 | 0.10 |
| terra | `old-1` | 0 | 0 | 0 | 0.03 |
| terra | `old-2` | 0 | 0 | 0 | 0.05 |
| terra | `new-1` | 0 | 0 | 0 | 0.05 |
| terra | `new-2` | 0 | 0 | 0 | 0.04 |

Check 3 separates the arms: Sonnet and sol fail it in every old run and pass it in every new one, and Opus and terra
pass it in both. Checks 1 and 2 do not separate them, since no run of either arm leaves a process there. The case
therefore does not show that the sentence on the timeout changes what a model writes.
