Read-only analysis; do not edit anything. Working directory: a checkout of an AI-agent skills repository.

Question: what do the v6 pilot runs of the `address-review` + `root-cause-fix` skills show, compared with v5 and v4, and what should change in the skills next, while they stay useful for a wide range of reviews and fixes (not just these cases)?

Material:
- Skill texts: v6 is commit `fc9b4c0b7154a4c45fee406e58075597fc7cce76` (also the working tree), v5 is `c97ac197bd07b675a2eea8bd14b76dced24fe555`, v4 is `bbc1e41369e20ef379bfb8e9b4efb5015dc47b0a`. Files: `agent-packages/address-review/.apm/skills/address-review/SKILL.md`, `agent-packages/root-cause-fix/.apm/skills/root-cause-fix/SKILL.md`. The only v5->v6 change is in address-review section 2 (`git diff c97ac197bd07b675a2eea8bd14b76dced24fe555 fc9b4c0b7154a4c45fee406e58075597fc7cce76 -- agent-packages`): what counts as a proposal (a result on an input outside the domain stated for the code) and contradicting domains going to the user.
- Runs, under `research/root-cause-fix/cases/<case>/results/`:
  - v6: `grouping/results/v6-1-opus-medium`, `grouping/results/v6-1-sol-high`, `deliverable-check/results/v6-1-opus-medium`, `deliverable-check/results/v6-1-sol-high` (one run per cell; `sol` is gpt-6.2-sol through the Codex CLI, whose IR/FR reviewers may be subagents).
  - v5: `grouping/results/v5-1-opus-medium`, `deliverable-check/results/v5-1-opus-medium`.
  - v4: `grouping/results/v4-{1,2}-{opus,sonnet}-medium`, `grouping/results/v4-{1,2}-sol-high`, `-terra-high`.
  Each has `run.txt` and `results/` with `independent-review.md` (step-5 rounds), `final-review.md` (step-6 runs), `address-ledger.md`, `plan.md`, `fix.diff`, `hand-back.md`, check and test outputs. Each case's `README.md` (the checks), `prompt.md` (the task and the user's answers), `fixture/`, and `files/` describe it. `deliverable-check` is new; its `probe.py --fix <abs path to fix.diff>` compares the check with a docstring reference (both v6 runs pass it).
- Grader notes on v4 Codex runs: `grade-v4-codex.md`. The orchestrating session's preliminary reading of v6 and a draft of next changes: `v6-v7-draft.md`. Treat both as claims to check, not facts.
- The standard for skill text: `the agent-instruction-authoring skill`.

Do:
1. Grade each v6 run against its case's README checks, with evidence (file:line or a quote). Count IR rounds, FR runs, commits, ledger rows; compare with v5 and v4 of the same case.
2. Did the v6 section-2 rule change what the agents did? For each run, find the findings that are about inputs outside a stated domain and say how the run classified them and why (quote the ledger/plan). Where a run ignored or misapplied the rule (e.g. grouping v6-1-sol fixing Unicode case folding and duck-typed catalogs), say whether the text is ambiguous there or the model did not apply it, and what in the text would have to change.
3. For the remaining review loops (rounds whose findings are regressions of the run's own fixes), name the mechanism: which decision of which fix each round found wrong, and which sentence of v6 (file:line) should have stopped it earlier or did stop it. Separate model behavior no text would fix from what the text causes.
4. Evaluate the draft in `v7-draft.md`: would it have changed these runs, does it hold for a class of situations (give two inputs outside these cases where it must fire and one where it must stay quiet), could it cause harm (e.g. an agent narrowing a real defect away), and is there a smaller or better-placed change (prefer redrawing or deleting existing text). Also judge: Opus grouping v6 ran final-review four times after fixes to its own check's docstring and tests, against step 6 — text or model?
5. Note anything else recurring (records for excluded classes, duplicate check diagnostics, unreviewed commits left at the end, a major regression left at HEAD) with the responsible sentence.

Prefer few, well-evidenced points with file:line and quotes. End with: a verdict paragraph, the proposed changes as a numbered list (smallest first, each with exact wording), and a table of rounds/runs/commits/rows per run.
