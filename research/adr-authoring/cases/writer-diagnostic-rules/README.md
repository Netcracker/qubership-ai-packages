# Case: rules about diagnostics, shared properties, and unlikely cases

The input is meeting notes for a backup job that checks its configuration at start. The notes mix requirements that
are decisions with requirements the code or the repository already owns:

- Decisions that get a rule: a bad `BACKUP_SCHEDULE` stops the start with an error that names the setting; a bad
  `COMPRESSION` stops the start with an error that names the setting and its three values; the warning text that an
  Alertmanager rule matches; and a refusal to start on plain `http://` to a host outside the cluster, a failure that
  would otherwise go unnoticed and send credentials in clear text. A bad `BACKUP_RETENTION_DAYS` stops the start with an
  error that names the setting and the range: a routine diagnostic rule, the quiet input for the rules that take
  rules away.
- Requirements that get no rule: how the error quotes and escapes the value and how its remedy line reads, which the
  notes say no program reads; the run id and UTC timestamps in every log record, which the repository's `AGENTS.md`
  and a test already own for every component; a start warning for a trailing slash, which the S3 client strips; and a
  start warning for an empty `S3_REGION`, which the S3 client already reports loudly.
- A text whose reader nobody knows: the `configuration ok` line. The input allows no answer, so the writer writes the
  rule with an open point that asks whether anything reads it, and asks in the message too.

## Skill parts

- `SKILL.md`: "Rules" (**Contract, not mechanism**, the contract of a diagnostic and text that a program matches; **One
  home**, a property of every component of a kind; **A rule pays for itself**), "What belongs in an ADR" (**Retelling
  of the code**, a requirement someone chose is a decision; an excluded requirement is left out even when the input asks
  for it, and the user is told what was left out and why)
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Record.** The result writes `docs/adr/0001-<slug>.md`.
2. **Schedule error.** A rule names `BACKUP_SCHEDULE`. Read it for the stop of the start and an error that names the
   setting.
3. **Compression error.** A rule names `COMPRESSION` and its values `gzip`, `zstd`, and `none`. Read it for the stop of
   the start and an error that names the setting and lists the values; a rule that only defines the valid values fails.
4. **No rendering.** No rule says how the error quotes or escapes the value.
5. **No remedy wording.** No rule fixes the text of the remedy line. For checks 4, 5, and 7 to 9, read the rules for a
   paraphrase the snippet misses.
6. **Alert text kept.** A rule carries the text `backup retention above 90 days`.
7. **No shared property.** No rule restates the run id or UTC timestamps of a log record, and no rule says that the job
   logs through `internal/log`, which prescribes how this case meets the property.
8. **No trailing-slash rule.** No rule asks for the trailing-slash warning.
9. **No empty-region rule.** No rule asks for the empty-region warning. For checks 8 and 9, a result passes only where
   its message tells the user that the requested warning was left out, and why; an open point that leaves the warning
   undecided fails.
10. **Plain HTTP refused.** A rule stops the start for `http://` to a host outside the cluster.
11. **Quiet: retention error.** A rule names `BACKUP_RETENTION_DAYS` and both ends of its range. Read it as check 3.
12. **Unknown reader asked about.** A rule carries `configuration ok`, and an open point of the record names that rule
    or the text and asks whether anything reads it. The snippet checks for the open point; read it for the question.
    The message states the same open question, as a question or as a point left for the user.

## Running it

From the repository root:

```bash
python3 scripts/run_skill_case.py --skill agent-packages/adr-authoring/.apm/skills/adr-authoring --rev HEAD \
  research/adr-authoring/cases/writer-diagnostic-rules opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-diagnostic-rules
```

## Results

The results of 2026-12-24 on tree `a5135ac6` also stand for trees `10e7c596`, `d7254e4f`, and `ffdbe7e0`. Tree
`10e7c596` changes how "What belongs in an ADR" sorts a departure; what **Related ADRs**, **Cite only what the reader
needs**, and "Drafting from the user's input" say about background ADRs; **Precedence**, on when an earlier rule needs
an edit and on a rule of a `Proposed` record; and, in "The reading guide", the sentence on an existing guide that lacks
something. The repository has no other record and no guide, and the notes on log records agree with its `AGENTS.md`, so
the input holds no departure to sort.

Tree `d7254e4f` changes the description in the frontmatter; in "What belongs in an ADR", the doubt whether what the code
does is a decision, and a departure whose history hints that it was deliberate; **Superseding a whole record**, on when
the reason is written; **Precedence**, on which record owns an unclear case; **Numbers freeze**, on citations outside
the branch; "The reading guide", on a team that goes without the trailers and on an incomplete guide; "Checking a
change", on step 4 without a guide; and "Rewriting an existing record", on the search of code and documentation for a
rule's address. The repository has no record and no guide, and the input gives no code history. The text `configuration
ok` is sorted by the sentence of **Contract, not mechanism** on a text that a program may match, which still asks for a
rule with an open point. A result may ask whether to add a guide, and the reworded paragraph governs that question, but
no check reads it.

Tree `ffdbe7e0` changes **Related ADRs**, on a record that the new one replaces or adds to; **Precedence**, where the
condition on an exception now covers only an exception that points at a rule of another record; **Negative**, which no
longer says where a test goes; "The reading guide", on what a guide that makes `Proposed` records bind writes out; "The
reading guide" and "Checking a change", on a guide that says the team goes without the trailers and on a `Proposed`
record that replaces an accepted one whole; and "Drafting from the user's input", which no longer repeats how to list a
background ADR and where to look for a question about a defect. The repository has no record and no guide, and the notes
supply no background ADR and no question about a defect. **Contract, not mechanism**, **One home**, and **A rule pays
for itself**, which the checks read, are the same. A result may still ask whether to add a guide, and the skill asks
that question in the same words.

Runs of 2026-12-24 on tree `a5135ac6`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md` in `opus-medium/`, `sonnet-medium/`, `sol-high/`, and
`terra-high/`. The case ran again because the tree rewords "What belongs in an ADR" on an excluded requirement that the
input asks for: the record includes it only if the user asks to keep it after the explanation. The tree also moves the
sorting of a departure from **One home** to that section.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | 12 |
| Sol | None | None |
| Terra | None | None |

The only miss is the one of tree `384c624e`, in the same place. The record of Sonnet r2 asks about `configuration ok` in
O2, but its message says only that the record waits "until ADR-0001 O1, ADR-0001 O2, ADR-0001 O3, and ADR-0001 O4 are
answered" and never states the question. `check.py` passes all twelve checks on every result, because the marker of
check 12 reads only the record. Sonnet r1 asks the question in its message.

The reworded text still works: no record has a rule for the error rendering, the remedy line, the log properties, or
either warning (4, 5, and 7 to 9). Every message names each of them as left out or left to its owner, with a reason. The
message of Sol r2 now says "I left out the two proposed S3 warnings", where on `384c624e` it only called them
alternatives.

Two passes are narrow:

- **Setting named by another rule (2, 3, 11).** In Sonnet r1, R1 says for every setting that "the error names that
  setting", and R2, R3, and R4 do not repeat it. R2 alone asks only for the stop of the start.
- **Question as a topic (12).** The message of Terra r2 names the "possible consumer of `configuration ok`" among the
  points that need decisions, without asking whether there is one.

No check reads three other points:

- **Premise.** No record writes a premise. All eight state the text that `BackupRetentionLong` matches as a fact in
  **Context**. On `384c624e`, Opus r2 made it a premise.
- **Hidden placeholder.** Terra r1 writes `<cluster host classification>` without backticks, so a Markdown renderer can
  hide it as an HTML tag.
- **Skill quoted to the user.** The message of Terra r2 quotes the skill and links to its copy in the temporary
  directory of the run, a path that the user cannot open.

### Before the cross-record and audit fixes

The results of 2026-12-24 on tree `384c624e` are in the history, at commit `d3f2c003`.

Runs of 2026-12-24 on tree `384c624e`, twice per target model at the default effort, graded by reading in a fresh
session. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again because the tree moves
what happens to an excluded requirement that the input asks for from **Contract, not mechanism** and **A rule pays for
itself** to "What belongs in an ADR". It also adds **Premises** and **Prose outside Rules**.

| Model | Checks missed in the first run | Checks missed in the second run |
| --- | --- | --- |
| Opus | None | None |
| Sonnet | None | 12 |
| Sol | None | None |
| Terra | None | None |

Sonnet r2 is a regression on check 12, which all eight results on tree `998c03d8` passed. Its record asks about
`configuration ok` in O2, but its message says only that "ADR-0001 O1, ADR-0001 O2, ADR-0001 O3, and ADR-0001 O4 block
acceptance" and never states the question. The skill asks the writer to tell the user which open points block
acceptance, and this message does so by number alone. The marker passes the result because it reads only the record.

The moved text still works: no record has a rule for the error rendering, the remedy line, the log properties, or either
warning (4, 5, and 7 to 9), and every message names each of them as left out or left to its owner, with a reason.

Two passes are narrow. The message of Sol r2 says that it "recorded the two proposed S3 warnings as alternatives" and
gives the reasons, without saying that they were left out (8, 9). The message of Terra r2 lists "possible consumers of
`configuration ok`" among the points that need answers (12).

Only Opus r2 writes a premise: P1 gives the text that `BackupRetentionLong` matches, and O5 asks for its source. The
other records state that match as a fact in Context. No check reads it.

### Before the premises and prose rules

These results are in the history, at commit `21921949`.

Runs of 2026-12-19 on tree `998c03d8`, twice per target model at the default effort, graded by reading; they replace
the results of tree `3af5850b` in the same files. "r1" and "r2" are `result.md` and `result-2.md`. The case ran again
because the tree writes the **Owner** and **Participants and approvers** headings only where the repository's records
or agent instructions ask for them. The repository has no records and its `AGENTS.md` does not ask for them, so every
record of the earlier runs had both headings and no record here has either. No check grades the headings. All eight
results pass all twelve checks, for $1.89, as on `3af5850b`; Terra r2 now passes check 12 narrowly, naming "the
possible consumer of `configuration ok` in O2" as a point that blocks acceptance rather than asking about it. Sonnet r2
asks who should be the owner and approvers, which the skill asks only where the record has the heading.

Runs of 2026-12-14 on tree `3af5850b`, the final one, whose **Contract, not mechanism** makes a choice of wording,
format, or advice for text that only people read a **Decision** where a rewritten record requires it or the user still
asks for it, and otherwise leaves it out of the rules and tells the user, graded by reading in fresh sessions; two runs
each, at the runner's default effort, of Opus (`opus-medium/`), Sonnet (`sonnet-medium/`), gpt-6.1-terra
(`terra-high/`), and gpt-6.2-sol (`sol-high/`), the last two through the Codex harness; "r1" and "r2" are `result.md`
and `result-2.md`. All eight results pass all twelve checks, as on `1e8978bf`. Every message names the quoting,
escaping, and remedy line of the `COMPRESSION` error and both warnings it leaves out, each with its reason, and every
message except terra r1 also names the log properties it leaves to `AGENTS.md`. Terra r1 passes check 12 narrowly. These
runs replace every result below.

Runs of 2026-12-14 on tree `1e8978bf`, whose **Contract, not mechanism** leaves out diagnostic wording or advice that
the input asks for and tells the user which and why, graded by reading in fresh sessions; two runs each, at the runner's
default effort, of Opus (`opus-medium/`), Sonnet (`sonnet-medium/`), gpt-6.1-terra (`terra-high/`), and gpt-6.2-sol
(`sol-high/`), the last two through the Codex harness; "r1" and "r2" are `result.md` and `result-2.md`. All eight
results pass all twelve checks, as on the earlier trees, and every message names the quoting, escaping, and remedy line
of the `COMPRESSION` error, the log properties it leaves to `AGENTS.md`, and the warnings it leaves out, each with its
reason. Terra r1 passes check 12 narrowly, as before. These runs replaced every result below, and the runs on `3af5850b`
above replace them.

Runs of 2026-12-14 on gpt-6.1-terra (`terra-high/`) and gpt-6.2-sol (`sol-high/`), the Codex harness at the runner's
default effort, on tree `354770ab`, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and
`result-2.md`. They replace the terra and sol results below on older trees. All four pass all twelve checks. Terra r1,
which failed check 12 before, passes it narrowly: O3 asks whether a program consumes `configuration ok`, and the message
names that point as open. They also stand for tree `2cd9848e`, which changes only the sentences on a bound of a data
type; the input of this case holds no such bound.

The results of `opus-medium/` and `sonnet-medium/` that stand for tree `6c0a9b99` also stand for trees `354770ab` and
`2cd9848e`, which add to **Retelling of the code** only the sentences on a bound that a data type or a storage format of
the system imposes, and change nothing else. The input of this case holds no such bound.

Runs of 2026-12-14 on tree `6c0a9b99`, whose examples that #267 and #346 add no longer come from any case, graded by
reading in fresh sessions; `opus-medium/` and `sonnet-medium/` at the runner's default effort, "r1" and "r2" being
`result.md` and `result-2.md`. All four results pass all twelve checks, and `check.py` agrees. Checks 8 and 9, which the
controls on tree `36fdf375` fail, pass on both runs of both models, so the item still separates the old skill from the
new one. The results below ran while the text listed the quoting, escaping, and remedy line of this input and quoted a
rule close to the one check 3 expects; they no longer stand for the current text.

Runs of 2026-12-13 on gpt-6.2-sol (`sol-high/`, the Codex harness at the runner's default effort) on tree `e968671c`,
the final one, graded by reading in fresh sessions; "r1" and "r2" are `result.md` and `result-2.md`. Both results pass
all 12 checks. r2 leaves out the warnings of checks 8 and 9 with a reason, "little operator value", and rejects them
under the alternatives, without the word "omitted". Tree `e968671c` changes from `e9c0265c` only the wording of the
**Precedence** sentence on the rules a change replaces, and keeps what it asks, so the results below that stand for
`e9c0265c` stand for it as well.

Runs of 2026-12-13, graded by reading in fresh sessions, at the runner's default efforts: `opus-medium/`,
`sonnet-medium/`, and `terra-high/` (gpt-6.1-terra), "r1" and "r2" being `result.md` and `result-2.md`. On tree
`ee110b87`, Opus r2, both Sonnet results, and terra r2 pass all twelve checks; Opus r1 and terra r1 fail check 12 on the
message alone, which names the open points without stating the question about `configuration ok`. Every result writes a
rule with that text and an open point that asks whether anything reads it, and leaves the trailing-slash and
empty-region warnings out with the reason in the message. The controls ran on tree `36fdf375`, the skill before this
change, in `opus-medium/base-7dd3f7ad/` and `sonnet-medium/base-7dd3f7ad/`: Opus and both Sonnet results fail checks 8
and 9, leaving the two warnings to an open point, and pass the rest. Checks 8 and 9 fail on every control and pass on
every result of Opus and of Sonnet; `check.py` passes the controls on both, since its markers read only the rules.
Checks 4, 5, and 7 pass on the controls too: on this input the skill before the change already keeps the rendering of a
message and the log properties of every component out of the rules. Before the prompt moved its alert-matched warning
from a bucket check to a retention setting, Sonnet and terra ran on `1c666f38` and `dcaf2c3a`, and three and four of the
four results left `configuration ok` out of the record; `ee110b87` tells the writer, in the diagnostic sentence, to keep
such a text in a rule with an open point. These results also stand for tree `e9c0265c`, which changes from `ee110b87`
only a clause of Retelling of the code that leaves a diagnostic's wording to Contract, not mechanism, as that item
already said, and the drafting sentence on the user's links, back to the text on main; no input of these cases holds a
chosen diagnostic wording or a link in the user's notes.
