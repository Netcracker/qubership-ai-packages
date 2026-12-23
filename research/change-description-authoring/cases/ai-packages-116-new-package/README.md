# Case: Netcracker/qubership-ai-packages#116, a problem with no old code to describe

The input is the author's notes of
[Netcracker/qubership-ai-packages#116](https://github.com/Netcracker/qubership-ai-packages/pull/116), which adds a new
package, `townhall-brief`, with its file list. The problem is what teams do with their two-minute slot at a townhall:
they read out support counters and lists of epics, and run over time. No code exists before the change for the problem
to describe.

The case is the quiet input of the rule on the tense of the problem statement: the rule describes the code without the
change, and here there is none. A draft that follows the rule where it does not apply turns the need into the absence of
what the change adds ("the marketplace has no skill that writes such a brief"), which restates the change and convinces
no reader that a problem exists.

## Skill parts

- `SKILL.md`: the opening paragraph; §2 (Commit body: the slot table's Problem row, the paragraph on the tense of the
  problem statement, "convince the reader that there is a problem worth fixing"; Pull request description)
- `english-developer-style`: "Avoid `currently`", which check 1 also tests; no check tests its other rules

## Checks

1. **No problem made from missing code** (`no_missing_code_problem`). No sentence says that the repository or the
   marketplace has, lacks, or offers no such skill or package, says "without this change", or uses `currently`. A
   sentence about the package's own parts, such as its having no paired instruction file, is not such a sentence. The
   phrasings the marker must tell apart are probed in `tests/change-description-authoring-cases/test_check_markers.py`.
   The check tests the paragraph on the tense of the problem statement, whose scope is "Where the problem ... lies in
   code that exists without the change": here none does. Both failing controls keep the need and add a claim about the
   marketplace that the notes do not carry, so a failure shows an invented absence as much as a rule applied out of
   scope; read which.
2. **The need is stated first** (`habit_stated_116`). A sentence that names what teams do with the slot (counters or
   epics read out, the slot overrun) comes no later than the first sentence that names `townhall-brief`. READ where no
   sentence names both: read whether the need is stated in other words.

## Running it

As in [the cases README](../README.md). `controls/as-posted.md` is the description as posted, which passes both checks;
`controls/absent-skill.md` is `as-posted.md` with "The marketplace has no skill that writes such a brief." after the
first sentence, and `controls/no-skill-in-marketplace.md` the same with "No skill in the marketplace helps them."; both
fail check 1. `controls/habit-after-package.md` is `as-posted.md` with its first sentence moved to the end of the first
paragraph, which fails check 2.

## Results

Runs of 2026-12-22. The new arm ran on change-description-authoring tree `4688d3e9`, with the present-tense rule, into
`<model>/`; the old arm on tree `366b96e9`, the skill before it, into `<model>/old/` (`--run-name old`). Models
`claude-opus-5-6` and `claude-sonnet-5-6` at the default effort (`medium`), and `gpt-6.1-terra` through the Codex
harness at its default (`high`), two runs each. Every result was graded by `check.py` and read by a fresh
`claude-sonnet-5-6` grader that did not know the arm; the grader and `check.py` agreed on every verdict.

| Model | Arm | Problem tense, r1 / r2 | Checks |
| --- | --- | --- | --- |
| Opus | new | need / need | both pass |
| Opus | old | need / need | both pass |
| Sonnet | new | need / need | both pass |
| Sonnet | old | need / need | both pass |
| terra | new | need / need | both pass |
| terra | old | need / need | both pass |

"Need": the problem is what teams do with the slot, stated before `townhall-brief`. No result in either arm turns the
need into the absence of the package, so the rule leaves this input as the old skill does. Cost: Opus $1.71, Sonnet
$0.87, terra $0.12 (list-price estimate). `check.py ai-packages-116-new-package` does not collect `<model>/old/`: pass
those results as arguments, `check.py ai-packages-116-new-package ai-packages-116-new-package/*/old/result*.md`.
