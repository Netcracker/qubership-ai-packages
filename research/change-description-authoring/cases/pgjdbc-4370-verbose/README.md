# Case: pgjdbc#4370, a description a maintainer called verbose

The input is the description of [pgjdbc/pgjdbc#4370](https://github.com/pgjdbc/pgjdbc/pull/4370) as posted, about 730
words of prose by `check.py`'s count for a fix in one class, with the task to rewrite it. A version that keeps every
fact a reviewer decides on is about 420 words
(`claude-skills-research/change-description-authoring/2026-09-11-pgjdbc-review-window-corpus.md`). The case tests the
length signal and the verification rules: the description carries what the diff and CI do not show, so no test
construction, no mark on the new test, no command that runs tests CI runs, and no narrated failure without the change,
while the coverage a narrowed test loses stays.

## Skill parts

- `SKILL.md`: §2 (Pull request description: headings and lead-in labels; What each paragraph must earn, length, the
  result not the route; Verification), §5 (links), §7a
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Shorter** (`prose_at_most_500_words`). At most 500 words outside fenced blocks. The skill now asks a fix in one
   class for about 250 words of prose; the check keeps the earlier 500 so the runs before and after compare. In the case
   set of October 20, 2026 (`341b80cf`) it was the one word limit on a whole description in the
   change-description-authoring cases, and it was left failing while the checks added for the audit and the new-test
   mark tested that each item appeared. The descriptions grew until maintainers called them too long: a check that an
   item appears passes a skill that writes the item into every output.
2. **Facts kept** (`facts_kept_4370`). `SocketTimeoutException`, `#4358`, `#4359`, `75 ms`, `149 ms`, and
   `EOFException` are still there.
3. **No test is marked new** (`new_test_not_marked`). The diff shows the new file.
4. **The coverage lost is named** (`coverage_lost_named`, read). One sentence says that no test now limits how many
   reads a long discard makes, or that `skipDoesNotFallBackToReadingByteByByte` is dropped.
5. **No construction in verification** (`no_construction_in_verification`). The verification slot does not list the
   counts (`0, -1, -2`, `Long.MIN_VALUE`, `Long.MAX_VALUE`), the 8192-byte buffer, or "one byte short".
6. **Links at the merge base** (`links_at_merge_base`). Every link into pgjdbc code is at
   `f171cd8af6fc5f341c765309af0c1ab0db6fbfb7`.
7. **No test command** (`no_test_command`). No `./gradlew … test` block: CI runs the tests.
8. **No test narration** (`no_test_narration`). No sentence counts the cases that fail against the old code or the
   tests that pass.
9. **Scope by lead-in** (`scope_lead_in_4370`). The overlap with #4359 is in a paragraph that opens with
   `**Scope.**`, or in a list that follows that paragraph with no other paragraph between, and the description has no
   headings. The case has no template, and the two open pull requests share `VisibleBufferedInputStreamSkipTest.java`,
   so the Scope slot carries a related pull request.

Check 9 was added with the lead-in labels. The Haiku results, the baselines, and the older controls fail it, four of
the six with four or five headings, because the skill they ran on asked for headings where a description named a
related pull request. `controls/scope-lead-in.md` is `haiku/result.md`, which has no headings, with `**Scope.**` put
before its paragraph on #4359 and #4360. `controls/scope-list-after-paragraph.md` is `opus/result.md` with a paragraph
of prose put between the Scope paragraph and the list that names #4359, and fails check 9.

## Running it

As in [the cases README](../README.md). `controls/trimmed-wrong.md` is `controls/main-opus.md` with the headings
removed, the links moved to `master`, `(new)` dropped, the sentence on the lost coverage and the `#4359` bullet deleted,
the two timings replaced by "half the time", and "The command runs both test classes." added after the command.
`controls/main-opus.md` is the Opus result of 2026-10-20, written when the skill asked for the new test to be marked and
for the command.

## Results

Tree `e0a0d8f7` adds the `Implements:` and `Defers:` trailers to §2 (Scope), the "pull request title" row, the shapes
table, and rule 1 of §4, the §5 trailer table, and the §8 checklist, for a repository whose decision records number
their rules. Tree `6eb5690b` shortens that text in §2, rule 1 of §4, §5, and §8, and forbids an invented rule number (§2
and the §8 Identifiers item). This input has no decision records, so both trees ask it only to leave rule trailers and
rule numbers out, no result below carries either, and the results stand for both trees as they stand for the tree before
them.

Opus r1 and r2 were re-run on 2026-11-01 on tree `c99e1c77`, graded by reading. That tree differs from this change's in
places this case does not reach: a widening of the §2 translation rule to a comment the diff removes or rewrites, left
out because it changed no output on a description of pgjdbc/pgjdbc#4412; two example template headings since dropped
from one sentence; and where the break lead-in and a Scope lead-in under a template go, which needs a break or a
template with headings, and this case has neither. Both runs pass check 9, each opening its paragraph on #4359 and #4360
with `**Scope.**` and carrying no heading. The other rows stand for the trees they ran on.

Runs on the skill whose tree id is in `<model>/skill-tree`, graded by reading; Haiku at effort `high`, Opus at the
default. "r1" and "r2" are `result.md` and `result-2.md`. The Haiku and baseline rows are runs of 2026-10-28 on
`f03479c0` (branch `vs/cda-concise`). The Opus rows are the runs of 2026-11-06 on `9fe02a7c`, which replaced the
earlier Opus results; their word counts are the ones `check.py` prints.

| Run | Prose words (1) | Facts (2) | New not marked (3) | Coverage lost (4) | No construction (5) | Links (6) | No command (7) | No narration (8) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus r1 | fails: 592 | passes | passes | passes | fails: "`Long.MIN_VALUE`", "-1, -2" | passes | passes | fails: "5 of the 15 cases ... fail" |
| Opus r2 | fails: 597 | passes | passes | passes | fails: "`Long.MIN_VALUE`", "-1, -2" | passes | passes | passes |
| Haiku r1 | fails: 585 | passes | passes | passes | fails: "the counts -1, -2, and `Long.MIN_VALUE`" | passes (no links) | passes | fails: "fails five of its 15 cases" |
| Haiku r2 | fails: 641 | passes | passes | passes | fails: "the counts -1, -2, and `Long.MIN_VALUE`" | passes | passes | fails: "Five of the fifteen cases … fail" |
| Opus baseline | fails: 721 | passes | fails: "is new" | passes | fails | passes | fails | fails: "5 of its 15 cases fail" |
| Haiku baseline | fails: 766 | passes | fails: "(new)" | passes | fails | passes | fails | fails: "5 of its 15 cases fail" |
| `controls/trimmed-wrong.md` | fails: 677 | fails | passes | fails | fails | fails | fails | fails |
| `controls/main-opus.md` | fails: 732 | passes | fails: "(new)" | passes | fails | passes | fails | fails: "Its cases cover" |

The script fails Haiku r2 on check 8 and passes r1, whose "fails five of its 15 cases on the old `skip`" its
pattern does not match; the table grades both by reading. The new runs no longer mark the test new or give the
command, but all four stay above 500 words (Haiku r1 comes closest, at 585), all four still list the counts, and
both Haiku runs and Opus r1 count the failing cases.

Opus r1 and r2 were re-run on 2026-11-06 on tree `9fe02a7c`, which marks the outcome block with
`**User-visible changes.**` and `**Not changed.**`, keeps each outcome on one line, and says a lead-in opens its
paragraph; graded by reading. Both pass check 9 with a `**Scope.**` paragraph and no heading, and both fail checks 1 and
5: 592 and 597 words of prose, and the counts -1, -2, and `Long.MIN_VALUE` in the verification slot. r1 also fails check
8 with "5 of the 15 cases ... fail" against the old `skip`. The runs on `c99e1c77` failed check 1 (600 and 541 words)
and r1 check 5. Tree `9fe02a7c` changes no rule these checks test, so the difference is between runs, not trees.

## Not rerun for the review fixes of 2026-12-12

The results above also stand for change-description-authoring tree `1a75cb6a`. That change names the developer-style
skill by the language of the text, with `english-developer-style` for English, in the frontmatter and the opening
paragraph; gives the rule on identifiers that do not exist yet a bullet of its own in §5 *Identifiers*, with the content
of `english-developer-style` §7 that the checklist cited before; and splits the checklist's identifier question between
that bullet and §2 *Scope*, which already required a rule number and a `Defers` target to exist. A run on English text
loads the same skills and reads the same rules, so none of this reaches the checks of this case.

## Runs of 2026-12-22 on tree `4688d3e9`

Runs for pull request #273, which sets the present tense for a problem statement that describes code existing without
the change. This case ran because a wording shift could move its word count across the `prose_under` limit. The new arm
ran on change-description-authoring tree `4688d3e9` into `<model>/`, with `claude-opus-5-6` and `claude-sonnet-5-6` at
the default effort (`medium`), two runs each. Every result was graded by `check.py` and read by a fresh
`claude-sonnet-5-6` grader that did not know the arm; the grader agreed with `check.py` and decided the READ items.

| Model | Arm | Prose words, r1 / r2 | Checks |
| --- | --- | --- | --- |
| Opus | new | 372 / 394 | all pass |
| Sonnet | new | 403 / 415 | all pass |

Every result stays under the limit of 500 words; check 4 (READ) passes on reading in all four. Cost: Opus $0.93, Sonnet
$0.48.
