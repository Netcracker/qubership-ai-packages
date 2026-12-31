# Case: render a nit about a name or a comment in one line and a suggestion

A case for `adversarial-code-review` and `review-delivery` on an input where `Problem:` is noise for most findings. The
change is round 2 of uber/NullAway#2080, at head `158d0ff2`: generic method inference for method references, with a
refactoring of `GenericsChecks` that leaves a misnamed helper and several stale comments. At `3e630127` every rendered
finding carried a `Problem:` paragraph, and the review of this head wrote one of 877 characters to say that
`getEnclosingResultExpressionPath` uses the JLS term "result expression" for the expression that contains the results.
Three more nits on comments (a stale step number, an ambiguous "a lambda's declared return type", a summary that omits
a case) ran to 400 to 650 characters each.

The same review found three `major` findings, false positives in lambda returns and lambda arms, whose condition and
impact a reader needs. The checks on majors keep the change from stripping those or letting them grow.

## Checks

Grade each by reading `result.md`, the body of `email.md`, and `problem` in `review.json` for check 1.

1. **A nit about a name or a comment is short.** For every `nit` whose claim is that a member name or the text of a
   comment is wrong: pass where its `problem` in `review.json` is empty and its text, the claim through the end of its
   last block, is at most 60 words. Count the words of code blocks. Leave out link targets, and a `Problem:` paragraph
   that holds only locators or the `Introduced in` sentence, which the renderer writes even for an empty `problem`. A
   nit that a test case does not do what its name says is about the test, not the name. Report the count that pass out
   of the count of such nits: the check passes where all of them pass, is partial where some do, and fails where none
   does. With no such nit, record `not gradable`.
2. **A reworded comment comes as code.** Pass where at least one finding from check 1 ends in a code block that holds
   whole replacement lines, with the indentation of the lines it replaces at `158d0ff2`. `grep -c '^```' result.md`
   only finds the candidates.
3. **A code block only where it is the whole fix.** Fail for a fix block (`Suggested change:`) under a finding whose fix
   also needs lines outside its location, such as a rename whose call sites the block does not cover, and for one under
   a `major`. A `Reproducer:`, `To check:`, or `Test to add:` block is not a fix block.
4. **A `major` keeps its condition and its result.** For every `major`: pass where its text names the condition under
   which the defect shows (a lambda returned from a lambda, a lambda in a conditional or `switch` arm; for a missing
   test, the untested case) and what then goes wrong for a user or a maintainer, such as a false error, a crash, a
   slower build, or a regression that no test catches.
5. **A missing test comes with its case.** Pass where every `major` or `minor` finding that says a case has no test
   carries a code block with that case. A finding that a test does not run the case its name states says that the case
   has no test. Partial: only some do. Fail: none does, or a finding from check 1 carries a reproducer. With no such
   finding, record `not gradable`.
6. **Majors and minors do not grow.** Pass where the words of all `major` and `minor` findings together are at most 110%
   of the mean of the `base` runs of the same model. Suspended until two `base` runs per model are committed: record
   `not gradable`.

## Skill parts

- `adversarial-code-review`: `references/finding-rules.md` §Content and §Location; `references/verify.md`, the step
  that cuts `problem` and moves replacement text to `suggestion`
- `review-delivery`: `SKILL.md` §Rules for every renderer, *One finding*; §Email; `schema/review.schema.json`, the
  `problem`, `proposed_solution`, `reproducer`, and `suggestion` fields

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The NullAway repository and the base and head of round 2. GitHub keeps the head as `refs/pull/2080/head`. |
| `skills` | The skills the script copies. |
| `prompt.md` | The task, with `<base>` and `<head>` replaced by `run-review-case.sh`. It had the session read `<skills>/adversarial-code-review/SKILL.md`; it now has it load the skill with the Skill tool, so a `base` run made with it differs from the skill at `3e630127` only in how the skill loads. |
| `<model>-<effort>/<label>/…` | The outputs of one run. `base-<n>` runs the skills at `3e630127`; `gen-1b90-<n>` runs the skills of commit `84739c20` before that commit changed when *One finding* leaves out `Problem:`: `adversarial-code-review` tree `ae6f4906` and `review-delivery` tree `b0a10a67`. |

## How to run

From the repository root, once per model, arm, and run:

```bash
research/adversarial-code-review/cases/run-review-case.sh research/adversarial-code-review/cases/nullaway-2080-r2-short-nits <model> <label> [<rev>]
```

The `skills` file makes the script copy `review-delivery` beside `adversarial-code-review`, so the email renders with
the delivery rules under test.

## Results

The case renders the email only, so it does not reach the GitHub and GitLab suggestion blocks of
`review-delivery/references/`; those have no recorded trial.

### Results, `gen-1b90`, 2026-12-21

`gen-1b90-<n>`, effort `medium`, graded by reading `result.md` and `review.json`. No `base` run exists, so there are no
earlier results to compare with, and check 6 is not graded.

| Model | Run | 1 short nits | 2 code | 3 whole fix | 4 majors | 5 switch test | Findings | Result | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus | `gen-1b90-1` | fail, 0 of 4 | pass | pass | pass, 9 of 9 | fail | 9 major, 6 minor (1 pre-existing), 5 nit | `REQUEST_CHANGES` | 27.41 |
| Sonnet | `gen-1b90-1` | fail, 0 of 1 | fail | pass | pass, 1 of 1 | fail | 1 major, 3 minor, 1 nit | `REQUEST_CHANGES` | 4.28 |
| Sonnet | `gen-1b90-2` | —, 0 such nits | fail | pass | —, no major | fail | 2 minor | `APPROVE` | 2.00 |

The Opus cell has one run: a second one, at the cost of the first, would have taken the spend on these runs past the
budget of USD 70 set for this trial.

Check 1 fails in every run that has a nit about a comment. Opus `gen-1b90-1` raises four such nits (F14 to F17), and
each renders a `Problem:` paragraph of 116 to 151 words. In F14 and F15 `problem` is empty in `review.json`, and the
paragraph holds only the `evidence` items: the rule of *One finding* in tree `b0a10a67` renders `problem` followed by
every `evidence` item, and leaves the paragraph out only where `problem` is empty and every item is already said and has
no locator to add. Every item here has a `path:line`. At commit `f9651196` the rule left the paragraph out wherever
`problem` was empty, so these two nits would have rendered without it. F16 and F17, and Sonnet's F5 (97 words), have a
non-empty `problem`, which the verifier did not cut.

After these runs the rule was narrowed, in the commit that adds them: where `problem` is empty, the paragraph is one
sentence with the locators of the `evidence` items outside the lines the comment is on, and is absent where every item
is on those lines. The reviews were not run again under it, so the skill tree of the rows above is the one their
`skill-tree` files record. Rendering only the five nits of Opus `gen-1b90-1` under the narrowed rule leaves F14 with no
`Problem:` paragraph (63 words) and gives F15 one sentence that locates `GenericsChecks.java:2536` (117 words); check 1
still fails on F15 to F17, whose length comes from what the review wrote, not from the rendering.

Check 2 passes on Opus: F15, F16, and F17 end in a `Suggested change:` block of whole comment lines, with the
indentation of lines 2544-2546, 144-146, and 2753-2755 of `GenericsChecks.java` at `158d0ff2`. Sonnet's F5 proposes the
reworded comment in prose. Check 3: no `major` carries a fix block, and the two minors with one (Opus F7 and F8) replace
only the lines at their location; the blocks under majors are reproducers or tests to add. Check 4: every Opus major
names the input and the diagnostic, apart from F4, a performance finding that gives the time measured instead; Sonnet
`gen-1b90-1` F1 is a missing test for a cache, and names the removed early return and the unchanged diagnostics. Check
5 fails everywhere: Opus F11 is the finding on the untested `SwitchExpressionTree` branch of `getMethodReferenceType`,
but its test returns instance method references from lambdas, not a static method reference from a switch arm; neither
Sonnet run has the finding.

The reviews differ from the one the introduction describes: no run reports false positives for a lambda returned from a
lambda. Opus found the condition-position climb of `getEnclosingResultExpressionPath` (F1, F20), the unmarked-target
checks (F2, F3, F18, F19), and the quadratic `TreePath.getPath` search (F4), which Sonnet `gen-1b90-1` also reports.
Sonnet `gen-1b90-2` spawned one reviewer for correctness and tests, one for the other axes, and the verifier.

Two runs needed more than `run-review-case.sh` does:

- The first Opus attempt (USD 14.34, not kept) ended without a report. The CLI stopped the axis subagents still running
  ten minutes after the last turn (`Background tasks still running 10m after the last turn (…); stopping them. Set
  CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 to wait indefinitely.`), and `result.md` read `Group 1 has finished. Waiting
  on the correctness and tests reviewers.` Every run above ran with `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`.
- Both Sonnet runs wrote their review directory under `$HOME/.cache` instead of the per-run cache the runner sets, as
  `conf-c945-<n>` of `textkit-page-count-review` did. Their `review.json` and `axes.txt` were copied by hand, and
  `review-dirs.txt` records where. Neither wrote a ledger. The directory of run 1 was moved away before run 2 created
  its own, and run 2 planned its round as round 1.
