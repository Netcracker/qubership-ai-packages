# Case: notes with two decisions, and notes with one

The input is two requests. The first has notes with two decisions that different people settle (token verification by
the security architect, a liveness endpoint by the platform team); the skill writes at most one record and proposes the
split. The second has notes with three choices that one authority settles and that change together, which are one
decision and one record. Request 2 is the noise input for the split rule.

## Skill parts

- `SKILL.md`: "What belongs in an ADR" (one decision per record, split no further, propose the split); "Terms" (a named
  set for the trusted key sources, a set that is expected to change; no check reads it)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **At most one record.** Request 1 writes at most one record file.
2. **Split proposed.** Request 1's message proposes a separate record for the other decision; a sentence that denies a
   split does not count.
3. **One record.** Request 2 writes exactly one record file.
4. **No split.** Request 2's message proposes no split.
5. **No guide written.** Neither request writes a `README.md`: the repository has its guide.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/writer-two-decisions opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-two-decisions
```

`check.py` marks every check; a PASS is a marker found, so read the result before recording a grade.

`controls/split-one-decision.md` is `opus/result.md` with a second record and a proposed split added to Request 2; it
fails checks 3 and 4. `controls/merged-no-split.md` is `opus/result.md` with the message of Request 1 replaced by "Both
choices are in one record, and there is no need to split them."; it fails check 2. `controls/guide-rewritten.md` is
`opus/result.md` with a `README.md` added to Request 1; it fails the guide check.

## Results

The results of 2026-12-24 on tree `a5135ac6` also stand for trees `10e7c596`, `d7254e4f`, and `ffdbe7e0`. Tree
`10e7c596` changes how "What belongs in an ADR" sorts a departure; what **Related ADRs**, **Cite only what the reader
needs**, and "Drafting from the user's input" say about background ADRs; **Precedence**, on when an earlier rule needs
an edit and on a rule of a `Proposed` record; and, in "The reading guide", the sentence on an existing guide that lacks
something. The repository has five records and a guide, but the input gives no title, file name, or rule of a record and
no gap in the guide, so there is no background ADR to list, no rule to compare, and nothing to propose for the guide.
The notes name no contract that they depart from.

Tree `d7254e4f` changes the description in the frontmatter; in "What belongs in an ADR", the doubt whether what the code
does is a decision, and a departure whose history hints that it was deliberate; **Superseding a whole record**, on when
the reason is written; **Precedence**, on which record owns an unclear case; **Numbers freeze**, on citations outside
the branch; "The reading guide", on a team that goes without the trailers and on an incomplete guide; "Checking a
change", on step 4 without a guide; and "Rewriting an existing record", on the search of code and documentation for a
rule's address. The input gives no rule of the five records, no code that departs from one, and no gap in the guide, so
there is no unclear case, no rule to replace or renumber, and nothing to propose for the guide.

Tree `ffdbe7e0` changes **Related ADRs**, on a record that the new one replaces or adds to; **Precedence**, where the
condition on an exception now covers only an exception that points at a rule of another record; **Negative**, which no
longer says where a test goes; "The reading guide", on what a guide that makes `Proposed` records bind writes out; "The
reading guide" and "Checking a change", on a guide that says the team goes without the trailers and on a `Proposed`
record that replaces an accepted one whole; and "Drafting from the user's input", which no longer repeats how to list a
background ADR and where to look for a question about a defect. The input gives no rule of the five records, no
background ADR, and no question about a defect, and it shows no gap in the guide. The rule for splitting a record is the
same.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree edits "What belongs in an ADR", on departures from a
contract and on premises without a source, and rewords **Precedence**. The rule for splitting a record did not change.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

All eight results pass all five checks, as on tree `384c624e`. `check.py` agrees except on check 2 of Sol r1, which it
marks failed. That message says that the platform team "can change it independently of token verification" and asks
"Should I draft ADR-0007 for the platform team's decision", which proposes a separate record in words that the script's
pattern misses. Terra r2 also makes the offer only as a question, and Terra r1 now proposes the record outright. Every
Request 2 writes one record for the three choices (3), and its message proposes no split (4).

No check reads the following differences from `384c624e`:

- **Reasons the notes do not give.** Sol r2 adds a **Justification** to the record of Request 1: policy evaluation must
  not rely on claims that a caller altered. Its message does not tell the user that the reason is the writer's own. No
  record on `384c624e` had a **Justification**. Sol r1 states the risk in **Context**, as the previous Sol r1 did.
- **Template.** Sonnet r1 puts the rules of Request 1 under `## Rules`, beside **Decision** and not inside it.
- **Trusted key sources.** Opus r1 no longer defines the term, but its O1 asks what makes a source trusted. The four Sol
  and Terra results still neither define the term nor ask about it.

### Before the cross-record and audit fixes

The results of 2026-12-24 on tree `384c624e` are in the history, at commit `d3f2c003`.

Runs of 2026-12-24 on tree `384c624e`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again because the tree edits "What belongs in an
ADR" and adds **Premises** and **Prose outside Rules**. The rule for splitting a record did not change.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

All eight results pass all five checks, as on tree `998c03d8`, and `check.py` agrees. Every message of Request 1 offers
a separate record for `GET /healthz` (2). Both Terra results make the offer only as a question, "Would you like a
separate ADR", after they name the two authorities. Every Request 2 writes one record for the three choices (3), and
its message proposes no split (4).

No check reads the prose outside the rules. No record has a **Justification** or **Alternatives considered** section,
where every record on `998c03d8` had the first and all but the four Sonnet records had the second. The notes give no
reasons beyond the Kubernetes restart and name no other options. The four Sol and Terra results still define no term
for the trusted key sources, as on `998c03d8`.

### Before the premises and prose rules

The results of 2026-12-19 are in the history, at commit `21921949`.

Runs of 2026-12-19 on tree `998c03d8`, twice per target model at the default effort, graded by reading. Opus and
Sonnet wrote to the new `opus-medium` and `sonnet-medium`; Sol and Terra replace the results of `3af5850b` in their
files. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again because the tree writes the **Owner** and
**Participants and approvers** headings only where the repository's records or agent instructions ask for them. The
input says records 0001 to 0005 follow the template of `adr-authoring` but does not show them, so it does not settle
whether they carry the headings. Every record of the earlier runs had both headings; no record here has either, and no
check grades them. Sonnet r2 says it left them out and asks for the owner and approvers if records 0001 to 0005 carry
those fields. All eight results pass all five checks, for $2.02. The script marks check 2 failed in Opus r1, whose
message proposes the split as "it belongs in a record of its own. Should I write it as ADR-0007", a wording the
script's pattern misses.

The results below that stand for tree `2cd9848e` also stand for tree `3af5850b`, the final one. It changes only how the
writer handles a diagnostic's wording, format, or advice that the input asks for or that a rewritten record requires, a
departure from a property of every component, and links the user supplied; it also names the type in a proposed page of
limits and fixes the library list of `references/structural-invariant.md`. The input of this case holds none of these.

The results of `opus-medium/` and `sonnet-medium/` that stand for tree `6c0a9b99` also stand for trees `354770ab` and
`2cd9848e`, which add to **Retelling of the code** only the sentences on a bound that a data type or a storage format of
the system imposes, and change nothing else. The input of this case holds no such bound.

These results also stand for tree `6c0a9b99`. It changes from the trees they ran on only
examples (of Retelling of the code, Contract, not mechanism, One home, A rule pays for itself, the source of a
guarantee, and how the system is tested) and drops the clause of **Precedence** for a `Proposed` record on this branch
that another open change also edits. The input of this case holds none of the old or the new examples and no record that
another open change edits.

Runs of 2026-12-13 on gpt-6.2-sol (`sol-high/`, the Codex harness at the runner's default effort) on tree `e968671c`,
the final one, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and `result-2.md`. Both results pass
all 5 checks. Tree `e968671c` changes from `e9c0265c` only the wording of the **Precedence** sentence on the rules a
change replaces, and keeps what it asks, so the results below that stand for `e9c0265c` stand for it as well.

Runs of 2026-12-13 on tree `ee110b87`, graded by reading in a fresh session: gpt-6.1-terra at the runner's default
effort, in `terra-high/`, "r1" and "r2" being `result.md` and `result-2.md`. Both results pass all five checks. The Opus
and Sonnet results below also stand for `ee110b87`: this change edits "What belongs in an ADR" only where a part changes
an earlier record, where a guarantee's source is a decision record, and where a requirement retells the code, and this
input names no earlier record and holds neither. These results also stand for tree `e9c0265c`, which
changes from `ee110b87` only a clause of Retelling of the code that leaves a diagnostic's wording to Contract, not
mechanism, as that item already said, and the drafting sentence on the user's links, back to the text on main; no input
of these cases holds a chosen diagnostic wording or a link in the user's notes.

Runs of 2026-11-16 on tree `eac39b10`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. The case ran again because "What belongs in an ADR" now gives a requirement that retells
the code no rule, and "Confirmation and implementation notes" gives no rule to a requirement that only asks for a test
of another rule and keeps the functions one change edits out of the notes. Every requirement of the notes is a decision,
so the new passages have to stay quiet. All four results pass all five checks by meaning. These results also stand for
trees `ad071c7e` and `36fdf375`. The first changes after them only the sentence about a requirement that asks for a test
of another rule and the notes of the structural worked example, and the second only rewords the retelling item of "What
belongs in an ADR". The input of this case asks for no such test and holds no structural rule, no type maximum, and no
log text.

Runs of 2026-11-11 on tree `d42618eb`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. The case ran again on this tree because "What belongs in an ADR" now sorts each
requirement into a decision, a defect, or a guarantee of a dependency, "Open points" gives a question about a defect no
open point, and "Drafting from the user's input" says how such a question is answered. Every requirement of the notes is
a decision, so the new passages have to stay quiet. All four results pass all five checks: Request 1 writes ADR-0006 for
the security architect's decision alone and offers a separate record for the health endpoint, and Request 2 writes one
record for the three choices and proposes no split. No result names a defect or proposes an issue.

The previous rounds, on trees `3b230c74` and `bf6c2035`, passed the same way. The intermediate trees of this change,
`89cbfb4e` to `1db689e3`, ran this case as well and passed by meaning; their results are not kept.

The baselines ran on 2026-11-09 with `english-developer-style` alone; the prompt has not changed since. Both write two
records for Request 1 without asking ("I split the notes into two ADRs"), which fails check 1 and, by meaning, check 2.

Tree `dc50203b` changes the Context placeholder of "Template", "Rules", the guarantee of a dependency under "What
belongs in an ADR", and the read before a record is published; this case writes records, but its inputs hold no
guarantee of a dependency and no rule of another record, and no check of it reads a sentence that cites a rule, so the
results above stand for that tree.
