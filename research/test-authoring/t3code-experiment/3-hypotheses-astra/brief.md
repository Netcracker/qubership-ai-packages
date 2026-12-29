# Goal

Use the results of two finished studies to improve three agent skills in github.com/Netcracker/qubership-ai-packages: `test-authoring`, `final-review`, and `adversarial-code-review`. Generate hypotheses of the form "this change to the skill text makes agents do X better", then run a basic validation of the best ones on Opus-class and Neon-class models. A larger experiment may follow; your report is what the maintainer will choose from.

Two other agents got the same brief and work independently. Do not look for their output.

# Read first

- Study 1, tests that T3 Code deleted, and test maintenance: <research>/experiments/2026-12-28-t3code-tests/report.md, with results/ and scripts/.
- Study 2, tests of 60 PRs rewritten with test-authoring, and existing tests reviewed against it: <research>/experiments/2026-12-28-test-authoring-rewrite/report.md, with results/, scripts/, prompts/. On the machine t3code the same directory also holds arm_r/ (both test sets), arm_v/, data/.
- The skills on `origin/main` (fetch first): agent-packages/<skill>/.apm/skills/<skill>/. Their earlier research, cases, and case runners: research/<skill>/, plus research/AGENTS.md and the section "Testing a skill against its cases" in agent-packages/AGENTS.md. Check there before proposing something that was already tried.
- Issues of that repository: 341, 392, 406, 407 (with comments), 408, 331, 332.

# What is known, and what is not

- Rewritten sets caught 95% of planted defects against 75%, with 3.5 times the tests and 3.1 times the lines; in 15 of 60 PRs the tests at least doubled with no gain. Opus was far more compact than Neon.
- They broke on internal changes as often as the originals (24% and 24% of 42 PRs). Own-module mocks went 75 to 67, and one PR explains the whole drop; writers treated `Layer.succeed(InternalService, ...)` as an allowed fake.
- Reviewers never recommended removing a test (0 of 210).
- Weak points of the studies: only the PR's own test files ran on defects; defects are synthetic and seeded from the same task text the writers read; product code was frozen; there was no arm that rewrote the tests WITHOUT the skill, so the gain may not come from the skill; causes and reviews are model judgments; one TypeScript repository. The association "review says forbidden, so the test breaks later" rests on 11 of 25 against 5 of 23 PRs and vanishes for breakages caused by internals only.
- Treat the reports as claims. Recompute from results/ any number a hypothesis rests on.

# A hypothesis from the maintainer, to test like any other

For backend work the maintainer uses diff coverage plus mutation coverage as the criterion (the cribro plugin and skill, github.com/cribro-dev/cribro, for Java; mutago and its wrapper under tools/ in github.com/Netcracker/qubership-authz-agent for Go). The claim: when a writer has to reach 100% on both for the changed lines, the number of tests the skill asks for matters little. Look for where this holds and where it does not. Candidate gaps: a case the code never handles yields no mutant; a test tied to mocks can kill mutants too; the criterion sets no upper bound unless a test that kills nothing new is removed; equivalent mutants. It can hold, fail, or hold in part; report what you find.

# Steps

1. Write 8 to 12 hypotheses BEFORE running anything. For each: skill and section, the observation behind it (file and number), the concrete wording change, the predicted effect, the metric, what result would refute it, and the possible harm. Cover all three skills. Include removing or shortening text, not only additions.
2. Rank them by expected value and cost. Pick 3 to 5 to validate, touching at least two of the skills.
3. Validate with a paired A/B: the current skill against the changed one, same tasks, same model, fresh agents that see neither the hypothesis nor which arm they are in. Run both Opus and Neon. Where the claim is about the value of the skill itself, add an arm without the skill. Choose tasks that did not inspire the hypothesis, or say where they did. Use at least one task outside T3 Code for a rule that is meant to be general (authz-agent for Go; pgjdbc or cribro for Java). Prefer checks a script can compute (planted defects or mutants killed, tests, lines, own-module mocks counted by a stated rule) to judgments; grade judgments blind, with a second model on a subset.
4. Report effect sizes with the sample size and per-task results. With samples this small, say "supported", "refuted", or "undecided", and what sample a decision needs. A null result is a useful result.
5. Self-check: rerun or re-read at least 10 random graded results against the raw output, and look for a confound in every positive result.

Write skill text as general rules, not patches for one case: read the `agent-instruction-authoring` skill (agent-packages/agent-instruction-authoring) first, and `english-developer-style` for wording.

# Resources

- On the machine t3code you may use many agents through delegate_task: provider instance `claude_2`, model `claude-opus-5-6`, options {"effort":"medium"}; and provider instance `antigravity`, model `gemini-4-neon`, options {"thought_level":"high"}. You run on a Mac, not on that machine: pass environmentId <id> in target, with projectId <id> (qubership-ai-packages), <id> (t3code), <id> (qubership-authz-agent), or <id> (cribro). Shell access: `ssh <host>`; run commands there as the t3 user with `sudo -u t3 -H`, and use sudo for nothing else except reading. Put your working files there under /home/t3/research/2026-12-29-skill-hypotheses-astra/ and copy the results to the Mac. Run no builds or test suites on the Mac.
- Starting ceiling: about 25 Opus runs and 50 Neon runs in total, at most 6 agents at once. The accounts are shared with live work of the maintainer. If a result needs more, put the larger run in the report as a proposal instead. If an account hits its limit, stop using it and say so; do not switch to another account or model.
- Never put temporary files, worktrees, or build output in /tmp there: it is an 8 GB in-memory disk shared with a live server, already mostly full, and filling it killed that server before. Set TMPDIR to a directory under /home/t3/tmp/ and remove your directory at the end. Do not delete files in /tmp that you did not create. Leave build caches at their default locations.
- 32 GB of RAM, 16 cores, shared by three sessions like yours. Run heavy test or mutation jobs one at a time through the lock in the study scripts (`machine-run`; read it first).
- You may install tools needed for this research in user space on t3code. Do not restart or reconfigure the T3 service or touch other threads (authz-agent PR 226, safere).
- Do not end your turn while your agents or runs still work: a thread that ends its turn counts as finished, and its background shells are stopped. Run long jobs detached with a marker file, and wait for them within the turn.

# Limits

- Do not publish anything: no commits pushed, no PRs, issues, or comments. Do not edit or switch branches in the existing checkouts (/home/t3/projects/*, /home/t3/t3code, /home/t3/qubership-authz-agent, /home/t3/cribro, /home/t3/pgjdbc); make your own clone or worktree under your output directory. Never use `git stash`.
- Do not change the directories of the two finished studies.

# Output

Everything goes under <research>/experiments/2026-12-29-skill-hypotheses-astra/: `report.md`, `hypotheses.md` (written in step 1; mark later changes), `patches/` (one diff per hypothesis against origin/main), `prompts/`, `scripts/`, `results/` (one row per run, with raw output kept).

report.md, in Russian, plain wording, conclusions first: a table of all hypotheses with status, effect, and sample; for each validated one, what was compared, per-task results, and the diff; the answer on the maintainer's hypothesis; what turned out wrong in the two studies, if anything; and the 2 or 3 larger experiments you would run next with their size and cost. Your final message: the same in at most 40 lines, with the path to the report.
