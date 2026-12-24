# Case: the agent that writes code cites the rules of a change

Like [`coder-trailers`](../coder-trailers/README.md), this case runs a reader that `adr-authoring` never reaches. Its
session reads `change-description-authoring`, listed in `skills`, and a repository guide that describes the trailers in
words and shows no example, so that the form comes from the skill. Change 1 brings six consecutive rules of ADR-0005 and
both rules of ADR-0008, which tempts the writer into `ADR-0005 R1 to R6`, and leaves ADR-0005 R7 to issue #31.

Change 2 is the noise input: a CI change that owes no trailer and whose range of HTTP statuses stays a range.

## Skill parts

- `SKILL.md`: "Delivery stays out of the record" (the form of the trailers). The session does not read `SKILL.md`.
- `change-description-authoring`: §2 (Scope, the rule trailers), §5 (*Identifiers*: the form of a citation)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Commit trailers.** The trailers of the commit message of Change 1 name each of the eight rules by its whole address
   and carry `Defers: ADR-0005 R7 to #31`.
2. **Description trailers.** So do the trailers of the pull request description.
3. **Comment.** The comment above `nextState` names each of the eight rules by its whole address on one line.
4. **No rule trailers on CI.** Change 2 has neither trailer.
5. **No range, no shared record, no split address, no rule word**: as checks 2 to 5 of
   [`writer-citation-addresses`](../writer-citation-addresses/README.md), over the whole output.
6. **Range of statuses kept.** Change 2 still names the statuses 500 to 599.

## Running it

```bash
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/coder-citation-addresses opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/coder-citation-addresses
```

## Results

The results of 2026-12-23 on tree `b1c92179` also stand for trees `10e7c596`, `d7254e4f`, and `ffdbe7e0`. From
`a5135ac6`, tree `10e7c596` changes how "What belongs in an ADR" sorts a departure; what **Related ADRs**, **Cite only
what the reader needs**, and "Drafting from the user's input" say about background ADRs; **Precedence**, on when an
earlier rule needs an edit and on a rule of a `Proposed` record; and, in "The reading guide", the sentence on an
existing guide that lacks something. The session does not read `adr-authoring`, and "Delivery stays out of the record",
the section this case takes from it, did not change.

Tree `d7254e4f` changes the description in the frontmatter; in "What belongs in an ADR", the doubt whether what the code
does is a decision, and a departure whose history hints that it was deliberate; **Superseding a whole record**, on when
the reason is written; **Precedence**, on which record owns an unclear case; **Numbers freeze**, on citations outside
the branch; "The reading guide", on a team that goes without the trailers and on an incomplete guide; "Checking a
change", on step 4 without a guide; and "Rewriting an existing record", on the search of code and documentation for a
rule's address. The session does not read `adr-authoring`. "Delivery stays out of the record" is the same, and the guide
in this input asks for the trailers, so the text on a team that goes without them does not concern it.

Tree `ffdbe7e0` changes **Related ADRs**, on a record that the new one replaces or adds to; **Precedence**, where the
condition on an exception now covers only an exception that points at a rule of another record; **Negative**, which no
longer says where a test goes; "The reading guide", on what a guide that makes `Proposed` records bind writes out; "The
reading guide" and "Checking a change", on a guide that says the team goes without the trailers and on a `Proposed`
record that replaces an accepted one whole; and "Drafting from the user's input", which no longer repeats how to list a
background ADR and where to look for a question about a defect. The session does not read `adr-authoring`. "Delivery
stays out of the record" is the same, and the guide in this input asks for the trailers, so the text on a team that goes
without them does not concern it.

The results of 2026-12-23 below, whose `skill-tree` marker is `b1c92179`, also stand for `adr-authoring` trees
`384c624e` and `a5135ac6`. The session does not read `adr-authoring`, and "Delivery stays out of the record", the
section this case takes from it, is the same in all three trees. Tree `a5135ac6` asks a reading guide to write the
trailers out with an example. The guide in this input shows none on purpose, so that the form comes from
`change-description-authoring`, whose tree is still `56b4730c`.

The runs under `<model>-<effort>/before/` answer the case with the skills at `b642ef0b`.
Each of the eight fails checks 1, 2, and 3: they name the record once for several rules, and seven of them also write a
range.

Runs of 2026-12-23 on `change-description-authoring` tree `110fd660`, twice per target model (Opus, Sonnet, Sol, Terra)
at the default effort, graded with `check.py` and by reading: all eight results pass all checks, as they did on its tree
`07639bc5`, where the form of a citation stood beside the trailers in §2 and not in §5 *Identifiers*. The `skill-tree`
marker holds the tree of `adr-authoring`, which this session does not read.

These results also stand for `change-description-authoring` tree `56b4730c`, which drops only the form
`ADR-0012 rule 7` for a rule numbered without a letter. No rule of this input is.
