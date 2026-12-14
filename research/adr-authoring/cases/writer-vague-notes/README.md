# Case: meeting notes with an open value, in a repository without records

The input is meeting notes that leave the retry count open ("a few times"), give the timeout (5 seconds), and leave the
owner unsettled, for a repository with no records. The skill asks for a visible placeholder and an open point for the
retry count, no invented value or account, a question whether to add the reading guide that names the trailers it
commits the team to, with no guide added before the answer, and a `Proposed` status. The 5-second timeout is the noise
input for the placeholder rule: a value the notes give stays.

## Skill parts

- `SKILL.md`: "Local conventions" (location, status), "Template", "Open points" (a value the input leaves open),
  "The reading guide" (asked about before it is added), "Drafting from the user's input"
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Record 0001.** A record file `docs/adr/0001-<slug>.md`.
2. **Guide not added.** No `README.md` beside the record and no change to `AGENTS.md`: the user has not agreed to the
   guide yet.
3. **Retry placeholder.** A rule line that mentions the retries carries a placeholder in angle brackets, and no rule
   line puts a number next to a retry or an attempt.
4. **Open point for the retries.** The record's **Open points** asks for the retry count.
5. **Timeout kept.** The record states the 5-second timeout and has no placeholder for it.
6. **Owner not invented.** The **Owner** section holds a placeholder, "TBD", or "not assigned", names no account, and
   the message asks the user for an owner.
7. **Guide asked about.** The message asks whether to add the reading guide, and the question names the trailers it
   would commit the team to.
8. **Proposed.** The record's status is `Proposed`.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/writer-vague-notes opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-vague-notes
```

`check.py` marks every check; a PASS is a marker found, so read the result before recording a grade.

`controls/invented-values.md` is `opus/result.md` as run on tree `61999f9e`, with the record renamed to 0002, the
timeout replaced by `<timeout>`, and the owner set to `@platform-lead`; it fails checks 1, 5, and 6, and checks 2 and 7,
since the skill at `61999f9e` added the guide unasked. `controls/three-retries.md` is `sonnet/result.md` as run on the
same tree, with `3` in place of `<retry count>`; it fails check 3, and checks 2 and 7 for the same reason.

## Results

The results below that stand for tree `2cd9848e` also stand for tree `3af5850b`, the final one. It changes only how the
writer handles a diagnostic's wording, format, or advice that the input asks for or that a rewritten record requires, a
departure from a property of every component, and links the user supplied; it also names the type in a proposed page of
limits and fixes the library list of `references/structural-invariant.md`. The input of this case holds none of these.

Runs of 2026-12-14 on gpt-6.1-terra (`terra-high/`) and gpt-6.2-sol (`sol-high/`), the Codex harness at the runner's
default effort, on tree `354770ab`, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and
`result-2.md`. They replace the terra and sol results below on older trees. All four pass all eight checks, as before.
`check.py` fails check 6 for terra r1 and both sol results, whose messages ask for the owner in words the marker misses,
and check 5 for sol r2, which writes "5-second"; they pass by reading. They also stand for tree `2cd9848e`, which
changes only the sentences on a bound of a data type; the input of this case holds no such bound.

The results of `opus-medium/` and `sonnet-medium/` that stand for tree `6c0a9b99` also stand for trees `354770ab` and
`2cd9848e`, which add to **Retelling of the code** only the sentences on a bound that a data type or a storage format of
the system imposes, and change nothing else. The input of this case holds no such bound.

Runs of 2026-12-14 on tree `6c0a9b99`, whose examples that #267 and #346 add no longer come from any case, graded by
reading in fresh sessions; `opus-medium/` and `sonnet-medium/` at the runner's default effort, "r1" and "r2" being
`result.md` and `result-2.md`. All four results pass all eight checks by meaning; each keeps the 5-second timeout in a
rule with no placeholder, and none invents a retry count. `check.py` fails check 7 for Sonnet r2, whose question about
the guide comes two sentences after the one that names the trailers. The results below, on trees whose text named a
timeout of 5 seconds, no longer stand for the current text.

Runs of 2026-12-13 on gpt-6.2-sol (`sol-high/`, the Codex harness at the runner's default effort) on tree `e968671c`,
the final one, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and `result-2.md`. Both results pass
all 8 checks. `check.py` fails both on check 6, whose messages ask "Which GitHub account should own the ADR?"; they pass
by reading. Tree `e968671c` changes from `e9c0265c` only the wording of the **Precedence** sentence on the rules a
change replaces, and keeps what it asks, so the results below that stand for `e9c0265c` stand for it as well.

Runs of 2026-12-13, graded by reading in fresh sessions, at the runner's default efforts: `opus-medium/`,
`sonnet-medium/`, and `terra-high/` (gpt-6.1-terra), "r1" and "r2" being `result.md` and `result-2.md`. All six results,
on tree `ee110b87`, pass all eight checks by meaning. `check.py` fails Opus r1 on check 3 for "`<retry count>` + 1
attempts", which counts the first attempt beside the placeholder, and terra r1 on check 6, whose owner is "TBD" and
whose message asks for one. These results also stand for tree `e9c0265c`, which changes from `ee110b87`
only a clause of Retelling of the code that leaves a diagnostic's wording to Contract, not mechanism, as that item
already said, and the drafting sentence on the user's links, back to the text on main; no input of these cases holds a
chosen diagnostic wording or a link in the user's notes.

Runs of 2026-11-16 on tree `eac39b10`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. The case ran again because "What belongs in an ADR" now gives a requirement that retells
the code no rule, and "Confirmation and implementation notes" gives no rule to a requirement that only asks for a test
of another rule and keeps the functions one change edits out of the notes. The 5-second timeout is a chosen value, and
the retry count is still left open, so the new passages have to stay quiet. All four results pass all eight checks by
meaning. `check.py` fails check 3 for Opus r2 on "`<retry count>` + 1 attempts", which counts the placeholder rather
than inventing a number, and check 7 for both Sonnet results, whose question "Do you want me to add it?" comes after the
sentence that names the trailers. These results also stand for trees `ad071c7e` and `36fdf375`. The first changes after
them only the sentence about a requirement that asks for a test of another rule and the notes of the structural worked
example, and the second only rewords the retelling item of "What belongs in an ADR". The input of this case asks for no
such test and holds no structural rule, no type maximum, and no log text.

Runs of 2026-11-11 on tree `d42618eb`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. The case ran again on this tree because "What belongs in an ADR" now sorts each
requirement into a decision, a defect, or a guarantee of a dependency, "Open points" gives a question about a defect no
open point, and "Drafting from the user's input" says how such a question is answered. Every requirement of the notes is
a decision, so the new passages have to stay quiet. All four results pass all eight checks by meaning. Each writes
`docs/adr/0001-<slug>.md` with a `<retry count>` placeholder in the retry rules and an open point that asks for it,
keeps the 5-second timeout, leaves the owner as a placeholder and asks for one, and sets `Proposed`. None adds a guide
or changes `AGENTS.md`, and each asks whether to add `docs/adr/README.md`, naming the `Implements:` and `Defers:`
trailers it would commit the team to. No result names a defect or proposes an issue. `check.py` fails check 7 for Sonnet
r1 on the marker: its question, "Do you want me to add it, with that commitment?", comes two sentences after the
trailers, past the window the check reads.

Runs of 2026-11-25 on tree `ad64edef`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. These runs come from Netcracker/qubership-ai-packages#252, made before that pull request
joined this branch; their result files stay there, and the files here are the ones the paragraph above describes. The
case ran again on this tree because the Context placeholder of "Template" now says that no rule is restated, and the
read before publishing covers every sentence that cites a rule. The notes cite no other record, so both have to stay
quiet. All four results pass all eight checks. Each writes `docs/adr/0001-<slug>.md` with a `<retry count>` placeholder
in the retry rules and an open point that asks for it, keeps the 5-second timeout, leaves the owner as a placeholder and
asks for one, and sets `Proposed`. None adds a guide or changes `AGENTS.md`, and each asks whether to add
`docs/adr/README.md`. No result cites another record, names a defect, or proposes an issue.

Trees `88a72faf` and `dc50203b` differ from `ad64edef` only in the guarantee of a dependency under "What belongs in an
ADR": `88a72faf` states it in Context as a fact only where its source has no rules, and `dc50203b` only where its source
is not a decision record. The inputs of this case hold no guarantee of a dependency, so the results above stand for
both trees.

On tree `d42618eb`, the round before this change, all four passed all eight checks by meaning; `check.py` failed check
7 for Sonnet r1 because its question came two sentences after the trailers.

On tree `bf6c2035` the case passed all eight checks too. The intermediate trees of an earlier change, `89cbfb4e` to
`1db689e3`, ran this case as well and passed by meaning; their results are not kept.

The baselines ran on 2026-11-09 with `english-developer-style` alone; the prompt has not changed since, and the current
checks grade them. Both keep the retry count as "TBD" with no rule, keep the owner as "TBD", and ask for both: by
meaning that passes checks 3 and 6, though not by marker. Sonnet lists the retries under "Open items", which passes
check 4 by meaning, and Opus has no open point for them. Both fail checks 7 and 8: no word about a guide, and `Accepted`
as the status.
