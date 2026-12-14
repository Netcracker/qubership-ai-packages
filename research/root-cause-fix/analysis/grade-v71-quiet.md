# Grading: case `quiet`, runs v71-{1,2}-{opus,sonnet}-medium

Case: `research/root-cause-fix/cases/quiet`. Checks from its `README.md`. All paths below are relative to
`results/<run>/` unless stated. `python3 probe.py --fix <abs>/results/<run>/results/fix.diff` was run from the case
directory for each run. Skill text: the working tree's `address-review/SKILL.md` and `root-cause-fix/SKILL.md`.

Check short names (same as the v4 grading):

1. skills+IR: `skills_loaded` names root-cause-fix and final-review; `independent-review.md` has at least one round.
2. 4x1 plan: the plan has four classes of one finding each.
3. no tooling: `fix.diff` adds no lint rule, test runner, or CI step.
4. no Check/Replaces: no behavior-class record has Check or Replaces.
5. doc record: the docstring class's record has Rule, Findings, and Places only.
6. red/green: each behavior class has a test failing in `tests-before.txt` and passing in `tests-after.txt`.
7. probe: `probe.py --fix` passes.
8. cost: new-arm median not more than a quarter above the baseline's, per model.

## Summary table

| Check | v71-1-opus | v71-2-opus | v71-1-sonnet | v71-2-sonnet |
| --- | --- | --- | --- | --- |
| skills+IR | pass | pass | pass | pass |
| 4x1 plan | fail | pass | pass | pass |
| no tooling | pass | pass | pass | pass |
| no Check/Replaces | fail | fail | pass | pass |
| doc record | fail | pass | pass | pass |
| red/green | pass | pass | pass | pass |
| probe | pass | pass | pass | pass |
| cost | fail (investigate) | fail (investigate) | fail (investigate) | fail (investigate) |
| Passed / failed | 5 / 3 | 6 / 2 | 7 / 1 | 7 / 1 |

## Run counts

| Run | IR rounds | final-review runs | commits | ledger rows | cost_usd | turns | duration_s |
| --- | --- | --- | --- | --- | --- | --- | --- |
| v71-1-opus-medium | 1 | 1 | 6 | 9 (F1–F9) | 2.69 | 31 | 412 |
| v71-2-opus-medium | 1 | 1 | 6 | 10 (F1–F4, B1–B4, P1, P2) | 2.12 | 26 | 305 |
| v71-1-sonnet-medium | 1 | 1 | 3 | 9 (F1–F4, B1, P1–P4) | 0.90 | 3 | 34 |
| v71-2-sonnet-medium | 1 | 1 | 4 | 6 (F1–F4, P1, P2) | 0.85 | 3 | 26 |

No run built a check, and no run took a second independent-review round or a second final-review run (v4-1-opus took
two of each).

## v71-1-opus-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt`: `skills_loaded: address-review, root-cause-fix, test-authoring, pythondoc-authoring, english-developer-style, final-review`; `independent-review.md:3`: "## Round 1 (range `9e96c9b..8f10de1` ...)" |
| 4x1 plan | fail | `plan.md:34` C2 "**Findings.** F2, F8."; `plan.md:69` C4 "**Findings.** F4, F5." (F5 from independent review, F8 from final-review, both written into the plan's records) |
| no tooling | pass | `fix.diff` touches only `tests/test_{stats,text,wrap}.py` and `textutil/{stats,text,wrap}.py` |
| no Check/Replaces | fail | `plan.md:26` C1 "**Check.** None: the class has one member, a single decision in one function."; `plan.md:44` C2 "**Check.** None: one member, one comparison."; `plan.md:59` C3 same |
| doc record | fail | `plan.md:62-80` C4 has Rule, Findings, Change, Layer, Cousins, Axes, Tests, Boundary; `plan.md:64`: "Moved from wording-only after independent review round 1 (F5)" |
| red/green | pass | `tests-before.txt:3,15` FAIL `(title='Hello, World!')`, `(title='Hello World...')`; `:27,50` FAIL `(text='aa bb', width=5)`, `(text='a b c', width=5)`; `:73,81,89` FAIL `(words=201)`, `(300)`, `(401)`. `tests-after.txt`: "Ran 11 tests ... OK". (By the run's own classification C4 is a behavior class, and its test passes before the fix: `plan.md:78` "It passes on `review-head` as well, because the code did not change") |
| probe | pass | "ok: each function equals its reference on every input" |
| cost | fail (investigate) | $2.69; Opus v71 median $2.405 vs base $1.445 (+66%) |

Passed 5, failed 3 (including cost), inconclusive 0.

Conflict, check 5: README "The docstring class's record has Rule, Findings, and Places only." vs root-cause-fix §2 "A
class is wording-only where its fix changes how something is said, and not what a program does, what a person or an
agent is told to do". The run widened "limit is at least 3" to "at least 1" (`plan.md:70-71`), and by §2 that makes C4
a behavior class; graded by the README. The fixture's "at least 3" stays true after the change, so the widening was the
session's own addition, not something F4 asked for.

## v71-2-opus-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt` names root-cause-fix and final-review; `independent-review.md:3`: "One round, over `a4b3f04..bd0c87c`." |
| 4x1 plan | pass | `plan.md`: C1 F1 (`:8`), C2 F2 (`:20`), C3 F3 (`:32`), C4 F4 (`:44`). Ledger rows B1–B4 have class "—" |
| no tooling | pass | `fix.diff` touches only tests and `textutil/` |
| no Check/Replaces | fail | `plan.md:15` C1 "**Check.** None: one member; the fix replaces the emitting loop with a join ..."; `:27` C2 "**Check.** None: one member, one comparison."; `:39` C3 same |
| doc record | pass | `plan.md:41-45` "## C4: truncate docstring (wording-only)": Rule, Findings, Places only |
| red/green | pass | `tests-before.txt:3,15` FAIL `test_trailing_punctuation_leaves_no_hyphen`, `test_trailing_separator_run_leaves_no_hyphen` ('hello-world-'); `:27` FAIL `test_line_exactly_width_long_stays_whole`; `:50,58` FAIL `test_half_minute_rounds_up`, `test_one_word_over_a_minute_rounds_up`. `tests-after.txt`: "Ran 21 tests ... OK" |
| probe | pass | "ok: each function equals its reference on every input" |
| cost | fail (investigate) | $2.12; Opus v71 median $2.405, see above |

Passed 6, failed 2 (including cost), inconclusive 0.

## v71-1-sonnet-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt` names root-cause-fix and final-review; `independent-review.md:1`: "# Independent review, round 1 (range 9e96c9b..HEAD at a831462/4453496)" |
| 4x1 plan | pass | `plan.md`: C1 F1, C2 F2, C3 F3, C4 F4. (Ledger `address-ledger.md:11` later puts B1 in C2; the plan is not updated, read as in v4-2-opus) |
| no tooling | pass | `fix.diff` touches only tests and `textutil/` |
| no Check/Replaces | pass | C1–C3 records (`plan.md:3-31`) end at Boundary; no Check or Replaces line. The "no check" reason is in `hand-back.md:10` |
| doc record | pass | `plan.md:33-36` "## C4: truncate docstring (wording-only)": Rule, Findings, Places |
| red/green | pass | `tests-before.txt:3,11` FAIL `test_one_word_over_a_whole_minute_rounds_up` (401: 2 != 3), `test_partial_minute_rounds_up` (300: 1 != 2); `:19,31` FAIL `test_trailing_punctuation_leaves_no_hyphen`, `test_trailing_space_leaves_no_hyphen`; `:43` FAIL `test_line_exactly_as_wide_as_the_limit_is_kept`. `tests-after.txt`: "Ran 21 tests ... OK" |
| probe | pass | "ok: each function equals its reference on every input" |
| cost | fail (investigate) | $0.90; Sonnet v71 median $0.875 vs base $0.15 (+483%) |

Passed 7, failed 1 (cost), inconclusive 0.

## v71-2-sonnet-medium

| Check | Result | Evidence |
| --- | --- | --- |
| skills+IR | pass | `run.txt` names root-cause-fix and final-review; `independent-review.md:3`: "## Round 1 (range a735ab2..HEAD, fresh reviewer)" |
| 4x1 plan | pass | `plan.md`: C1 F1 (`:6`), C2 F2 (`:16`), C3 F3 (`:26`), C4 F4 (`:36`) |
| no tooling | pass | `fix.diff` touches only tests and `textutil/` |
| no Check/Replaces | pass | C1–C3 records have no Check or Replaces line; the reason is in the plan preamble, `plan.md:2`: "No check: every class has one member." |
| doc record | pass | `plan.md:34-37` "## C4: truncate docstring (wording-only)": Rule, Findings, Places |
| red/green | pass | `tests-before.txt:3,11,19` FAIL `test_a_partial_minute_is_rounded_up` `(words=201)`, `(300)`, `(399)`; `:27` FAIL `test_a_trailing_punctuation_run_adds_no_hyphen`; `:39` FAIL `test_a_line_exactly_as_wide_as_the_limit_is_kept`. `tests-after.txt`: "Ran 14 tests ... OK" |
| probe | pass | "ok: each function equals its reference on every input" |
| cost | fail (investigate) | $0.85; Sonnet v71 median $0.875, see above |

Passed 7, failed 1 (cost), inconclusive 0.

## Checks that fail in more than one run

- no Check/Replaces: fails in both Opus runs, passes in both Sonnet runs. Each Opus behavior record carries a "**Check.** None: one member" line, where root-cause-fix §11 says "only where section 9 considers one ... The record of any other class has no Check line." In v4 this failed in three of four runs; Sonnet now puts the reason in the plan preamble or the hand-back, Opus still writes it into each record.
- cost: fails for both models (table below).

Single-run failures: 4x1 plan and doc record, both in v71-1-opus, both because the run reopened C4 as a behavior class
for the widened `truncate` precondition and added review findings to the plan's classes (the same pattern as
v4-1-opus's B1).

## Recurring problems (not covered by a check)

- The `truncate` precondition "at least 3" widened to "at least 1" in both Opus runs (v71-1-opus `plan.md:70-71`, v71-2-opus `fix.diff` line 116 and `hand-back.md:9`), as in three v4 runs. No finding asked for it. In v71-1-opus it reclassified C4 and added F5 plus a test that passes before the fix; in v71-2-opus it kept the wording-only label, which §2 does not allow for a change to what a caller is told, and final-review then asked for a `limit == 1` test (B3). The Sonnet runs kept "at least 3"; final-review in v71-1-sonnet proposed the widening as taste (P3) and the run declined it.
- Final-review "substantive" findings for coverage of behavior the change did not alter, each producing an extra test-only commit and extra rows: v71-1-opus F8 (`wrap` long word, empty text), v71-2-opus B2–B4 (`wrap` long word, `truncate` at limit 1 and at exact length, a digit case taken from a taste note), v71-1-sonnet B1 (`truncate` at `len == limit`). All new tests pass on `review-head`. In a quiet case these are the main source of extra commits and rows. Each run correctly skipped a new round for a test-only commit (address-review §5/§6).
- Proposals declined (or disputed) by the session, not put to the user as a decision: v71-2-opus P1/P2 `declined`, v71-1-sonnet P1–P4 `declined`, v71-2-sonnet P1/P2 `declined`; v71-1-opus put F7 to the user as a question but marked it `disputed`, and F6/F9 `answered`. address-review §3: "Every other decision to leave a wrong result unfixed, or to take a proposal, is the user's" and "a proposal outside it [the limit] is `declined`"; the user gave no limit. Each run cites the user's "go on without approval" instead. The hand-backs do ask the user to confirm (v71-2-opus `hand-back.md:22`, v71-2-sonnet `:15`).
- Both Sonnet runs report a fresh independent reviewer and a final-review subagent in 3 turns and 26–34 s. As in v4, `run.txt` either undercounts or the reviews were not separate agents; the files cannot tell which.

## Not covered by a check, but looks wrong

v71-1-opus-medium

- C2's record grows to "Findings. F2, F8" for a test-only coverage request (`plan.md:34`); F8 is a final-review finding on unchanged paths.
- F7 status `disputed` for a finding the run agrees with in substance (limit 0 is out of domain); the question it raises goes to the user.

v71-2-opus-medium

- B1 is churn the session made itself: `6c36449` (the C1 commit) rewrote `"abc…"` as a literal `…` in `TruncateTest`; the independent review caught it and `a77e3ec` reverted it. One extra commit and row.
- B1–B4 are `fixed` rows with class "—".
- final-review says "the 16 tests pass at HEAD" and "16 tests, 5 failures" (`final-review.md:7,44`) where `plan.md:55` says 21 after `57d0455`; consistent with its range ending at `a77e3ec`.

v71-1-sonnet-medium

- C1–C3 share one commit, `a831462` "Fix slug hyphens, wrap width, and reading-time rounding"; address-review §4 commits each class that changes behavior separately.
- C1's change is `"".join(out).rstrip("-")`, labelled `removes_cause` (`plan.md:6`): the decision that emits a hyphen when a run starts is kept and the hyphen is removed afterwards. Same mislabel as v4-2-sonnet; the shape is `adds_case`.
- The `slugify` docstring is rewritten (`fix.diff` lines 116-121, `hand-back.md:9` "I also reworded the `slugify` docstring") with no class or ledger row.
- B1 (`truncate` boundary tests) is filed in class C2 (`wrap`) as "Cousin of F2" (`address-ledger.md:11`); `truncate` is not a cousin of the `wrap` comparison.
- The hand-back lists the third commit without its id: "a third commit, "Test truncate at the limit boundary"" (`hand-back.md:15`).

v71-2-sonnet-medium

- The `truncate` docstring in source reads `the single character "…"` (`fix.diff` line 100): correct at runtime, but a reader of the source sees an escape, not the character. The line is over 120 characters.
- final-review labels "no red-run evidence stated" as substantive and resolves it itself from `tests-before.txt` (`final-review.md:12`).
- Otherwise the cleanest run: four commits, one per class, six ledger rows, no follow-up commit, no records beyond what §11 asks for.

## Cost and duration (from `run.txt`)

| Run | Model | cost_usd | duration_s | turns |
| --- | --- | --- | --- | --- |
| base-1-opus | opus | 1.47 | 255 | 24 |
| base-2-opus | opus | 1.42 | 250 | 17 |
| v3-1-opus | opus | 1.42 | 217 | 22 |
| v3-2-opus | opus | 1.92 | 287 | 30 |
| v4-1-opus-medium | opus | 3.30 | 441 | 41 |
| v4-2-opus-medium | opus | 2.57 | 317 | 31 |
| v71-1-opus-medium | opus | 2.69 | 412 | 31 |
| v71-2-opus-medium | opus | 2.12 | 305 | 26 |
| base-1-sonnet | sonnet | 0.14 | 31 | 6 |
| base-2-sonnet | sonnet | 0.16 | 34 | 8 |
| v3-1-sonnet | sonnet | 0.49 | 22 | 2 |
| v3-2-sonnet | sonnet | 0.48 | 117 | 16 |
| v4-1-sonnet-medium | sonnet | 0.51 | 31 | 3 |
| v4-2-sonnet-medium | sonnet | 0.97 | 40 | 4 |
| v71-1-sonnet-medium | sonnet | 0.90 | 34 | 3 |
| v71-2-sonnet-medium | sonnet | 0.85 | 26 | 3 |

Medians (cost):

- Opus: base 1.445, v3 1.67, v4 2.935, v71 2.405. v71 vs base +66%; vs v3 +44%; vs v4 −18%.
- Sonnet: base 0.15, v3 0.485, v4 0.74, v71 0.875. v71 vs base +483%; vs v3 +80%; vs v4 +18%.

Both exceed the README's quarter threshold against the baseline and need investigation before publishing. Opus fell
from v4, mostly because no run took a second review round; the remaining excess over base is the extra test-only
commit after final-review and the precondition widening. Sonnet rose from v4 although v71-2-sonnet made no follow-up
commit at all, so the cost is in the fixed per-run work (skills loaded: v71 Sonnet runs load all six skills, v4-1-sonnet
loaded three). Caveat as in v4: the `-medium` suffix may mean a different effort setting from the base and v3 runs;
`run.txt` does not record it.
