Read-only analysis; do not edit anything. Working directory: a checkout of an AI-agent skills repository.

Question: why do the v4 runs of the `address-review` + `root-cause-fix` skills take many more review iterations than the v3 runs, and what should change in the skills so the loop stops when it should, while the skills stay useful for a wide range of reviews and fixes (not just these three cases)?

Material:
- Skills under test in v4: the working tree, `agent-packages/address-review/.apm/skills/address-review/SKILL.md` and `agent-packages/root-cause-fix/.apm/skills/root-cause-fix/SKILL.md` (commit `bbc1e41369e20ef379bfb8e9b4efb5015dc47b0a` holds the exact text the runs used).
- Skills under test in v3: `git show 6823134c:agent-packages/address-review/.apm/skills/address-review/SKILL.md` and `git show 6823134c:agent-packages/root-cause-fix/.apm/skills/root-cause-fix/SKILL.md`. `git diff 6823134c bbc1e41369e20ef379bfb8e9b4efb5015dc47b0a -- agent-packages/address-review agent-packages/root-cause-fix` shows what changed.
- Runs: `research/root-cause-fix/cases/{grouping,family,quiet}/results/`. v4 runs are `v4-{1,2}-{opus,sonnet}-medium/`, v3 runs `v3-{1,2}-{opus,sonnet}/`. Each has `run.txt` (cost; turns and duration are unreliable for resumed sessions) and `results/` with `independent-review.md` (step-5 rounds), `final-review.md` (step-6 runs), `address-ledger.md`, `plan.md`, `fix.diff`, `hand-back.md`. Each case's `README.md` and `prompt.md` describe the task and the checks. Ignore any runs still being written (names ending in `-sol-high` or `-terra-high`).
- Graders' notes on the v4 runs: `grade-v4-grouping.md`, `grade-family.md`, `grade-quiet.md` in the same directory. Treat them as claims to check, not facts.
- The standard for skill text: `the agent-instruction-authoring skill`.

Do:
1. Count, per run, independent-review rounds, final-review runs, and commits, for v3 and v4. Then, for the v4 runs with the most rounds, read the rounds and classify what each round's findings were about (a defect in the product code the review is addressing; the run's own new tests; the run's own new check or lint; docs or wording; hypothetical inputs or mutants with no wrong result at HEAD; scope creep beyond the findings) and which commit each round triggered.
2. Name the mechanism: which sentences of the v4 text (file:line) make the agent start each extra round, and how the v3 text differed there. Separate model behavior that no text change would fix from what the text causes.
3. Propose changes, smallest first, preferring deletion and redrawing over adding text. For each: the sentence(s) to change, the new wording or the deletion, the class of situations it governs, and two inputs outside these three cases where it must still do the right thing (for example a security fix whose review finds a missed path; a fix whose new test is itself wrong; a large human review with many threads; a docs-only change; a repository with no tests). Say for each what failure the change could cause on such an input, and how the text guards against it. Keep the cost of a run proportional to the change it makes.
4. Also note any other recurring v4 failure in the graders' notes that the text causes (for example records that carry a `Check: none` line, a record for an excluded class, skills the agent never loads), with the sentence responsible.

Prefer few, well-evidenced points with file:line and quotes. End with: a verdict paragraph on the cause, the proposed changes as a numbered list, and a table of the round counts.
