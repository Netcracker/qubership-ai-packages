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

None yet. The case runs on the skill before the present-tense rule (`--rev` at the merge base of the pull request, under
`--run-name old`) and after it. The old arm's results land in `<model>/old/`, which `check.py <case>` does not collect:
pass them as arguments, `check.py ai-packages-116-new-package ai-packages-116-new-package/*/old/result*.md`. Both arms
are expected to pass: a run of the new skill that fails check 1 where the old skill's runs pass is a regression of the
rule.