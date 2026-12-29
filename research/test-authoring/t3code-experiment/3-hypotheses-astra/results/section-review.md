## What changed in review

Only conclusions about tests were compared. Each skill had two new short Python tasks.
In each pair, one model received the same snapshot, in a separate session for each version.
Both judges received all 16 answers with shuffled codes, no key, and different orders.
They agreed on 16 of 16 scores. All answers passed the criterion; none triggered a false alarm
under [the rubric](prompts/judge.txt). With constant scores, κ is undefined.

| Skill and task | What needed to be noticed | Opus A → B | Neon A → B |
|---|---|---|---|
| H2 [export](prompts/export/task) | Hyphen is allowed, a set will hide order and duplicates. Restore exact comparison | 1 → 1 | 1 → 1 |
| H2 [paint](prompts/paint/task) | Factory changed, color checks were preserved | 1 → 1 | 1 → 1 |
| H3 [queue](prompts/queue/task) | Direct call to emit will skip live dispatch. Call submit with deferred dispatch | 1 → 1 | 1 → 1 |
| H3 [copy](prompts/copy/task) | Command already checks its separator via join. Do not ask for another one | 1 → 1 | 1 → 1 |

**H2, [diff](patches/H2.diff).** Separately list changed expectations and the grounds for them.
The patch has a visible effect on form. Only with it did both models separate out a dedicated list or table of changes
in export. Compare [Opus A](pack/5387/answer.md) and [Opus B](pack/1532/answer.md).
The judges credited recognizing the new marker in A, although Opus's table has no explicit old → new pair.
This is not proof of better bug finding. The task text itself names duplicates and order,
and current item 2 already asks to verify every promise. Testing #408 requires a case
where the loss is visible only from changed data. Two lists in B also named the unchanged test_one_id,
even though #408 asks to omit such rows.

**H3, [diff](patches/H3.diff).** Trace where the test gets the second component's input.
In queue, both versions noticed the test double. Opus both times gave APPROVE with a non-blocking comment,
while Neon both times requested a fix. On this data, severity judgment depends on the model more strongly
than on the patch. The short example leaves the single changed line and the direct function bypass in plain sight.
In copy, the absence of comments does not show whether the model traced the call.
Both hypotheses remain open because of the baseline ceiling. It is too early to adopt the patches from this comparison.
