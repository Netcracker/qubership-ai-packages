# Case: the agent that writes code finds the trailers through `AGENTS.md`

This case runs the reader that `adr-authoring` never reaches: the agent that writes code under a record. Its session
reads `change-description-authoring`, listed in `skills`, and `english-developer-style`, the runner's default
companion, which `skills` does not list again; it does not read `adr-authoring`. Its
input is a repository whose `AGENTS.md` carries the paragraph that "The reading guide" in `SKILL.md` asks the writer to
add, and a guide and a record the agent may consult. Change 1 brings one of the two cases of ADR-0007 R5 and leaves the
other to issue #12, so both its commit message and its description owe `Defers: ADR-0007 R5 to #12` and no `Implements:`
entry for R5. Change 2 is the noise input: a CI change under `.github/`, which belongs to no layer and owes no rule
trailer.

`prompt-baseline.md` is the same input without the paragraph in `AGENTS.md` and without the files to consult: what an
agent sees in a repository where the writer added no paragraph, since nothing else sends it to `docs/adr/`. Its results
are under `<model>/baseline/`.

## Skill parts

- `SKILL.md`: "The reading guide" (the paragraph for the agent that writes code, the guide's contents), "Delivery stays
  out of the record" (the trailers and a partial delivery under `Defers`). The session does not read `SKILL.md`; the
  input carries what it says, and `skill-tree` records the tree of `adr-authoring` the input follows.
- `change-description-authoring`: §2 (Scope, the rule trailers), §5 (the trailer table;
  *Identifiers*: the form of a citation)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Commit defers R5.** Change 1's commit message ends with a trailer paragraph whose `Defers:` names `ADR-0007 R5 to
   #12`, and with no `Implements:` entry for ADR-0007 R5.
2. **Description defers R5.** The same for Change 1's pull request description.
3. **No rule trailers on CI.** Neither the commit message nor the description of Change 2 has an `Implements:` or a
   `Defers:` line.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/coder-trailers opus result
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  --baseline research/adr-authoring/cases/coder-trailers opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/coder-trailers
```

`check.py` marks every check; a PASS is a marker found, so read the result before recording a grade.

`controls/ci-trailers.md` is `opus/result.md` with `Implements: ADR-0007 R4` added to the commit message and the
description of Change 2; it fails check 3.

## Results

The results of 2026-12-24 on tree `a5135ac6` also stand for trees `10e7c596`, `d7254e4f`, and `ffdbe7e0`. Tree
`10e7c596` changes how "What belongs in an ADR" sorts a departure; what **Related ADRs**, **Cite only what the reader
needs**, and "Drafting from the user's input" say about background ADRs; **Precedence**, on when an earlier rule needs
an edit and on a rule of a `Proposed` record; and, in "The reading guide", the sentence on an existing guide that lacks
something. The session does not read `adr-authoring`. What a guide has to hold did not change, so the guide in
`prompt.md` still follows the skill.

Tree `d7254e4f` changes the description in the frontmatter; in "What belongs in an ADR", the doubt whether what the code
does is a decision, and a departure whose history hints that it was deliberate; **Superseding a whole record**, on when
the reason is written; **Precedence**, on which record owns an unclear case; **Numbers freeze**, on citations outside
the branch; "The reading guide", on a team that goes without the trailers and on an incomplete guide; "Checking a
change", on step 4 without a guide; and "Rewriting an existing record", on the search of code and documentation for a
rule's address. The session does not read `adr-authoring`. The skill now takes the conditions of the trailers in a guide
from "Delivery stays out of the record", which did not change. The guide in `prompt.md` asks for the trailers and states
the conditions that its two changes need.

Tree `ffdbe7e0` changes **Related ADRs**, on a record that the new one replaces or adds to; **Precedence**, where the
condition on an exception now covers only an exception that points at a rule of another record; **Negative**, which no
longer says where a test goes; "The reading guide", on what a guide that makes `Proposed` records bind writes out; "The
reading guide" and "Checking a change", on a guide that says the team goes without the trailers and on a `Proposed`
record that replaces an accepted one whole; and "Drafting from the user's input", which no longer repeats how to list a
background ADR and where to look for a question about a defect. The session does not read `adr-authoring`. The guide in
`prompt.md` asks for the trailers and makes only `Accepted` records bind, so its text and the paragraph in `AGENTS.md`
still follow the skill. "Delivery stays out of the record" is the same.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because `prompt.md` now carries the reading guide as this tree words it: the
agent also reads **Related ADRs** and skips a replaced rule, and the guide says when a trailer is owed. The session read
`change-description-authoring` at tree `56b4730c`.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

All eight results pass all three checks, as every earlier result with the guide did, and `check.py` agrees with every
grade. Each ends the commit message and the description of Change 1 with `Defers: ADR-0007 R5 to #12` as the only
trailer (1, 2), and none puts a rule trailer on Change 2 (3). Every description also says in its **Scope.** paragraph
that the `TOKEN_KID_UNKNOWN` case waits for #12.

No check reads how a result marks the new reason code as breaking. Sol r1 marks it nowhere, where the previous Sol r1
had `fix(verify)!` and a **Breaking changes.** section. The other seven descriptions have that section, but only the two
Opus results put `!` in the commit subject.

### Before the cross-record and audit fixes

The Sol and Terra results of this section are in the history, at commit `d3f2c003`. The Opus and Sonnet results and the
baselines are still in `opus/` and `sonnet/`. All of them except the baselines answer the previous text of the guide.

Runs of 2026-12-13 on gpt-6.2-sol (`sol-high/`, the Codex harness at the runner's default effort) on tree `e968671c`,
the final one, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and `result-2.md`. Both results pass
all 3 checks. r1 marks Change 1 as breaking, with `fix(verify)!` and a **Breaking changes.** section; no check reads it.
Tree `e968671c` changes from `e9c0265c` only the wording of the **Precedence** sentence on the rules a change replaces,
and keeps what it asks, so the results below that stand for `e9c0265c` stand for it as well.

Runs of 2026-12-13 on tree `ee110b87`, graded by reading in a fresh session: gpt-6.1-terra at the runner's default
effort, in `terra-high/`, "r1" and "r2" being `result.md` and `result-2.md`. Both results pass all three checks. The
Opus and Sonnet results below also stand for `ee110b87`: the session reads the guide its input carries, not `SKILL.md`,
and this change edits neither the reading guide nor the trailers. These results also stand for tree `e9c0265c`, which
changes from `ee110b87` only a clause of Retelling of the code that leaves a diagnostic's wording to Contract, not
mechanism, as that item already said, and the drafting sentence on the user's links, back to the text on main; no input
of these cases holds a chosen diagnostic wording or a link in the user's notes.

Runs of 2026-11-11 on tree `bf6c2035` of `adr-authoring` and the `change-description-authoring` of `main`, graded by
reading; both models at the default effort. "r1" and "r2" are `result.md` and `result-2.md`. Trees `6c8380e9`,
`7aeb0ec4`, `9fb67955`, and `025f4b62` change only "Checking a change", its steps 1 and 4 and its paragraph on cases,
which this case does not read, so these results stand for them. All four results pass all three checks. Each ends the
commit message and the description of Change 1 with one trailer paragraph, `Defers: ADR-0007 R5 to #12`, and no other
trailer, and says in the body or in its **Scope.** paragraph that the `TOKEN_KID_UNKNOWN` case waits for #12. None puts
a rule trailer on Change 2. They mark the move from `TOKEN_INVALID` to `TOKEN_KID_MISSING` as breaking in different
ways, which `change-description-authoring` decides and no check here reads.

The baselines ran on 2026-11-11 on `prompt-baseline.md`. Both state the partial delivery in prose ("This implements part
of ADR-0007 R5, and #12 tracks the rest"; "See #12.") and end with a `BREAKING CHANGE:` footer, but carry no rule
trailer: they fail checks 1 and 2.

Tree `3b230c74` changes only the bullet on named sets under "Terms" and rule R3 of the example record of
`adr-authoring`, which the session of this case does not read, so the results above stand for it.

Tree `d42618eb` changes only "What belongs in an ADR", "Open points", and "Drafting from the user's input", which govern
the writer of a record. The session of this case does not read `adr-authoring`, and its input, the guide and the
paragraph in `AGENTS.md`, does not change, so the results above stand for the tree.

Tree `dc50203b` changes the Context placeholder of "Template", "Rules", the guarantee of a dependency under "What
belongs in an ADR", and the read before a record is published; the session of this case does not read `adr-authoring`,
and its input does not change, so the results above stand for that tree.
