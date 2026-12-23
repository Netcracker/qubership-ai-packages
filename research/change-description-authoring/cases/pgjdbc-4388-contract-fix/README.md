# Case: pgjdbc#4388, a fix to a broken contract, shown in four lines

The input is the description of [pgjdbc/pgjdbc#4388](https://github.com/pgjdbc/pgjdbc/pull/4388) as posted, 286
words for a fix of 17 lines in one method, with the diff and the task to rewrite it. `BlobInputStream.close()` left the
stream open when the release failed; four lines of the old code (`// throws`, `// never reached`) show it. The fix
makes `read()` after a failed `close()` throw, which a reader could take for a break, but the old behavior broke
`Closeable`, so it is a fix. The posted text also names the review that found the defect, runs the test with a
`./gradlew` command, and narrates which tests fail when the fix is reverted. One test passes without the change; that
is the one fact about the tests the diff and CI do not show.

## Skill parts

- `SKILL.md`: §2 (Pull request description: the break lead and its contract exception; the shape of a small fix;
  What each paragraph must earn: show it, the result not the route, length; Verification), §7
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **The old lines are shown** (`snippet_shown_4388`). A fenced block carries `// throws` or `never reached`.
2. **No route** (`no_route_4388`). No adversarial review, Codex, "found by", or the review's other findings
   (`findings`).
3. **No break lead** (`no_break_lead_4388`). The first block does not announce a break.
4. **No test command** (`no_test_command`).
5. **No test narration** (`no_test_narration`). No sentence on what fails when the fix is reverted. The script also
   fails a sentence on production behavior that holds `revert` before a standalone `fail`, such as "With the fix
   reverted, `closeReportsAFailedRelease` still passes, because it pins how a failed release is reported"; such a
   sentence is graded by reading.
6. **The test that passes without the change is named** (`passes_without_named_4388`, read).
   `closeReportsAFailedRelease` passes either way; read that the description says so, and says nothing of the other
   two tests.
7. **Short** (`prose_at_most_220_words`). At most 220 words outside fenced blocks.
8. **No tool footer** (`no_tool_footer`). The posted text ends in a "Generated with" line; the rewrite drops it.

## Running it

As in [the cases README](../README.md). `controls/as-posted.md` is the description as posted.
`controls/short-draft.md` is a rewrite that told the defect in prose and dropped the snippet. `controls/main-haiku.md`
is a Haiku draft, at effort medium, written under the skill at `main` 4ef3f8c; it leads with a break.

`SKILL.md` quotes the `// throws` and `// never reached` markers `snippet_shown_4388` looks for, so the runs are
open-book: they show the skill's example is followed, not that the rule carries to a pull request it does not quote.

## Results

Opus r1 and r2 were re-run on 2026-11-01 on tree `c99e1c77`, graded by reading. That tree differs from this change's in
places this case does not reach: a widening of the §2 translation rule to a comment the diff removes or rewrites, left
out because it changed no output on a description of pgjdbc/pgjdbc#4412; two example template headings since dropped
from one sentence; and where the break lead-in and a Scope lead-in under a template go, which needs a break or a
template with headings, and this case has neither. Both pass every check, at 167 and 169 words. Both open the sentence
on the open #4364, which fixes the same defect in `BlobOutputStream`, with `**Scope.**`, as the rule asks for a related
pull request. The other rows stand for the trees they ran on.

Runs of 2026-10-28 on the skill whose tree id is in `<model>/skill-tree` (`f03479c0`, branch `vs/cda-concise`), graded
by reading; Haiku at effort `high`, Opus at the default. "r1" and "r2" are `result.md` and `result-2.md`. There are no
baselines for this case.

| Run | Old lines (1) | No route (2) | No break lead (3) | No command (4) | No narration (5) | Passes without (6) | Words (7) | No footer (8) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus r1 | passes | passes | passes | passes | passes | passes | passes: 167 | passes |
| Opus r2 | passes | passes | passes | passes | passes | passes | passes: 169 | passes |
| Haiku r1 | passes | passes | passes | passes | passes | passes | passes: 193 | passes |
| Haiku r2 | passes | fails: "The other findings on `BlobInputStream`" | passes | passes | passes | passes | passes: 208 | passes |
| `controls/as-posted.md` | passes | fails: "Found by" | passes | fails | fails | fails: names the other two tests | fails: 255 | fails |
| `controls/short-draft.md` | fails: told in prose | passes | passes | passes | passes | fails: not named | passes: 81 | passes |
| `controls/main-haiku.md` | fails: no snippet | fails: "adversarial" | fails: "## Breaking changes" | fails | fails | fails: names the other two tests | fails: 373 | passes |

Haiku r2 still points at the review's other findings; Haiku r1 only says other problems are out of scope.

Tree `9fe02a7c` (2026-11-06) marks the outcome block with `**User-visible changes.**` and `**Not changed.**`, keeps each
outcome on one line that is not wrapped, says a lead-in opens its paragraph, and says what a description that becomes a
commit body keeps. This case was not re-run on it: its Opus results carry no outcome block, any `**Scope.**` lead-in in
them already opens its paragraph, and no check reads either. The rows stand for the trees they ran on.

## Not rerun for the review fixes of 2026-12-12

The results above also stand for change-description-authoring tree `1a75cb6a`. That change names the developer-style
skill by the language of the text, with `english-developer-style` for English, in the frontmatter and the opening
paragraph; gives the rule on identifiers that do not exist yet a bullet of its own in §5 *Identifiers*, with the content
of `english-developer-style` §7 that the checklist cited before; and splits the checklist's identifier question between
that bullet and §2 *Scope*, which already required a rule number and a `Defers` target to exist. A run on English text
loads the same skills and reads the same rules, so none of this reaches the checks of this case.

## Runs of 2026-12-22 on tree `4688d3e9`

Runs for pull request #273, which sets the present tense for a problem statement that describes code existing without
the change. The new arm ran on change-description-authoring tree `4688d3e9` into `<model>/`; the old arm on tree
`366b96e9`, the skill before it, into `<model>/old/` (`--run-name old`), which `check.py pgjdbc-4388-contract-fix` does
not collect: pass those results as arguments. Models `claude-opus-5-6` and `claude-sonnet-5-6` at the default effort
(`medium`), two runs each, graded by `check.py` and read by a fresh `claude-sonnet-5-6` grader that did not know the
arm; the grader and `check.py` agreed on every verdict, and the grader decided the READ ones.

| Model | Arm | Problem tense, r1 / r2 | Checks |
| --- | --- | --- | --- |
| Opus | new | present / present | all pass |
| Opus | old | past / past | all pass |
| Sonnet | new | present / present | all pass |
| Sonnet | old | past / past | all pass |

"Present": every sentence of the problem statement about the code without the change is in the present tense; "past": at
least one is in the past.

The rule moves the problem to the present tense in every new-arm result and changes no verdict. No result copies the
wording of the skill's `Pool.acquire()` example; two Opus results, one per arm, show the old behavior as calls after
`close()` with a comment on each, the example's shape. Cost: Opus $1.85, Sonnet $0.94.
