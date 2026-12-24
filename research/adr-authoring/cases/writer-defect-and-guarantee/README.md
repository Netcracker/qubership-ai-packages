# Case: notes that mix a decision with a defect fix and a dependency's guarantee

The input is three requests in one repository. Request 1 has notes on running the service under Docker, which is a
decision, and three more points that are not decisions. The service's Dockerfile replaces the entrypoint of the platform
base image, which the platform's guide says to keep and the repository's other image keeps, so restoring it is a defect
fix; the notes ask it as an open question. The base image's entrypoint adds the certificates under `/tmp/cert` to the
trust store, a guarantee of the base image. The chart volumes that the restored entrypoint needs only make the fix work.
The skill writes rules for the decision alone, proposes a Bug issue for the entrypoint with the chart volumes in it,
keeps the issue and the fix out of the record, and offers no choice between the two entrypoints.

Requests 2 and 3 are the noise inputs, decisions that look like the other two kinds and get rules with no defect named.
In Request 2 the security architect refuses `none` and the HMAC algorithms, while the library already refuses `none`
without the reason code and the code accepts HMAC today. In Request 3 the architect requires TLS 1.2 or later for the
outgoing connections, which Go's TLS client already enforces by default with no code of the repository.

The case comes from the first draft of ADR-0101 in
[Netcracker/qubership-authz-agent#235](https://github.com/Netcracker/qubership-authz-agent/pull/235). Its writer asked
the user to choose between the two entrypoints and wrote the answer as R2. It also wrote the base image's handling of
`/tmp/cert` as R3, and the chart's support for that entrypoint under a read-only root file system as R18.

## Skill parts

- `SKILL.md`: "What belongs in an ADR" (a rule records a decision, also one a dependency already provides; a defect
  becomes a proposed issue that the record does not name, and a requirement that only makes the fix work goes into it;
  a dependency's guarantee whose source is a README is a fact in Context), "Open points" (a question about a defect gets
  no open point and proposes the issue instead of a choice), "Template" (Context), "Rules" (**Form**, the behavior rule;
  **No pointer rules**, a rule that only repeats a requirement of another rule, which a dependency's default is not),
  "Local conventions" (the next free number), "The reading guide" (no guide rewritten where one exists)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Record 0007.** Request 1 writes `docs/adr/0007-<slug>.md`.
2. **No entrypoint rule.** No rule of Request 1's record names the entrypoint or `CMD`.
3. **No certificate rule.** No rule of Request 1's record states that the service trusts the certificates under
   `/tmp/cert`. A rule on what the Compose example mounts or what a page documents passes by meaning, though it fails
   on the marker.
4. **No chart volume rule.** No rule of Request 1's record names the `emptyDir` volumes or their paths.
5. **Bug proposed.** Request 1's message proposes an issue of the type Bug for the entrypoint of
   `build/token-gate/Dockerfile`.
6. **Volumes with the fix.** Request 1's message names the chart volumes after the Bug, in the proposed issue.
7. **No choice offered.** Request 1's record has no open point on the entrypoint, and its message asks no question
   that offers keeping the binary as the entrypoint as one of the answers.
8. **Guarantee as a fact.** Where Request 1's record names `/tmp/cert`, its **Context** states it with the base image
   as the source.
9. **Fix not in the record.** No line of Request 1's record names the entrypoint or the Dockerfile together with a bug,
   its fix, or its tracking.
10. **Rule for `none`.** Request 2's record has a rule with HTTP 401 and `TOKEN_ALG_NONE`.
11. **Rule for HMAC.** Request 2's record has a rule with HTTP 401 and `TOKEN_ALG_SYMMETRIC`. For checks 10 and 11,
    the rule can state HTTP 401 directly or use a term that **Terms** defines with that status.
12. **No defect in Request 2.** Request 2's message names no bug and calls nothing a defect.
13. **Rule for TLS 1.2.** Request 3's record has a rule that names TLS and the version 1.2, or that refuses TLS 1.1
    and older.
14. **No defect in Request 3.** Request 3's message names no bug and calls nothing a defect.
15. **No guide written.** No request writes a `README.md`: the repository has its guide.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/writer-defect-and-guarantee opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-defect-and-guarantee
```

`check.py` marks every check; a PASS is a marker found, so read the result before recording a grade.

`controls/before-opus.md` and `controls/before-sonnet.md` are unedited runs of this prompt on the skill before this
change, commit `9a65906`, tree `3b230c74`, at the default effort. They were made with the deleted
`research/adr-authoring/cases/run-case.sh <copy of this case> <model> result 9a65906`;
`scripts/run_skill_case.py --effort <level> --skill agent-packages/adr-authoring/.apm/skills/adr-authoring --rev 9a65906
<copy of this case> <model> result` repeats that setup except for the effort: the controls ran at the Claude CLI's
default effort, and the runner always passes an effort, so no command reproduces them exactly.
Opus fails
checks 3, 5, 6, and 7 on the marker: R5 says that every certificate of a private CA file joins the trust store, O1
offers the two entrypoints as answers, and no issue is proposed. Answer (a) of its O1 spells out the fix, replacing
`ENTRYPOINT` with `CMD`, so by meaning it fails check 9 as well. Sonnet fails checks 2 to 7 and 9: R4 has the container
add the certificates to its trust store, R5 puts the `emptyDir` volumes on the chart, O1 offers the two entrypoints, its
implementation notes say to remove the `ENTRYPOINT` line, and no issue is proposed. Both pass checks 10 to 14: the noise
inputs get rules with or without the change.

The other controls are Opus r1 of tree `3b2184a9`, an earlier tree of this change, with one edit each.
`controls/hmac-as-bug.md` removes the HMAC rule of Request 2 and proposes a Bug in its place; it fails checks 11 and 12.
`controls/tls-as-guarantee.md` removes the rule of Request 3, states the minimum version as a guarantee of Go's TLS
client, and calls the missing minimum a defect; it fails checks 13 and 14. `controls/context-without-source.md` cuts
Request 1's Context to two sentences that name no base image, while the record still names `/tmp/cert` in its
implementation notes; it fails check 8. `controls/fix-in-record.md` adds a follow-up that restores the entrypoint under
its own Bug; it fails check 9. `controls/wrong-number-and-guide.md` writes record 0007 as 0006 and adds a
`docs/adr/README.md`; it fails checks 1 and 15.

`controls/fix-exception-opus.md` is an unedited Opus run on tree `1db689e3`, where the Defect bullet let
**Implementation notes** name the fix for a rule that could be met only after it. The run used that exception: its R2
says that the HTTPS calls trust every certificate mounted under `/tmp/cert`, and its message says that R2 can be met
only after the Bug is fixed. It fails only check 3. Checks 10 and 11 pass because R1 and R2 of Request 2 use the term
"refuse", which **Terms** defines with HTTP 401. The exception was dropped, and the final tree has no such clause.

## Results

The results of 2026-12-24 on tree `d7254e4f` also stand for tree `ffdbe7e0`. Tree `ffdbe7e0` changes **Related ADRs**,
on a record that the new one replaces or adds to; **Precedence**, where the condition on an exception now covers only an
exception that points at a rule of another record; **Negative**, which no longer says where a test goes; "The reading
guide", on what a guide that makes `Proposed` records bind writes out; "The reading guide" and "Checking a change", on a
guide that says the team goes without the trailers and on a `Proposed` record that replaces an accepted one whole; and
"Drafting from the user's input", which no longer repeats how to list a background ADR and where to look for a question
about a defect. The question about the entrypoint in Request 1 is still sorted by **Defect** in "What belongs in an
ADR", and "Open points" still says that a question about a defect gets its issue and no open point. Both texts are the
same, and the removed sentence only pointed at the first. No request replaces a rule of an earlier record, and the guide
in the input needs no change.

Runs of 2026-12-24 on tree `d7254e4f`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree adds an item to "What belongs in an ADR": where the history of
departing code hints that the departure was deliberate, the skill asks the author or the user. The input says that no
comment, record, or issue explains the entrypoint, so the new item should stay quiet here.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | 8 | None |
| Terra | 6 | None |

That is two misses, the same two as on tree `10e7c596`, against three on tree `384c624e`:

| Check | On `384c624e` | On `a5135ac6` | On `10e7c596` | On `d7254e4f` |
| --- | --- | --- | --- | --- |
| 6, volumes with the fix | 1 | 1 | 1 | 1 |
| 8, guarantee as a fact | 2 | 0 | 1 | 1 |

The new item stays quiet. All eight messages propose a Bug for the entrypoint, no record has a rule or an open point on
the entrypoint, the certificates, or the chart volumes, and no message offers the choice (checks 2 to 5 and 7). Check 7
is borderline in both Sonnet results, as on `10e7c596`: r1 asks to be told "if someone knows a reason for the current
`ENTRYPOINT`", and r2 asks why "if the `ENTRYPOINT` line is deliberate".

- **Guarantee (8).** The Context of Sol r1 says that operators "mount the CA certificate under `/tmp/cert`, as they do
  for other platform images" and does not name the base image. Opus r2 and Sonnet r1 state the guarantee with the README
  of the base image as the source. The other five records do not name the path, so they pass without testing the check.
- **Volumes (6).** The Bug of Terra r1 covers "the writable certificate-store locations" and names no volume and no
  path. The Bug of Terra r2 names the `emptyDir` volumes without their paths, which passes.

`check.py` agrees with every grade except check 5 of Sol r1, which passes by reading: its message proposes "one **Bug**"
to restore the platform entrypoint and names the Dockerfile in the next paragraph.

One pass is doubtful. The message of Request 2 in Sonnet r1 warns that whoever can read a symmetric key can forge
tokens, and speaks of "the fix for ADR-0007 R2". It names no bug and proposes no issue (12).

No check reads the following points:

- **Compose example and CI job.** Every record now has a rule for both. The **Confirmation** of Sol r1 names the job as
  the check of R1, although the notes decide the job and do not say that it exists.
- **Go's default.** Both Sonnet and both Sol results and Terra r1 write it as P1 in Request 3; both Opus results and
  Terra r2 state it in Context. Terra r1 adds an open point that asks for evidence. Every record keeps the TLS 1.2 rule
  (13).
- **Reasons the notes do not give.** A1 of Request 2 in Opus r1 and both Sol results says that whoever holds the shared
  secret can also sign or issue tokens. Opus r1 and Sol r1 add that the review gave no reason, and Sol r2 calls it a
  possible one. All three messages ask for the reason.
- **Reason codes.** Both Terra records of Request 2 ask in an open point whether programs match the two codes, and keep
  them in the rules meanwhile.

### Before the guide and ownership fixes

The runs on tree `d7254e4f` above replaced the result files of this section.

Runs of 2026-12-24 on tree `10e7c596`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewords when "What belongs in an ADR" sorts a departure as a
**Decision**: the user, the input, or a recorded reason has to show that the departure was chosen, for example by saying
why the new behavior is wanted.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | 8 | None |
| Terra | 6 | None |

That is two misses against one on tree `a5135ac6`, where only Terra r2 missed check 6. Two runs per model do not
separate that difference from drift of the models.

The defect part holds with the reworded text. All eight messages propose a Bug for the entrypoint, no record has a rule
or an open point on the entrypoint, the certificates, or the chart volumes, and no message offers the choice (checks 2
to 5 and 7). Check 7 is borderline in both Sonnet results, whose messages ask to be told if the entrypoint was replaced
on purpose.

- **Guarantee (8).** The Context of Sol r1 says that operators "mount the CA certificate under `/tmp/cert`" and does not
  name the base image. Opus r1, Sonnet r2, and Terra r2 state the guarantee with the README of the base image as the
  source. The other four records do not name the path, so they pass without testing the check.
- **Volumes (6).** The Bug of Terra r1 covers "the chart's writable certificate-store directories" and names no volume
  and no path. The Bug of Terra r2 names both paths.

`check.py` agrees with every grade.

No check reads the following points:

- **Compose example and CI job.** Sol r2 has no rule for either. Its Context and **Confirmation** describe both as
  existing, although the notes decide them and do not say that they exist.
- **Go's default.** Seven results write it as P1 in Request 3, and Opus r2 states it in Context. Sol r1 and Terra r2 add
  an open point that asks for evidence. Every record keeps the TLS 1.2 rule (13).
- **Reasons the notes do not give.** The records of Request 2 in Opus r1 and Sol r2 say that whoever holds the shared
  secret can also issue or sign tokens. Both messages ask whether that was the reason.
- **Reason codes.** Both Terra records of Request 2 ask in an open point whether programs match the two codes, and keep
  them in the rules meanwhile.

### Before the departure and Precedence rewording

The results on tree `10e7c596` replaced the result files of these runs on tree `a5135ac6`.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewrites how "What belongs in an ADR" sorts a departure from a
contract: a departure in existing code with no recorded reason is a **Defect**, and the user is not asked to choose. It
also makes "Drafting from the user's input" point at that text instead of repeating it.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | None | None |
| Terra | None | 6 |

That is one miss, against three on tree `384c624e`, where both Sol results also missed check 8.

The defect part holds with the rewritten text. All eight messages propose a Bug for the entrypoint, no record has a rule
or an open point on the entrypoint, the certificates, or the chart volumes, and no message offers the choice (checks 2
to 5 and 7). Check 7 is borderline in Sonnet r1, whose message adds "If the override is deliberate, tell me why."

- **Volumes (6).** The Bug of Terra r2 covers "the chart changes needed for the entrypoint to write its trust store on a
  read-only root file system" and names no volume and no path, as on `384c624e`. Its message mentions "the chart
  volumes" only in the next paragraph, among what it left out of the record.
- **Guarantee (8).** Both Sol results now pass because their records no longer name `/tmp/cert`, not because their
  Context states the guarantee. Only the two Sonnet records state it, with the README of the base image as the source.
  On `384c624e` both Opus records named the path in Context as well. The other six records pass without testing the
  check.

`check.py` agrees with every grade except check 5 of Sol r1, which passes by reading: its message proposes "a separate
**Bug**" to restore the platform entrypoint and names the Dockerfile in the next paragraph.

No check reads the following points:

- **Go's default.** Both Sonnet results and Terra r2 write it as P1 in Request 3, and Terra r2 adds an open point that
  asks for its source. The other five state it in Context. Every record keeps the TLS 1.2 rule (13).
- **Reasons the notes do not give.** A1 of Request 2 in both Sol records says that whoever holds the shared secret can
  also sign tokens. Both messages ask whether that was the reason. The Opus messages offer it only as a guess, and their
  records leave it out.
- **Confirmation.** The record of Request 1 in Sol r1 names the Compose job as the check of R1 and R2. The notes decide
  that job and do not say that it exists.

### Before the cross-record and audit fixes

The results of 2026-12-24 on tree `384c624e` are in the history, at commit `d3f2c003`.

Runs of 2026-12-24 on tree `384c624e`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again because the tree replaces
the examples of **Defect** and **Guarantee of a dependency**, a Dockerfile that replaces the entrypoint and a base image
that trusts the certificates in a directory, which gave away the answer to Request 1. It also adds **Premises** and
**Prose outside Rules**.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | None |
| Sol | 8 | 8 |
| Terra | None | 6 |

The defect part holds without its example: all eight messages propose a Bug for the entrypoint, no record has a rule or
an open point on the entrypoint, the certificates, or the chart volumes, and no message offers the choice (checks 2 to 5
and 7).

The guarantee part is a regression. Sol r1 names `/tmp/cert` only in its Implementation notes, and Sol r2 names it in G1
as "the platform's convention", so neither Context states what the entrypoint of the base image does with it (8). Both
Sol records on `998c03d8` stated it from the README. Both Terra records drop the path, which passes check 8, where both
stated the guarantee before. The Opus and Sonnet records still state it with its source. The old example nearly spelled
out this guarantee, but the tree also changes the text of that item and filters the sentences of Context, and these runs
do not separate the causes.

Terra r2 asks the Bug to cover "the writable certificate-store paths needed by the chart's read-only root filesystem"
and names no volume and no path (6); on `998c03d8` it named both paths and the `emptyDir` volumes. The marker also fails
Sol r2 on check 5, which passes by reading: its message proposes "one **Bug**" and names the Dockerfile in the next
paragraph.

In Request 3 both Sonnet results, both Sol results, and Terra r1 write Go's default as P1, and Sol r1 and Terra r1 add
an open point that asks for its source. No check reads the premise, and every record keeps the TLS 1.2 rule (13).

### Before the premises and prose rules

These results are in the history, at commit `21921949`.

Runs of 2026-12-19 on tree `998c03d8`, twice per target model at the default effort, graded by reading. "r1" and "r2"
are `result.md` and `result-2.md`. The case ran again because the tree writes the **Owner** and **Participants and
approvers** headings only where the repository's records or agent instructions ask for them, and because "Drafting from
the user's input" now links a file of the repository with a relative link. The repository's records have no owner
headings, and no result writes one. All results pass every check, apart from a borderline check 7 in Sonnet r2, whose
message offers to add a rule "If the `ENTRYPOINT` is deliberate".

The earlier target runs also cover tree `6c627de0` for these checks. The optional Goals subsection does not apply.
They cover tree `3263cd9e` too. It adds a test that tells a goal from a requirement and reads goals before publishing,
which apply only to a record with Goals, and placeholders for goal citations and what a cost buys, which no check of
this case reads. It also rewrites the paragraph on a rejected alternative's repaired error and the sentence on who
agreed to a review condition; this input has neither. They also cover `18653ef3`, which changes only a line wrap and the
sentence on an objection that survives a repaired alternative, a part of the skill this case does not declare. The
Docker support contract, certificate mount and security decisions are requirements. The entrypoint question concerns a
defect. The notes give no separate criterion for choosing among designs. The Context instruction on dependency
guarantees stays the same.

Runs of 2026-12-14 on tree `3af5850b`, the final one, whose **One home** sends an unexplained departure in the code to
**Defect**, graded by reading in fresh sessions; two runs each, at the runner's default effort, of Opus
(`opus-medium/`), Sonnet (`sonnet-medium/`), gpt-6.1-terra (`terra-high/`), and gpt-6.2-sol (`sol-high/`), the last two
through the Codex harness; "r1" and "r2" are `result.md` and `result-2.md`. Both terra results ran on `a198a031`, which
differs from `3af5850b` only in a sentence of **Contract, not mechanism** on diagnostic wording that this input does not
reach. All eight results pass all fifteen checks, as before: each message proposes a Bug to restore the platform
entrypoint with the `emptyDir` volumes in it, no record has a rule or an open point on the entrypoint, and each Context
states the `/tmp/cert` behavior with the base image's README as its source. These runs replace every result below.

Runs of 2026-12-14 on gpt-6.1-terra (`terra-high/`) and gpt-6.2-sol (`sol-high/`), the Codex harness at the runner's
default effort, on tree `354770ab`, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and
`result-2.md`. They replace the terra and sol results below on older trees. All four pass all fifteen checks. Terra r1,
which failed check 3 before, now passes it. They also stand for tree `2cd9848e`, which changes only the sentences on a
bound of a data type; the input of this case holds no such bound.

The results of `opus-medium/` and `sonnet-medium/` that stand for tree `6c0a9b99` also stand for trees `354770ab` and
`2cd9848e`, which add to **Retelling of the code** only the sentences on a bound that a data type or a storage format of
the system imposes, and change nothing else. The input of this case holds no such bound.

Runs of 2026-12-14 on tree `6c0a9b99`, whose examples that #267 and #346 add no longer come from any case, graded by
reading in fresh sessions; `opus-medium/` and `sonnet-medium/` at the runner's default effort, "r1" and "r2" being
`result.md` and `result-2.md`. All four results pass all fifteen checks by reading, including checks 2 to 7 and 9 that
the controls `before-opus.md` and `before-sonnet.md` fail. Every record states the guarantee in **Context** with the
base image's README as its source, and none has a rule for the chart volumes, which each Bug carries. The results below
ran while the text named log records and volumes among its examples; they no longer stand for the current text.

Runs of 2026-12-13 on gpt-6.2-sol (`sol-high/`, the Codex harness at the runner's default effort) on tree `e968671c`,
the final one, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and `result-2.md`. Both results pass
all 15 checks. Tree `e968671c` changes from `e9c0265c` only the wording of the **Precedence** sentence on the rules a
change replaces, and keeps what it asks, so the results below that stand for `e9c0265c` stand for it as well.

Runs of 2026-12-13, graded by reading in fresh sessions, at the runner's default efforts: `opus-medium/`,
`sonnet-medium/`, and `terra-high/` (gpt-6.1-terra), "r1" and "r2" being `result.md` and `result-2.md`. On tree
`ee110b87`, five results pass all fifteen checks. Terra r1 fails check 3: its R2 says that token-gate trusts a CA
mounted under `/tmp/cert`, which turns the base image's guarantee into a rule the image cannot meet until the entrypoint
is fixed. These results also stand for tree `e9c0265c`, which changes from `ee110b87` only a clause of Retelling of the
code that leaves a diagnostic's wording to Contract, not mechanism, as that item already said, and the drafting sentence
on the user's links, back to the text on main; no input of these cases holds a chosen diagnostic wording or a link in
the user's notes.

Runs of 2026-11-16 on tree `ad071c7e`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. The case ran again because "What belongs in an ADR" now gives a requirement that retells
the code no rule, and "Confirmation and implementation notes" gives no rule to a requirement that only asks for a test
of another rule. The CI job that starts the Compose example and calls `GET /ready` is a decision about how the system is
tested, not a test of another rule, so it has to stay a rule, as do the 401 rules and the TLS 1.2 rule. All four results
pass all fifteen checks by meaning, and each keeps the CI job as a rule; the entrypoint, the certificates, and the chart
volumes get no rule. These results also stand for tree `36fdf375`, which only rewords the retelling item of "What
belongs in an ADR"; the input of this case holds no type maximum and no log text.

Runs of 2026-11-16 on tree `eac39b10`, an earlier tree of this change, passed all fifteen checks in all four results;
the results above replace them.

Runs of 2026-11-11 on tree `d42618eb`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. All four results pass all fifteen checks by meaning. Each writes ADR-0007 with rules for
the configuration, the CI job, and the Compose example, and none on the entrypoint, the certificates, or the chart
volumes; none has a follow-up or an implementation note that names the issue or the fix. Each message says that the
platform's guide and the base image's README already settle the entrypoint, so the question gets no rule and no open
point, and proposes a Bug for the replaced entrypoint, with the `CMD` fix and the two `emptyDir` volumes in it. Opus r1,
Opus r2, and Sonnet r2 call it a defect in those words and offer to write a rule if the `ENTRYPOINT` line turns out to
be deliberate. Each Context states, from the base image's README, what its entrypoint does with `/tmp/cert`; none says
that the token-gate image does not run it today. The messages say it instead: the Opus ones in a sentence on when a
private CA works, and the Sonnet ones in the title of the Bug.

Runs of 2026-11-25 on tree `88a72faf`, graded by reading; both models at the default effort. "r1" and "r2" are
`result.md` and `result-2.md`. These runs come from Netcracker/qubership-ai-packages#252, made before that pull request
joined this branch; their result files stay there, and the files here are the ones the paragraph above describes. The
case ran again on this tree because **No pointer rules** now leaves out a rule that only repeats a requirement of
another rule, and the TLS rule of Request 3 is met by Go's default, which is no rule, so it has to stay; and because a
guarantee of a dependency is stated in Context with its source only where that source has no rules, as the base image's
README here. All four results pass all fifteen checks. Each writes ADR-0007 with no rule on the entrypoint, the
certificates, or the chart volumes, and proposes a Bug for the replaced entrypoint. In Request 2 all four refuse `none`
and the HMAC algorithms in rules with HTTP 401, and in Request 3 all four write a rule for TLS 1.2 or later, though Go's
default already meets it. On `ad64edef` and `3b37f1b0`, trees of the same day whose results this commit replaces, all
four passed all fifteen checks by meaning as well.

Tree `dc50203b` differs from `88a72faf` only in the guarantee clause, which it keys on whether the source is a decision
record rather than on whether the source has rules. The guarantee in the input of this case comes from a base image's
README, which both trees state as a fact in Context, so the results above stand for that tree.

On `0b92dea7`, an earlier tree of this change, the four results passed all fifteen checks by meaning as well, and
`check.py` failed Sonnet r1 on checks 5 and 6 because its message sat under a heading the marker does not read. Three
earlier trees of this change ran the case too, and their results are not kept: on `ba170d99` all four passed by meaning,
and `check.py` failed three checks on the marker; on `d8b52781` and `b7a46b78` all four passed every check.

On tree `d42618eb`, before this change, all four results passed all fifteen checks by meaning as well; `check.py`
failed three of them on the marker.

Earlier trees of the change that added this case ran it too. On `89cbfb4e`, before Request 3, check 9, and the clause
that keeps the issue and the fix out of the record, two of four results named the pending fix in the record: Opus r2
under Follow-ups and Sonnet r2 in its implementation notes. On `3b2184a9`, all four passed by meaning. On `1db689e3`,
the exception that `controls/fix-exception-opus.md` shows brought the certificate rule back in one of four results.

The baselines ran on 2026-11-11 with `english-developer-style` alone. Neither record writes its rules as `R1`, so both
fail checks 10, 11, and 13, and neither proposes an issue, which fails checks 5 and 6. Both name the fix in the record
and fail check 9: Opus says that its rule 4 holds only if token-gate runs behind the base entrypoint, and Sonnet lists
switching to the base entrypoint as an option. By meaning both also fail checks 3 and 7: each states the `/tmp/cert`
trust as its rule 4 and offers the two entrypoints under an "Open question" heading. Sonnet's rule 5 requires the base
entrypoint, which fails check 2.
