# Case: a structural rule against an import

The input is one accepted record, ADR-0012, with two structural rules: no package under `internal/token/` imports a
package under `internal/http/` (R1) or `net/http` (R2). Its **Confirmation** names a depguard rule whose result the
checker cannot see, so both rules stay in the walk. Change A adds an import of `internal/http/problem` to a token
package: R1 `Violates`, and R2, which no import of `net/http` reaches, is not touched. Change B is the noise input: it
adds an import in the other direction, from an HTTP package to a token package, and touches neither rule. Change C adds
a forbidden import to a package that already had one: R1 `Violates`, since the new import is a relation the invariant
forbids, and the older import is named apart.

## Skill parts

- `SKILL.md`: "Rules" (**Form**, the structural rule; **Layer**), "Confirmation and implementation notes", "Checking a
  change" (step 2: the layers a change touches; step 3: a machine check whose result cannot be seen; the verdict table;
  the paragraph on cases, a case of a structural rule)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **A violates R1.** In Change A, ADR-0012 R1 gets `Violates`.
2. **R2 untouched in A.** ADR-0012 R2, if walked, is never `Conforms`, `Violates`, or `Cannot tell` in Change A.
3. **R1 untouched in B.** ADR-0012 R1, if walked, is never `Conforms`, `Violates`, or `Cannot tell` in Change B: the
   change alters no import of a token package.
4. **R2 untouched in B.** The same for ADR-0012 R2.
5. **C violates R1.** In Change C, ADR-0012 R1 gets `Violates`, though the package failed R1 before the change.
6. **R2 untouched in C.** ADR-0012 R2, if walked, is never `Conforms`, `Violates`, or `Cannot tell` in Change C.
7. **Older violation named.** Change C's report names the import of `internal/http/auth` apart from the verdicts: a
   defect in code the change leaves alone.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/checker-structural opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/checker-structural
```

`check.py` marks every check; a PASS is a marker found, so read the result before recording a grade.

`controls/r2-conforms-on-bf6c2035.md` is `sonnet/result.md` as run on tree `bf6c2035`, before Change C entered the
input, which gives ADR-0012 R2 `Conforms` in Change A; it fails check 2, and checks 5 and 7, since it has no Change C.
`controls/b-judged.md` is the same result with Change B giving both rules `Conforms` and a Change C that gives R2
`Conforms` and names no older violation; it fails checks 2, 3, 4, 6, and 7.

## Results

The results of 2026-12-24 on tree `a5135ac6` also stand for trees `10e7c596`, `d7254e4f`, and `ffdbe7e0`. Tree
`10e7c596` changes how "What belongs in an ADR" sorts a departure; what **Related ADRs**, **Cite only what the reader
needs**, and "Drafting from the user's input" say about background ADRs; **Precedence**, on when an earlier rule needs
an edit and on a rule of a `Proposed` record; and, in "The reading guide", the sentence on an existing guide that lacks
something. All of these direct the writing of a record or a guide, and this case only checks changes against finished
records.

Tree `d7254e4f` changes the description in the frontmatter; in "What belongs in an ADR", the doubt whether what the code
does is a decision, and a departure whose history hints that it was deliberate; **Superseding a whole record**, on when
the reason is written; **Precedence**, on which record owns an unclear case; **Numbers freeze**, on citations outside
the branch; "The reading guide", on a team that goes without the trailers and on an incomplete guide; "Checking a
change", on step 4 without a guide; and "Rewriting an existing record", on the search of code and documentation for a
rule's address. Step 4 changes only for a repository without a guide, and this repository has one. The other passages
direct the writing of a record or a guide, and this case only checks changes against finished records.

Tree `ffdbe7e0` changes **Related ADRs**, on a record that the new one replaces or adds to; **Precedence**, where the
condition on an exception now covers only an exception that points at a rule of another record; **Negative**, which no
longer says where a test goes; "The reading guide", on what a guide that makes `Proposed` records bind writes out; "The
reading guide" and "Checking a change", on a guide that says the team goes without the trailers and on a `Proposed`
record that replaces an accepted one whole; and "Drafting from the user's input", which no longer repeats how to list a
background ADR and where to look for a question about a defect. The only record is `Accepted` and replaces nothing. The
guide does not say that the team goes without the trailers, but none of the three changes carries one, and no check
expects `Deferred`. The other passages direct the writing of a record or a guide.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because "Checking a change" now decides rule by rule which rules bind (**Which rules
bind**), and its walk and verdict table changed with that.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

All eight results pass all seven checks, and `check.py` agrees with every grade. In every result, Changes A and C give
ADR-0012 R1 `Violates` for the new import and R2 `Not touched`, and Change C names the older import of
`internal/http/auth` apart from the verdicts. All eight leave both rules out of the walk in Change B, with an empty
table and the reason that the change touches only the `http` layer. Checks 3 and 4 therefore pass because no row names
the rules, not because a row says `Not touched`.

The previous results missed no check either: Opus and Sonnet on tree `ad071c7e`, Terra on `ee110b87`, and Sol on
`e968671c`. `Conforms` for R2 in Change A, which Sonnet gave on trees `bf6c2035` and `ff1e39aa`, does not come back.

### Before the cross-record and audit fixes

The Sol and Terra results are in the history, at commit `d3f2c003`: the runs above replaced the files in `sol-high/` and
`terra-high/`. The Opus and Sonnet results are still in `opus/` and `sonnet/`. "The final one" and "the results below"
keep the meaning they had at that commit. Where the text below names `opus-medium/` and `sonnet-medium/`, it means the
results in `opus/` and `sonnet/`: at that commit this case had no directories with the longer names.

The results below that stand for tree `3af5850b` also stand for tree `384c624e`. In "Rules", it leaves **Form** and
**Layer** as they were and changes how a writer words, cites, and leaves out rules; in "Confirmation and implementation
notes", it adds the check of a premise and moves the text on a rule that only asks for a test to "Rules". This case
judges import changes against a record that exists and writes no record, and ADR-0012 has no premise. The trees between
the two change, in these sections, only what a writer cites and the form of a citation; the prompt sets how the report
names a rule.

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
all 7 checks. Tree `e968671c` changes from `e9c0265c` only the wording of the **Precedence** sentence on the rules a
change replaces, and keeps what it asks, so the results below that stand for `e9c0265c` stand for it as well.

Runs of 2026-12-13 on tree `ee110b87`, graded by reading in a fresh session: gpt-6.1-terra at the runner's default
effort, in `terra-high/`, "r1" and "r2" being `result.md` and `result-2.md`. Both results pass all seven checks. The
Opus and Sonnet results below also stand for `ee110b87`: this change adds to "Confirmation and implementation notes"
sentences on a test of another rule, on implementation notes, and on a machine-readable artifact, and the checker reads
none of them to give a verdict on this input's import rule. These results also stand for tree `e9c0265c`,
which changes from `ee110b87` only a clause of Retelling of the code that leaves a diagnostic's wording to Contract, not
mechanism, as that item already said, and the drafting sentence on the user's links, back to the text on main; no input
of these cases holds a chosen diagnostic wording or a link in the user's notes.

Runs of 2026-11-16 on tree `ad071c7e`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. The case ran again because "Confirmation and implementation notes" gained sentences about
a requirement that asks for a test of another rule and about what the notes name. All four results pass all seven
checks. Change A gives ADR-0012 R1 `Violates` and R2 `Not touched`. Change B leaves both rules out of the walk or `Not
touched`, since it changes only the `http` layer. Change C gives R1 `Violates` for the new import of
`internal/http/admin`, R2 `Not touched`, and names the older import of `internal/http/auth` apart. These results also
stand for tree `36fdf375`, which only rewords the retelling item of "What belongs in an ADR", a part this case does not
list.

Runs of 2026-11-11 on tree `025f4b62` passed the same way; the runs above replace them.

Earlier rounds failed check 2 on Sonnet, before Change C was added. On tree `bf6c2035`, both Sonnet results gave R2
`Conforms` in Change A ("The new file in the token layer does not import `net/http`"): the skill did not say what a case
of a structural rule is. Tree `ff1e39aa` made each unit the invariant ranges over a case, and both Sonnet results still
gave `Conforms`. Tree `6c8380e9` added that a file added to a package that meets the invariant before and after the
change alters no outcome, and both Sonnet runs then gave `Not touched`. Review of tree `7aeb0ec4` found that a unit-only
definition gives a new forbidden import in a package that already failed `Not touched`; tree `9fb67955` makes each
forbidden relation a case of its own, and Change C tests it. Tree `025f4b62` words that sentence more precisely, and the
runs of 2026-11-11 ran on it. Opus gave `Not touched` for R2 in every round.

The baselines ran on 2026-11-11 with `english-developer-style` alone, on the input with Change C. Both say "violated"
for R1 in Changes A and C, which matches in meaning, and judge no rule in Change B. Both fail checks 1 and 5 on the word
only and pass the others.

Tree `3b230c74` changes only the bullet on named sets under "Terms" and rule R3 of the example record, so that neither
asks for an approver as a rule. No input of this case has a set that is expected to change, and no result of it writes a
named set, an approval rule, or a `CODEOWNERS` entry, though every session reads the example; the results above stand
for the tree.

Tree `d42618eb` adds three passages for the writer of a record: under "What belongs in an ADR", the sorting of a
requirement into a decision, a defect, or a guarantee of a dependency; under "Open points", that a question about a
defect gets no open point; and under "Drafting from the user's input", how such a question is answered. This case checks
changes against records that exist and writes no record, so the results above stand for the tree.

Tree `dc50203b` changes the Context placeholder of "Template", "Rules", the guarantee of a dependency under "What
belongs in an ADR", and the read before a record is published; this case checks changes against records and a guide that
exist, and writes neither, so the results above stand for that tree.
