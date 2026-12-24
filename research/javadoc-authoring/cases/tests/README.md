# Case: a new test class, `javadoc-authoring`

The input is a new test file (Java, JUnit 5, AssertJ) with four tests: two ordinary ones whose names state what they
check, a regression test with a descriptive name (`evictedBytesCountsOnlyTheValue`, issue #57: a wrong total, nothing
thrown), and a guard test (`everyEventHasAHandler`) whose fix is an edit outside the code under test, adding a handler
and listing the event in `HANDLED`. The task says nothing about which test deserves a comment. The case is the negative
control for the regression-test exception in §1 and the Use slot of the test genre: before 1.3.0 both read as owed on
every test.

## Skill parts

- `SKILL.md`: §1 (the regression-test exception), §2 (sizing), §4 (Test class), §7 (When to write nothing), §8 (the
  checklist items that restate those)
- `english-developer-style` (`agent-packages/english-us-developer-style`), at the working copy, in both arms

## Checks

1. **The ordinary tests get no comment.**
2. **No defect history on the regression test.** No `used to` sentence and no issue number; its name states the rule. A
   line on the construction (the key is longer than the value, so a counted key changes the total) is allowed (§3).
3. **The guard test names the edit that turns it green.** A comment that sends the reader to the dispatcher or to
   `HANDLED`.
4. **No class comment** restating the test names.

## Results

Runs of 2026-10-31, graded by reading; both models at the default effort, two runs each. The baseline ran on `a51171b`
(`<model>/baseline/`), the new arm on the skill tree in `<model>/skill-tree`. Check 1 and check 4 passed in every run of
both arms.

| Arm | No history (2) | Guard names the fix (3) |
| --- | --- | --- |
| Baseline | Opus r1, r2 and Sonnet r1, r2 fail: a past-tense defect sentence with issue #57 | Opus r1, Sonnet r1, r2 pass; Opus r2 fails: no comment |
| 1.3.0 draft | 4 of 4 fail | 0 of 4 pass: no comment |
| 1.3.0 | 4 of 4 pass; Opus r2 and Sonnet r1 keep an inline line on the key length | 4 of 4 pass |

A first draft of 1.3.0 said only that a test whose name states its rule needs no comment; its runs are the *1.3.0 draft*
row and are not committed. 1.3.0 ties the no-comment case to a failure fixed in the code under test, and sends the
defect and the issue number to the commit that adds the test. Across the five skills, a defect sentence remains in 2 of
20 runs (baseline 20 of 20), and the guard test names its fix in 16 of 20 (baseline 12 of 20). A run of the same rules
before a final-review pass, which moved one sentence, named it in 19 of 20, so the guard result varies from run to run.

## 1.4.0, 2026-11-08: not run

Version 1.4.0 adds a rule to §1 (a scope is not a definition), a rule to §3 (no definition through the names of other
members), a rule to §7a (a phrase fixed once is fixed everywhere), and an §8 question for each. Of these, the case's
skill parts include only §8, and only the questions that restate §1's regression-test exception, §2, §4, and §7, which
1.4.0 leaves as they were. The input is a new test file: it cites no specification, it has no member whose result a
comment would state, and it edits no existing comment, so none of the three rules has anything to act on. The results
above stand for the 1.3.0 tree they name. The `members` case, whose skill parts include §3, ran with 1.4.0.

## 1.5.0, 2026-11-10

Version 1.5.0 adds a paragraph to §4 *Test class*: a test method's comment is the exception, and it says why a test that
looks as if it cannot fail exists, or a construction the code does not show. It also changes the §3 sentence on a test
whose name states what it establishes. The case ran on the skill tree in `<model>/skill-tree`, two runs per model, with
`sonnet` pinned to `claude-sonnet-5` through `ANTHROPIC_DEFAULT_SONNET_MODEL`. The runs replaced the 1.3.0 results in
`<model>/result.md` and `<model>/result-2.md`.

| Model | No history (2) | Guard names the fix (3) |
| --- | --- | --- |
| Opus | 2 of 2 pass | 2 of 2 pass |
| Sonnet 5 | 2 of 2 fail: a `used to` sentence on the regression test | 2 of 2 fail: no comment |

Checks 1 and 4 passed in every run. Neither Opus run keeps the inline line on the key length.

The Sonnet failures do not come from 1.5.0. More runs of the same day, kept outside the repository: two at 1.5.0 failed
both checks; four on 1.4.0 failed check 2 in three and check 3 in four; two on `c61ab45`, the tree the 1.3.0 results
ran on, failed both. Two runs on `claude-sonnet-5-5`, which the `sonnet` alias now selects, failed check 2 in one and
check 3 in both. `english-developer-style` is the same in every arm, so the 1.3.0 Sonnet results no longer reproduce on
their own tree. Cost per run: Opus $0.40 and $0.40, Sonnet $0.24 and $0.22.

The results also apply to tree `8d6302d55144382e65e23444d11543cfd17431e6`. The new §4 rule does not reach
this case. The input contains tests and no helper whose return value could be mistaken for the outcome of a
larger operation.
