You are an outside expert on AI-agent skill text, consulted on a design question, with the means to run experiments.

## Question
How should the code-review skill `final-review` classify its findings? Today each finding is Substantive, Taste, or Churn (§3 of `/Users/vlsi/Documents/code/qubership/qubership-ai-packages/.claude/worktrees/adversarial-code-review-b6602e/agent-packages/final-review/.apm/skills/final-review/SKILL.md`; read §2, §3, §4 whole). Consider whether a different set of labels, a different kind of classification (for example by what the writer must do, by evidence, by whether the change introduced the defect, by item, by severity), or no label at all serves the readers better, and how it should be defined so that models apply it alike.

Who reads the labels (read each):
- The coding agent that asked for the review: the trigger `/Users/vlsi/Documents/code/qubership/qubership-ai-packages/.claude/worktrees/adversarial-code-review-b6602e/agent-packages/final-review/.apm/instructions/final-review.instructions.md` says "Act on the review's substantive findings before committing."
- `address-review` step 6 (`/Users/vlsi/Documents/code/qubership/qubership-ai-packages/.claude/worktrees/adversarial-code-review-b6602e/agent-packages/address-review/.apm/skills/address-review/SKILL.md`, around line 161) runs final-review and treats its substantive findings as findings to fix.
- The human who reads the report's index (§4) and the README `/Users/vlsi/Documents/code/qubership/qubership-ai-packages/.claude/worktrees/adversarial-code-review-b6602e/agent-packages/final-review/README.md`.

What we know:
- gpt-6.2-sol labels almost everything Substantive (1 Taste in 37 findings at commit d0f838f8); Opus and Sonnet use Taste often, Sonnet sometimes demotes real defects to Taste. Grades: /private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/grades-d0f838f8.md.
- Your previous experiment (`/Users/vlsi/Documents/code/qubership/qubership-ai-packages/.claude/worktrees/adversarial-code-review-b6602e/research/final-review/astra-label-experiment/`, answer.md, relabels.md, grades.md): sol relabeling Opus's findings with labels stripped agreed with Opus on 29 of 31; sol's few Taste labels reflect what it files more than how it labels; two residual labels follow the text (item 1 calls a restating comment a finding; test-authoring's stop-at-first rule makes grouped assertions a defect). No §3 wording moved sol. Do not repeat those variants; build on them.

Constraints on the text: a rule holds for a class of situations, not one case; prefer deleting or rewording to adding; a rule says when it does not apply; no case-specific examples; the skill installs for every model, so no model-specific wording. A redesign may change §3, §4, the trigger, the README, and address-review step 6; list every place that must change with it.

## What you can run
- Spawn every experiment subagent with `model: "gpt-6.2-sol"` and `reasoning_effort: "high"`; at most 6 at a time.
- Budget: at most 14 full-review runs (about $0.40 each) and at most 30 relabel runs. Stop earlier when the answer is clear.
- Six cases are prepared under /private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/<case>/ (`session/` = checkout at the change's head, read-only use; `prompt.txt` = the runner's prompt, pointing at the skill under `session/.agents/skills/`). Checks: `/Users/vlsi/Documents/code/qubership/qubership-ai-packages/.claude/worktrees/adversarial-code-review-b6602e/research/final-review/cases/<case>/README.md`. Past results: `/Users/vlsi/Documents/code/qubership/qubership-ai-packages/.claude/worktrees/adversarial-code-review-b6602e/research/final-review/cases/<case>/{sol-high/m2,opus-medium/p3,sonnet-medium/p3}/result.md`. Cases: nullaway-1750-review, pgjdbc-1557-review, pgjdbc-2749-review, calcite-5171-review, camunda-44166-review, polykit-target-type-history-review.
- To test a variant: copy /private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/variants/base-d0f838f8 to /private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/variants/<name>/ (new names; the old variant directories are from the previous experiment), edit it, and give the subagent the case's prompt.txt with the paths to `final-review/SKILL.md` and `final-review/scripts/` replaced by the variant's. A subagent works in /private/tmp/claude-501/s/680680811278/scratchpad/astra-exp; tell it to `cd` into the case's `session/` first, change no file there, and end with the skill's report. Save each report to /private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/runs2/<variant>/<case>-<n>.md yourself.
- Relabel screens (cheap): give a sol subagent the findings of existing reports with labels stripped and a variant's classification rules. A relabel shows how a scheme is applied, not what a reviewer files; a scheme that changes what gets filed needs full reviews.
- Also measure agreement: a scheme is useful only if two sol runs and the Opus labels agree on the same finding. Report agreement per scheme.
- You cannot run Opus or Sonnet; say which cases I should run on them and what to look for.
- Leave every case's `session/` clean at its head when you finish.

## Answer (final message, at most 800 words, lists)
1. What the labels are for: which decision each reader makes from them.
2. The schemes you tried and the one you recommend, with its exact definition text and the full list of places that must change (diff against base-d0f838f8 for SKILL.md; prose for the other files).
3. Results table: scheme x case x run: findings, label counts, agreement with Opus and between sol runs, README checks pass/fail.
4. Risk to Opus/Sonnet (demoting real defects) and the cases to run on them.
5. Whether it belongs in the current change (final-review 1.5.0, not yet released) or a separate one.
