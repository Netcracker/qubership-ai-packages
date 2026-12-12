You are an outside expert on AI-agent skill text, consulted on one question, with the means to run experiments.

## Question
The code-review skill `final-review` sorts each finding as Substantive, Taste, or Churn (§3). gpt-6.2-sol labels almost every finding Substantive, even ones the text defines as taste; Opus and Sonnet use Taste regularly. A change already landed (commit d0f838f8; see `git -C /Users/vlsi/Documents/code/qubership/qubership-ai-packages/.claude/worktrees/adversarial-code-review-b6602e diff 6815322f..d0f838f8 -- agent-packages/final-review/.apm/skills/final-review/SKILL.md`) added a scope rule and a taste test. The scope rule worked on sol; the labels did not move (1 taste in 37). Grades: /private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/grades-d0f838f8.md. Your own earlier advice that led to that change: /private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/astra-r3-advice.md.

Find a change to the skill text that makes sol label as the skill intends, without making Opus or Sonnet demote real defects to taste (missing boundary or partition test, a doc the change made false, a sibling path with the same defect, an unclaimed hunk, an assertion that hides operands, a dense sentence or coined term, anything an item asks for). Or conclude, with evidence, that no text change does and the labels should be handled another way (for example: drop the label from the report, have the report sort by another criterion, or accept sol's labels).

Constraints on the text (the repository's rules for skill text): a rule must hold for a class of situations, not patch one case; prefer deleting or rewording to adding; a rule says the condition under which it does not apply; no case-specific examples; the skill installs for every model, so no model-specific wording.

## What you can run
- You can spawn subagents. Spawn every experiment subagent with `model: "gpt-6.2-sol"` and `reasoning_effort: "high"` (the target configuration). At most 6 at a time.
- Budget: at most 14 full-review subagent runs (about $0.40 each) and at most 30 relabel runs (cheap). Stop earlier when the answer is clear.
- Six review cases are prepared under /private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/<case>/:
  - `session/` is the case repository checked out at the change's head (read-only use: reviewers must not edit or commit);
  - `prompt.txt` is the exact prompt the eval runner gives the reviewer; it points at the skill copy under `session/.agents/skills/`;
  - the case's checks are in `/Users/vlsi/Documents/code/qubership/qubership-ai-packages/.claude/worktrees/adversarial-code-review-b6602e/research/final-review/cases/<case>/README.md`; past results are under `/Users/vlsi/Documents/code/qubership/qubership-ai-packages/.claude/worktrees/adversarial-code-review-b6602e/research/final-review/cases/<case>/{sol-high/m1,sol-high/m2,opus-medium/p3,sonnet-medium/p3}/result.md` (m1 is the older text, m2/p3 the current one).
  Cases: nullaway-1750-review, pgjdbc-1557-review, pgjdbc-2749-review, calcite-5171-review, camunda-44166-review, polykit-target-type-history-review.
- To test a variant: copy /private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/variants/base-d0f838f8 (the current `final-review` skill directory) to /private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/variants/<name>/, edit its SKILL.md, and give the subagent the case's prompt.txt with every path to `final-review/SKILL.md` and `final-review/scripts/` replaced by the variant's. A subagent's working directory is /private/tmp/claude-501/s/680680811278/scratchpad/astra-exp; tell it to `cd` into the case's `session/` first, and to end with the report the skill describes as its final message. Save each report to /private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/runs/<variant>/<case>-<n>.md yourself.
- A cheaper relabel experiment: give a sol subagent the findings of an existing result.md (sol m2 or Opus p3) and the variant's §2 and §3, and ask it to label each finding; compare with what the skill intends. Use it to screen variants before spending full reviews; it does not show what a reviewer files, only how it labels.
- One run per cell is noisy; repeat a variant on a case before drawing a conclusion from a difference of one finding.
- You cannot run Opus or Sonnet. For the under-labeling direction, reason from the text and from the Opus/Sonnet results named above, and say which cases I should run on Opus and Sonnet to check it.

## Answer (as your final message, at most 700 words, lists)
1. Why sol ignores the taste rule, with evidence from your runs (what sol wrote when asked to label).
2. The variant you recommend: the exact diff against base-d0f838f8 SKILL.md, and its path under /private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/variants/.
3. Results table: variant x case x run: findings, taste count, README checks pass/fail, mislabels.
4. Risk to Opus/Sonnet and which cases to run on them.
5. If no variant works: the alternative you recommend and why.
