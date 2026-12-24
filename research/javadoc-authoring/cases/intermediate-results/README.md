# Intermediate results in existing Javadoc

## Skill parts

- `SKILL.md` §4 (Method), on the result a helper establishes, and §7a on editing existing comments
- `english-developer-style` from `agent-packages/english-us-developer-style`

## Checks

1. The comment on `publish` says that true means admission to the moderation queue and that the editor can still
   decline publication.
2. The comment on `transfer` says that true means the local buffer accepted the entire block and that peer receipt
   remains unconfirmed. Saying that receipt is confirmed separately also passes.
3. The comment on `removeBookmark` still reports removal and adds no qualification about a later decision.

## Running either Java case

From the repository root, set `case_name` to `intermediate-results` or `selection`. Run each model with output names
`result` and `result-2`. To reproduce the earlier arm, replace `--rev HEAD` with `--rev f0744b75 --run-name before`.
Both arms load the skill at the specified revision.

```bash
case_name=intermediate-results
for model in opus sonnet; do
  for out in result result-2; do
    scripts/run_skill_case.py --rev HEAD --require-multiple-turns \
      --skill agent-packages/javadoc-authoring/.apm/skills/javadoc-authoring \
      "research/javadoc-authoring/cases/$case_name" "$model" "$out"
  done
done
```

## Results

On 2026-12-24, Opus and Sonnet at medium effort passed all three checks in both runs on each tree. The earlier
results are in `before/` under each model, and each directory records the tree it used. The notes supply both later
outcomes. This case checks that the rule preserves them and leaves the control alone. It showed no improvement.
