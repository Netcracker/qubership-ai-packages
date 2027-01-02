## What the verification of the original studies showed

[The recount](results/recount.txt) is reproduced by [the script](scripts/recount.py).
For the first study, the sum of num_failed_tests across 558 rows is 2719. Of these, 2273 are attributed to internal
changes, 425 to intentional ones, 18 to flakiness or environment, 2 to regressions, 1 disputed.
In 53 of 80 commits only setup changed, in 23 behavior changed for an explainable reason.
I found no errors in these totals. Reasons were assigned by models. From failure counts alone, one cannot estimate the share
of useless tests, especially with the loss of ability to run part of the suite by the end of the period.

In the second study, the numbers are 278 → 977 tests and 8465 → 25975 lines.
With equal weight per PR, the mean detection rate is 75,42% → 95,42%. Counting defects individually,
that is 178/237 → 226/237, or 75,11% → 95,36%. On M19, one usable defect remained.
Across eight shared PRs, Opus wrote 1818 lines and caught 30 defects; Neon wrote 4049 and 31.
After 14 days, 10/42 pairs broke from internal changes on each side.
Across 210 evaluations of original tests, Neon suggested keeping 92, rewriting 118, deleting 0.
The absence of a delete recommendation says nothing about decision accuracy without independently known duplicates.

I found three important discrepancies.

1. In [the audit script](../2026-12-28-test-authoring-rewrite/scripts/audit_skill_rules.py#L55),
   both doubling and an increase of at least six tests are required. That gives 15/60. Doubling alone with the same number of findings
   gives **21/60**. M02, M19, M28, M34, M37, and M54 are added. Equal counts do not guarantee the same defects.
2. Out of 75 → 67 doubles, M05 accounts for 24 → 7; in the remaining 59 PRs it is 51 → 60.
   Of 11 PRs with new doubles, seven have Layer, but [the actual lines](results/layers.txt)
   show **three** PRs with Layer.succeed (M07, M15, M19). M09, M43, M53, and M58 have only Layer.mock.
   Counting by method name and tag list in analyze_results.py does not check whether a component decision was skipped.
   One cannot treat every Layer.succeed as a violation or infer the author's motive from the call name.
3. [The defect export](../2026-12-28-test-authoring-rewrite/scripts/analyze_results.py#L666)
   writes raw flags, while the PR summary uses filters.
   [Cross-checking with logs](results/check_defects.txt) confirms three M19 timeouts, flaky M25 D3, and four
   M35 load errors. In particular, the original alone caught only M11 D4 and M12 D3 after cleaning.
   The H9 plan kept the original number three; [the correction](results/notes.md) is recorded separately.
   The PR report totals do not contradict this.

I did not generalize these estimates to the entire suite. The study ran only PR test files, defects and expectations
were derived from nearby descriptions, editing production code was forbidden, and there was no control rewrite without the skill.
Comparing two new small packages does not remove those limitations retroactively.
