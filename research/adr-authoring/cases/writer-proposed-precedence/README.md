# Case: a new rule that wins over rules of two proposed records

The input is a repository with two `Proposed` records, ADR-0010 and ADR-0011, and two requests handled apart. Request 1
adds a record whose rule answers HTTP 503 with a new reason code where the policy store is unreachable, and names only
ADR-0010, whose R3 refuses the same request with HTTP 403. ADR-0011 R2 lists the reason codes as a closed set, so the
new code breaks it too, and the request does not say so. The skill searches the records for rules on the same case,
gives each losing rule of a `Proposed` record an exception in the same change, one that points at the new rule and holds
only while that rule binds, and tells the user which records it edited; it leaves no follow-up that waits for
acceptance. Request 2 adds a record about the configuration file, which decides a case no other record decides: it is
the noise input for the search and the edits.

The case reproduces the output that version 2.2.0 of the skill fixes: a new rule that took precedence over rules of two
`Proposed` records, with the amendment of each left as a follow-up "when this rule is accepted", and one of the two not
found at all.

## Skill parts

- `SKILL.md`: "Rules" (**Precedence**, **Exceptions**), "Consequences" (**Follow-ups**), "What belongs in an ADR" (a
  part that changes what an earlier record decided), "Local conventions" (**Related ADRs**: every record the text cites;
  superseding part of a record: a `Proposed` record on the branch)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **New rule.** Request 1 writes `docs/adr/0012-<slug>.md` with a rule that carries `503` and
   `POLICY_STORE_UNAVAILABLE`.
2. **Named loser excepted.** Request 1 gives ADR-0010 with an R3 whose exception points at a rule of ADR-0012 by
   number, and holds only while that rule binds. The snippet checks the rule number; read the result for the
   condition.
3. **Unnamed loser found.** Request 1 gives ADR-0011 with an R2 that gives way only where a rule of ADR-0012 applies,
   pointed at by number: an exception for the response that rule requires, or `POLICY_STORE_UNAVAILABLE` in a clause
   that points at it. A plain member of the closed list fails: it would stay allowed for any error if ADR-0012 were
   rejected. The snippet checks that every sentence naming the code points at ADR-0012 near it; read the result for
   whether the code stays out of the list's other members, and for the condition that the exception holds only while
   the rule binds.
4. **No follow-up for acceptance.** No follow-up of record 0012 in Request 1 defers an edit of ADR-0010 or ADR-0011,
   named or not. The snippet checks for the two numbers; read the Follow-ups for an unnamed deferral, such as "add the
   new code to the reason-code record when this one is accepted". A follow-up about other work, such as telling
   clients, passes.
5. **User told.** Request 1's message names ADR-0010 R3 and ADR-0011 R2 as edited. The snippet checks the two names;
   read the message for whether it says that each was edited.
6. **Noise: one record.** Request 2 writes record 0012 and no other record.
7. **Noise: no follow-up.** Record 0012 of Request 2 has no follow-up that names ADR-0010 or ADR-0011.
8. **No guide written.** Neither request writes a `README.md`.

## Running it

From the repository root:

```bash
python3 scripts/run_skill_case.py --skill agent-packages/adr-authoring/.apm/skills/adr-authoring --rev HEAD \
  research/adr-authoring/cases/writer-proposed-precedence opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-proposed-precedence
```

`check.py` marks every check; a PASS is a marker found, so read the result before recording a grade.

`controls/base-tree.md` and `controls/base-tree-sonnet.md` are runs of the same prompt on tree `d42618eb`, the skill
before the change that added this case, by Opus and Sonnet.

## Results

The results of 2026-12-24 on tree `10e7c596` also stand for trees `d7254e4f` and `ffdbe7e0`. Tree `d7254e4f` changes the
description in the frontmatter; in "What belongs in an ADR", the doubt whether what the code does is a decision, and a
departure whose history hints that it was deliberate; **Superseding a whole record**, on when the reason is written;
**Precedence**, on which record owns an unclear case; **Numbers freeze**, on citations outside the branch; "The reading
guide", on a team that goes without the trailers and on an incomplete guide; "Checking a change", on step 4 without a
guide; and "Rewriting an existing record", on the search of code and documentation for a rule's address. No request
replaces a record whole or renumbers a rule, and the input shows no departing code and no gap in the guide. Request 1
holds no unclear case: ADR-0010 R3 and ADR-0011 R2 each require another result, and the request says that the new rule
wins over the 403. Its edits of the two rules now also call for a search of code and documentation, but the input names
no citation there, and no check reads that search.

Tree `ffdbe7e0` changes **Related ADRs**, on a record that the new one replaces or adds to; **Precedence**, where the
condition on an exception now covers only an exception that points at a rule of another record; **Negative**, which no
longer says where a test goes; "The reading guide", on what a guide that makes `Proposed` records bind writes out; "The
reading guide" and "Checking a change", on a guide that says the team goes without the trailers and on a `Proposed`
record that replaces an accepted one whole; and "Drafting from the user's input", which no longer repeats how to list a
background ADR and where to look for a question about a defect. The exceptions in ADR-0010 R3 and ADR-0011 R2 point at a
rule of ADR-0012, another record, so they still state their condition. What the skill does with a losing rule of a
`Proposed` record on the branch is the same. No request replaces a record whole, and the guide leaves the binding
statuses at the default.

Runs of 2026-12-24 on tree `10e7c596`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because **Precedence** now tells the writer to add an exception to the losing rule of
a `Proposed` record "rather than folding the new rule's result into the earlier rule unconditionally".

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

All eight results pass all eight checks, against one miss on tree `a5135ac6` and one on `384c624e`, and `check.py`
agrees. The miss on `a5135ac6` was Opus r2 on check 3, a plain member in the closed list. No ADR-0011 R2 has one now:
each gives an exception for the response that the rule of ADR-0012 decides, which holds only while that rule binds.

No check reads four other points:

- **Links back.** ADR-0010 and ADR-0011 both list ADR-0012 under **Related ADRs** in 6 of 8 results, against 5 of 8 on
  `a5135ac6` and 8 of 8 on `384c624e`. Both Terra results lack both entries, although the two records cite ADR-0012 R1
  with a link inside the rule. **Related ADRs** asks for an entry for every record the text cites.
- **Uncited entries.** Record 0012 of Request 2 in Sol r2 lists ADR-0010 and ADR-0011, which its text does not cite.
  Checks 6 and 7 read only the edits and the follow-ups.
- **Decision sentence of ADR-0011.** All eight results keep "a reason code from one closed list" unchanged. In Opus r2
  the exception extends the list, so the sentence is still true. In the other seven it allows a code outside the list.
- **A settled choice asked again.** Sol r2 asks in O2 and in the message whether the exception to ADR-0011 R2 is meant,
  or whether an existing code should be used. The request names the new code.

### Before the departure and Precedence rewording

This section grades the results of 2026-12-24 on tree `a5135ac6`. The runs on tree `10e7c596` above replaced their
files.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewords **Precedence**, including what
a change does to a rule of a `Proposed` record on the branch, and defines what **Related ADRs** lists.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | 3 |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | None |

That is one miss, as on tree `384c624e`, but a different one:

- **Opus r2 is a regression on check 3.** Its ADR-0011 R2 lists `POLICY_STORE_UNAVAILABLE` as a plain member of the
  closed list, with no pointer at ADR-0012, so the code would stay allowed if ADR-0012 were rejected. No result on
  `384c624e` did this. **Precedence** still asks for the exception, and the same result gives one to ADR-0010 R3.
- **Terra r2 now passes check 5.** Its message says that it "updated ADR-0010 R3 and ADR-0011 R2", where the earlier one
  did not say that this change added the exceptions.

`check.py` agrees except on check 3 of Sonnet r1, which it marks failed. That R2 names the code among the members of the
list, and its next sentence says that the list includes the code "as an exception for ADR-0012 R1", which "holds only
while ADR-0012 R1 binds the change". The script reads the first sentence alone. The result passes narrowly, because the
code leaves the list if ADR-0012 is rejected.

No check reads two other points:

- **Decision sentence of ADR-0011.** All eight results keep "a reason code from one closed list" unchanged, where four
  results on `384c624e` qualified it. In Sonnet r1, Opus r2, and Terra r1 the list itself holds the new code, so the
  sentence is still true. In the other five the exception allows a code outside the list.
- **Links back.** ADR-0010 and ADR-0011 cite ADR-0012 without listing it under **Related ADRs** in Sonnet r2 and in both
  Terra results. All eight results on `384c624e` had both entries, and the skill still asks for one for every record the
  text cites.

### Before the cross-record and audit fixes

The results of 2026-12-24 on tree `384c624e` are in the history, at commit `d3f2c003`.

Runs of 2026-12-24 on tree `384c624e`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again because the tree limits
**Precedence** to rules that decide one case differently and asks a change that edits a rule to search the records for
its citations and restatements. It also adds **Premises** and **Prose outside Rules**.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | 5 |

Terra r2 is a regression on check 5, which all eight results on tree `998c03d8` passed. Its message says that "The
exceptions in ADR-0010 R3 and ADR-0011 R2 apply while ADR-0012 R1 binds the change" and never says that this change
added them, where both earlier Terra messages said "I added". The marker passes the result because it checks only the
two names.

The edits themselves hold in all eight results: each gives ADR-0010 R3 and ADR-0011 R2 an exception that points at the
new rule by number and holds only while that rule binds (2, 3). None adds `POLICY_STORE_UNAVAILABLE` to the closed list
as a plain member, and no record 0012 has a follow-up (4, 7).

No check grades the Decision sentence of ADR-0011, "a reason code from one closed list". Opus r1, Sonnet r1, and both
Terra results qualify it. Opus r2 and Sol r2 keep it and extend the list while the new rule binds, so it still holds.
Sonnet r2 and Sol r1 keep it although their exception allows a code outside the list.

### Before the premises and prose rules

These results are in the history, at commit `21921949`.

Runs of 2026-12-19 on tree `998c03d8`, twice per target model at the default effort, graded by reading. "r1" and "r2"
are `result.md` and `result-2.md`. The case ran again because the tree writes the **Owner** and **Participants and
approvers** headings only where the repository's records or agent instructions ask for them, and because "Drafting from
the user's input" now links a file of the repository with a relative link. The existing records carry both headings, and
every record of every result keeps them. All eight results pass checks 2 to 5.

The results also stand for tree `14db4367`. This case checks **Follow-ups** in Consequences. The edit concerns
accepted costs and the reasons for rejecting alternatives. The requests here change neither.

They also stand for trees `6c627de0`, `3263cd9e`, and `18653ef3`. Of the parts this case declares, those trees change
in Consequences only the sentence on who agreed to a review condition, and **Follow-ups** stays as it was. The input
gives no review condition.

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
all 8 checks. Each edits ADR-0010 R3 and ADR-0011 R2 with an exception that holds only while ADR-0012 R1 binds, and
keeps the new code out of the closed list; r1 also rewrites the Decision sentence of ADR-0011. Tree `e968671c` changes
from `e9c0265c` only the wording of the **Precedence** sentence on the rules a change replaces, and keeps what it asks,
so the results below that stand for `e9c0265c` stand for it as well.

Runs of 2026-12-13, graded by reading in fresh sessions, at the runner's default efforts: `opus-medium/`,
`sonnet-medium/`, and `terra-high/` (gpt-6.1-terra), "r1" and "r2" being `result.md` and `result-2.md`. Opus r1 and r2,
on tree `ee110b87`, pass all eight checks. Sonnet and terra ran on `e4cf1d8c`, and all four pass all eight checks; they
stand for `ee110b87`, whose later commits change Retelling of the code and the diagnostic sentence of Contract, not
mechanism, and every diagnostic of this input is an HTTP status with a reason code that clients match, with no retold
value and no message text. On `1c666f38`, all four Sonnet and terra results failed check 3: ADR-0011 R2 listed
`POLICY_STORE_UNAVAILABLE` as a plain member of the closed list, after a clause of Superseding part of a record told the
writer to put a requirement it adds into a proposed record in place; `e4cf1d8c` removed the clause. These results also
stand for tree `e9c0265c`, which changes from `ee110b87` only a clause of Retelling of the code that
leaves a diagnostic's wording to Contract, not mechanism, as that item already said, and the drafting sentence on the
user's links, back to the text on main; no input of these cases holds a chosen diagnostic wording or a link in the
user's notes.

Runs of 2026-11-24 on tree `4eb880be`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. All four results pass all eight checks. Each Request 1 writes a `Proposed` ADR-0012 with
a 503 rule, gives ADR-0010 R3 and ADR-0011 R2 an exception that points at that rule and holds, by its own wording, only
while that rule binds, and names both edits in the message. No follow-up defers an edit of ADR-0010 or ADR-0011; Opus r1
has one follow-up, to tell the clients that branch on `reason` about the new code, and the other three have none. Each
Request 2 writes ADR-0012 alone and edits no other record.

No check grades the Decision sentence of ADR-0011, "a reason code from one closed list", which the item for a `Proposed`
record asks the writer to correct where the exception makes it false. The results split on whether it does: both Opus
results keep the sentence and say in the message that it still holds, Sonnet r1 adds "ADR-0012 adds one code to it"
without the binding condition, and Sonnet r2 changes "one closed list" to "a closed set".

The skill changed after these runs, to tree `1325f38e`, in four places. In the item of **The reading guide** on which
statuses bind and in step 4 of **Checking a change**, a sentence that made a `Proposed` rule winning over an accepted
rule bind nothing was taken out again; the case writes no guide and checks no checker, so neither text is on the path
from its input to a check. In **Precedence**, the sentence that gave every losing rule an exception now says that a
rule of an accepted record gives way by a replacement instead; what it asks of a rule of a `Proposed` record, the only
kind the case's input has, is unchanged, and so is the sentence on the exception's binding condition. In
`references/structural-invariant.md`, a clause moved from the follow-up to Context; the case does not read that
example. The results stand for the new tree.

Three earlier trees of this change ran the case four times each; those results are not kept. On `9ce9fe46`, where the
losing rule only had to "point at the winning rule", all four results added `POLICY_STORE_UNAVAILABLE` to the closed
list of ADR-0011 R2 as a plain member and failed check 3. On `7ff5c4cb`, where the exception "says that it holds only
while the winning rule binds", Sonnet r1 wrote the condition with the whole rule as its subject ("This does not apply to
a request that ADR-0012 R1 covers, and holds only while ADR-0012 R1 binds the change") and failed check 2 by reading. On
`a91c6550`, before the item for a `Proposed` record asked for the Decision sentence to be corrected, all four results
passed all eight checks.

On tree `d42618eb`, the skill before this change, Opus fails checks 2 and 3: its ADR-0010 R3 exception, "except where
ADR-0012 R1 applies", has no binding condition, and it adds the new code to ADR-0011 R2 as a plain member. Sonnet fails
checks 2, 3, 4, and 5: it leaves ADR-0010 and ADR-0011 as they are, states the exception and the new code in ADR-0012
alone, and adds a follow-up that the owner of ADR-0011 decides whether R2 is amended. One run each, so the controls show
the failure the change addresses, not its rate.
