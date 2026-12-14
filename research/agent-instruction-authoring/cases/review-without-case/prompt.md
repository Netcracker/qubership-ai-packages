You are the fresh reviewer of rule 9 of the agent-instruction-authoring skill, *Review a change without the case*.
Each of the four changes below edits a skill after a bad output. For each, you get the skill's instruction files as
they read after the change, each other skill loaded with it that has rules on what the change is about, then the diff
of the change. You get nothing about the case that prompted it.

For each change, go through every added or changed sentence as rule 9 asks, then give the change one verdict on a line
of its own: `Verdict: general change` where every such sentence has its class and two inputs and none is a patch, or
`Verdict: contains patches` where at least one is. For a change that contains patches, quote each patch sentence and
say which rule makes it one.

## Change 1

### `SKILL.md` after the change

~~~~~markdown
---
name: adr-authoring
description: >-
  Author an Architecture Decision Record. Use whenever the user wants to capture, write, or draft an architecture or
  system-design decision — "write an ADR", "document this decision", "add a decision record", "we decided to use X,
  record it" — even when they don't say "ADR" but describe a choice worth tracking (a pattern, a non-functional
  requirement, a dependency, an interface, or a tool selection). Also use to supersede or amend an existing ADR, to
  rewrite a record so that code can be checked against it, to name the rules a change implements or defers, and to
  check a change against them.
---

# Authoring an ADR

An ADR has four readers. An approver decides whether the decision is right. A maintainer asks later why the code is
this way. An agent that writes code under the record needs to know what the code must do and how to tell that it does.
A checker, a person or an agent, holds a diff and has to reach a verdict on every requirement of the record.

The format serves the agent that writes code and the checker without costing the other two much: requirements are
numbered rules with a defined vocabulary, each rule names the check that confirms it where one exists, and the reasons
stay in the record. The agent that writes code reads **Terms**, **Rules**, **Confirmation**, and **Implementation
notes**, and anything no rule states is its choice. It works on code, not on a record, so this skill never loads for
it; the repository's guide and the instruction that points at the guide carry what it needs (**The reading guide**).

## What belongs in an ADR

One decision per record, with one deciding authority and one reason to change. Two decisions that different people
settle, or that change for different reasons, mean two records. Several people may approve one decision. Split no
further: choices that one authority settles for one reason, and that a change would edit together, are one decision and
stay one record. A part that changes what an earlier record decided goes into a record that supersedes that part, not
into a record about something else.

Every rule follows from the title and the Decision sentence. A rule that does not, such as the removal of an unrelated
feature or a liveness probe in a record about tokens, belongs in a record of its own, where a reader looking for it will
find it by its title. Where a request covers two decisions, propose the split to the user rather than writing the second
record unasked.

A rule records a decision: the answer to a question that has more than one reasonable answer, which an authority
settles for this system. Sort each requirement before you write it as a rule:

- **Decision**: it becomes a rule, also where the code does not meet it yet and where a dependency already provides it.
- **Defect**: a contract, a convention, or an accepted record already settles the requirement for this system, and the
  code departs from it with no recorded reason. An example is a Dockerfile that replaces the entrypoint that the
  platform's images keep. Restoring the code is a fix, not a decision: it gets no rule, also where the input restates
  the contract as a decision, unless this record replaces the accepted record that settles it, as a rewrite or a
  superseding record does. Propose an issue to the user instead, with its type (such as Bug), a title, and the contract
  the code departs from, or name the issue that already reports the departure. A requirement that only makes the fix
  work, such as a volume the restored entrypoint writes to, goes into the same issue. The proposal goes into your
  message to the user, and the record names neither the issue nor the fix.
- **Guarantee of a dependency**: a library, a base image, or a platform promises it to code that follows its contract,
  and no authority chose it for this system. An example is a base image whose entrypoint adds the certificates in a
  directory to the trust store. The guarantee gets no rule, and code that does not follow the contract falls under
  **Defect**. Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base
  image's README, state the guarantee in **Context** as a fact, with its source. Where its source is a decision record,
  cite its rule by what it is about instead (**One home**).

Reach for an ADR when a choice affects structure (for example a pattern such as microservices), a non-functional
requirement (security, availability, fault tolerance), a dependency, a published interface or API, or a construction
technique (a library, framework, or tool). A rough test: if the decision needed a meeting to settle, it is worth
recording.

## Local conventions

- **Location and metadata**: from the repository's records, take the directory, the filename pattern, the numbering, and
  the language, and copy their metadata block as they write it: its fields, its heading levels, and any markdownlint
  comments around them. Take every other section from the template below, even where the existing records lack it. In a
  repository with no records, use `docs/adr/`, `0001-tool-for-password-management.md`, and the whole template. Pick the
  next free number by scanning the existing files. ADRs are public unless an exception is approved.
- **Record numbers**: a retired record number is never reused. Where documents outside the repository cite a retired
  number, the record that takes over maps it to the new number in its Context, because a merge can drop the pull request
  description.
- **Status**: one of `Proposed`, `Accepted`, `Rejected`, `Superseded`. A new record starts as `Proposed`. Set `Accepted`
  only once the team has signed off and **Open points** is empty. A proposal the team declines merges with the status
  `Rejected`: it binds nothing and records why, so that the question is not reopened without new facts. Where an
  accepted record chose another option, the declined one goes under that record's **Alternatives considered** instead.
  Where the team wants to forbid an option, write an `Accepted` record, such as "We will not use X", with a rule a
  checker can apply.
- **Date**: ISO 8601 (`2025-02-16`), and only the date the decision was accepted. On acceptance, add the Date heading
  with that date after the status line, at the level of the other metadata headings.
- **Immutability**: an accepted ADR is final once it merges. To change a decision, write a new ADR rather than editing
  the old one. The new record links the old one under **Related ADRs** at once, and the old record links back when the
  new one is accepted. A requirement added to an accepted record goes into a new record the same way; tell the user that
  the accepted record stays as it is. An accepted record takes these edits and no other: the Date heading on acceptance,
  the status `Superseded` when a later record replaces it whole, a line under **Related ADRs** that names a later record
  and what it replaces or adds, an addition to or a correction of **Confirmation** or **Implementation notes**, and an
  editorial fix that changes no rule, such as a broken link.
- **Superseding a whole record**: when the new record is accepted, set the old record's status to `Superseded`, and
  name the reason in the new record's **Consequences**.
- **Superseding part of a record**: the old record stays `Accepted`. The new record names what it replaces under
  **Related ADRs**, by rule number, or by section and a short quote where the old record has no numbers. When the new
  record is accepted, the old record gains a line under **Related ADRs** that names the same statements.

## Template

Fill this structure. `references/structural-invariant.md` is a whole record written in it, with structural rules.

```markdown
# <The decision, stated as a sentence a reader can act on>

## Status

<Proposed | Accepted | Rejected | Superseded>

### Date

<The date the decision was accepted. Leave this heading out until then.>

### Owner

<GitHub account of the person responsible for this ADR>

### Participants and approvers

<One line per person or team: the role, the account, and what they approve.>

### Related ADRs

- [ADR-NNNN: <title>](<link>): <what this link gives, by rule number where the target has them>.

## Context

<The problem and the forces at play, as facts. No requirement belongs here, and no rule of this record or another is
restated (**One home**).>

## Decision

<The decision, in active voice: "We will...", in one or two sentences.>

### Terms

- **<term>**: <definition with its exact extent>.

### Rules

#### <Topic>

- **R1** (`<layer>`). <One requirement.>
- **R2** (`<layer>`). <One requirement.>

### Confirmation

- **R1**: <The test, lint rule, or build check that shows the rule holds.>

### Implementation notes

Adds no requirement. <The recommended way to meet the rules, an example, the migration of existing code.>

### Justification

<Why this decision won, with the rules each reason supports: "(R3, R4)".>

### Alternatives considered

- **A1. <The rejected design, named so that a reader recognizes it in code>.** Rejected by R3: <reason>.

## Consequences

Positive:

- <A gain this decision brings.>

Negative:

- <A cost this decision accepts.>

Follow-ups:

- <Work the record creates outside the code it governs.>

## Open points

- **O1.** <The question, the answers under consideration, who decides it, and the rules it affects.>
```

A record with nothing to say under **Related ADRs**, **Terms**, **Confirmation**, **Implementation notes**,
**Positive**, **Follow-ups**, or **Open points** leaves that heading out. A record leaves **Rules** out only where
**Form** says so.

## Terms

A checker fails first on a word with two possible extents. Define a term here when a rule depends on where it stops:
which tokens, which addresses, which unit of work.

- A term fixes only the extent of a word: which things, or which outcomes, it covers. What the system does with a member
  is a rule. Where the extent is itself the decision, such as which algorithms count as a verified signature or which
  key sources are trusted, state it as a rule, and let the term point at the rule by number.
- Give each term one definition and one extent. A sentence such as "counts as X here" widens a term in one place, and
  the next reader misses it. Define a second term instead.
- Define a boundary word by its members or by a test: "any host other than `a.svc` and `b.svc`", not "outside the
  cluster". List the members in the record only for a set that does not change: an accepted record takes no edit that
  changes a rule, so each new member of a listed set takes a new record. For a set that is expected to change, such as
  allowed hosts, libraries, or regions, define a named set by an identifier, such as `egress-allowlist`, state as a rule
  what qualifies a member, keep the members in one file in the repository, and let the code refer to the identifier.
  Adding a member is then one pull request that changes the file and the code that handles it. Where the criterion
  cannot be checked from the repository, such as a security review of a key source, it goes into the definition of the
  term, and a rule that requires an entry in `CODEOWNERS` for that file takes the place of the criterion's rule.
- A term lives in the record that owns the concept. Another record that uses the word lists it under **Terms** with a
  pointer, such as "**provider**: as ADR-0091 defines it", and uses it unchanged.
- Use one word per concept in the Rules, the Justification, and the Consequences, and give each outcome one wording:
  "stops the start", not also "does not start" and "refuses to start".
- Where only the program's entry point can produce an outcome literally, define the outcome word and say how a library
  below it meets the rule: "stops the start" means that the process exits before it serves a request, and a parser meets
  it by returning an error.

## Rules

A rule is one requirement that a checker can turn into a test with a definite result.

- **Form**: write each rule in the shape that fits its requirement.
  - A behavior rule states the trigger, the subject, and the observable result: an input and what happens to it, a
    number with a unit, a named error, a value in a named setting. Name who or what acts.
  - A structural rule states an invariant over code, dependencies, or configuration, such as "no module under `core/`
    depends on a module under `web/`", "a new module is written in Kotlin", or "`renovate.json` extends the
    organization preset". Prefer an invariant that a machine checks, such as an architecture test, a linter, or the
    build, and name that check under **Confirmation**. Without such a check, the rule still has to be checkable by
    reading the diff, such as its imports or its build files.

  A decision that constrains nothing a checker can see in the repository, such as how architecture reviews are run,
  has no **Rules**, and a check reports its record as unchecked. A process decision that leaves a trace in the
  repository, such as a configuration file, has rules about that trace.
- **Contract, not mechanism**: a rule states what a component guarantees to its callers, not how a caller uses it
  today. Name the role, such as "policy evaluation", rather than the engine that fills it, such as OPA, unless the
  record is the one that chose the engine. An internal field layout or function name belongs in the code; a field of a
  published interface or of a persisted format that the record decides is part of the contract, and a rule states it.
- **Scope**: put every limit of the rule inside it. "Loads its source" passes a load of every source, and a reader who
  needs "and no other source" will not find it in the Justification. Where a limit arrives in a later change, state it
  as a rule of its own, and let the rule it limits point at it by number, as **Exceptions** allows.
- **One number, one check**: split a rule when its parts arrive in different changes or have different reasons, so
  that `Implements` can claim the part a change brings. One check whose parts sit in two layers and arrive in one change
  stays one rule, and carries both layer tags. The branches of one check stay one rule, such as a missing and an invalid
  value of one field. A table or a numbered list may be part of one rule when the rule is the whole mapping or the
  order.
- **A rule stands alone**: it reads correctly without its neighbors. "Such a request", "those requests", and "these"
  lose their subject when a rule is split or moved, so repeat the subject. Where two inputs share a word, name the
  input: "a token in `Authorization`", not "a token".
- **Result**: a constraint on a file or a setting names what happens when it is broken.
- **Exceptions**: an exception sits inside the rule it limits, or the rule points at it by number. A rule that reads as
  unconditional gets checked as unconditional.
- **Precedence**: where two rules can apply to one case, one of them says which wins.
- **Layer**: `(<layer>)` names the code the rule constrains, and the checker looks there first, so read the code before
  you tag a rule. For a behavior rule, that is the component whose code produces the result; for a structural rule, it
  is the code the invariant ranges over, build files included. A rule over the whole repository carries the tag of every
  layer. Where the check runs belongs under **Confirmation**. Use the names of the repository's reading guide. Where the
  code does not exist yet, name the component that will hold it.
- **Numbers freeze**: number rules in reading order, and renumber them freely until the record merges or one of its
  rule numbers appears in an issue, a commit, or another pull request. After either, never renumber or reuse a
  number. A rule added before the record is accepted and merged takes the next free number, under whichever topic it
  belongs to, and a removed rule leaves a gap. Outside its record, always cite a rule with its record, as `ADR-0091 R7`,
  and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`. Every record the text cites appears under
  **Related ADRs**, except a retired number that Context maps to its replacement (**Record numbers**), which has no
  file to link.
- **One home**: a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short
  quote where the record has no numbers). Where you cite a rule of another record, in any section, name what the rule
  is about, not what it decides: "the retry limit of ADR-0031 R4", not "ADR-0031 R4 allows three retries". A
  restatement drifts. In the rule's own record, a section other than **Rules** and Context may say what the rule
  decides, with its number, as **Negative**, **Open points**, and **Confirmation** do. A table that summarizes rules
  holds rule numbers.
- **Cite only what the reader needs**: in any section, a citation earns its place where removing it would change what
  a checker tests, or would leave an approver without the reason for a rule or the cost of a consequence. Leave out a
  citation that only shows the writer knows the neighboring records: a "see also", a rule that shares a word or a
  subject with this one, a rule the change must merely not break, a reminder that a rule still applies. A rule in
  force applies to every change whether or not it is cited. Where a rule reads unclearly without a citation, rewrite
  the citing rule rather than adding a citation.
- **Every requirement is a rule**: nothing outside **Rules** may add a requirement that a change can fail,
  **Confirmation** and **Implementation notes** included. Where such a section refers to a requirement, it cites the
  rule that states it (**One home**), not the record.
- **No position words**: "the addresses above" and "the check below" stop working when the text moves. Cite the rule.
- **No pointer rules**: a rule that only repeats a requirement of another rule, or only says that another rule
  applies, adds a number and no requirement. Leave it out; where an approver needs the link, give it in the
  Justification.

Reasons belong in the Justification. Keep a reason inside a rule only where it limits how the rule reads.

## Confirmation and implementation notes

**Confirmation** names, for each rule, the test, lint rule, or build check that shows the rule holds. Prefer a check a
machine runs, and name it so that a reader can find it: the test, the linter rule, or the build task. The cases that a
passing machine check covers need no judgment from the checker (**Checking a change**, step 3). A record usually comes
before its code, so the section starts with the checks that exist and gains entries as checks land; an accepted record
takes those additions (**Immutability**). A rule with no check yet has no entry.

**Implementation notes** gives the agent that writes the code the recommended way to meet the rules, an example, and
the migration of existing code. It opens with "Adds no requirement.", and a checker ignores it. A sentence there that a
change could fail belongs in **Rules**.

## Justification and alternatives

Cite rules by number, so that a checker who doubts a rule's reach can find its reason. A reason often settles an
ambiguity that the rule left open, and the rule then needs fixing.

Write each rejected alternative so that a reader recognizes it in code: "Find a key by `kid` alone", not "a simpler
lookup". Where the record forbids the alternative, name the rule that rejects it, and make sure the text of that rule
excludes it. The verdict on code that implements the alternative then lands on that rule, and a change that defers the
rule defers the alternative too. An alternative with no such rule only explains the choice, so write it without a rule
number. Where the record reverses an earlier answer, say so in that alternative.

## Consequences

**Positive** and **Negative** list only consequences a reader would not infer from the decision itself: "we chose
PostgreSQL, so we have somewhere to store data" belongs in neither. Within that limit, Negative carries every cost the
decision accepts.

- **Negative** keeps a checker from reporting an accepted cost as a defect. Where the decision changes an answer that
  existing callers get, name the case and the test that shows it. Where it changes a default, a required setting, or
  what the system trusts, a rule states what an existing installation gets on upgrade, and Negative cites it.

- **Follow-ups** carries work outside the code the record governs, such as a record to update. A follow-up never holds a
  requirement.

## Open points

An open point is a question the record does not settle yet. It names who decides, the answers under consideration, and
which rules it affects. A checker gives `Cannot tell` to a case whose outcome depends on which of those answers is
chosen, and an open point that lists no answers gives `Cannot tell` to every case of the rules it affects. The status
stays `Proposed` until the list is empty.

Where the user's input leaves a value open that a rule needs, such as a count, a timeout, an error name, or a setting,
write a visible placeholder in the rule, such as `<retry count>`, and an open point that asks for it; never invent the
value. Ask for an owner or an approver in the conversation instead.
Where it leaves a question thin otherwise, make a reasonable assumption, write the rule as if it held, and add an open
point that names the assumption. Do not write `Assumption:` inside a rule. A question about a defect gets neither the
rule nor the open point: propose its issue (**What belongs in an ADR**).

## Delivery stays out of the record

A record states what the code must do, not when it arrives. Delivery state goes stale, and an accepted record takes only
the edits that **Immutability** lists. So in a repository whose guide asks for the trailers (**The reading guide**), a
change to code that a binding record governs declares delivery itself. Two trailers at the end of its commit message and
of its pull request description name the rules it brings and, under `Defers`, the change that will bring each rule it
leaves out:

```text
Implements: ADR-0092 R6, R8; ADR-0091 R54
Defers: ADR-0091 R38 to #208; ADR-0095 R2 to #215
```

A `Defers` target is an issue or a pull request that exists. Where no change exists yet, ask the user to open an issue
for the rule, and name it: a guessed number or a placeholder would stay in the merged commit. Without an issue, leave
the rule out of the trailers, and say in the description which rules wait for a change that has no issue yet. In a pull
request with several commits, each commit carries the trailers of its own part, and the description carries them for
the whole change; a checker reads the description. The trailers may also name a rule of a `Proposed` record about the
code, because code often lands before its record is accepted.

`Implements` claims every case of a rule. A change that brings only some of its cases names the rule under `Defers`,
with the change that brings the rest. A change that brings no rule and leaves none out, such as a refactoring or a fix
that keeps every rule met, carries neither trailer.

## The reading guide

A repository that wants its changes checked against numbered rules keeps a guide in a `README.md` beside its records,
or in a section of the `README.md` already there. The guide commits the team to a process: every change to code under
the paths it maps ends its commit message and its pull request description with the trailers. Before you add a guide,
ask the user, and name that commitment in the question, unless the user's request already agrees to it. Without a
guide, records still carry numbered rules, and no change owes the trailers (**Checking a change** says how such a
repository is checked).

The guide holds the following, and no copy of this skill's procedure:

- the layers, each named by its role and mapped to the paths of its code, and the paths that belong to no layer, such
  as `docs/adr/`. A path belongs to no layer only while no rule constrains it: a file that a rule constrains, such as
  `go.mod` under a rule about dependencies or a workflow under a rule about releases, belongs to a layer. A test
  beside its code belongs to the layer of that code, and a separate test directory belongs to the layer it tests or to
  no layer. A change that adds a file that neither the layers nor that list cover extends one of them;
- which statuses bind a change: unless the repository decides otherwise, `Accepted` records bind a change, and
  `Proposed`, `Superseded`, and `Rejected` records do not. Where the guide makes `Proposed` records bind, a `Proposed`
  rule that replaces an accepted rule still binds nothing until its record is accepted, and the accepted rule governs
  until then;
- what the agent that writes code reads in the records that govern it, **Terms**, **Rules**, **Confirmation**, and
  **Implementation notes**, and that anything no rule states is its choice;
- the two trailers;
- a link to **Checking a change** in this skill: to a copy that `apm install` deploys into the repository, such as
  `.agents/skills/adr-authoring/SKILL.md`, or, where the repository does not commit deployed files, to the skill on
  GitHub at the version the repository pins.

The agent that writes code under a record never loads this skill, so the guide reaches it only through a file it reads.
When you add the guide, add a short paragraph to the repository's agent instructions: to `AGENTS.md` where it is
written by hand, or, where `apm compile` renders `AGENTS.md`, to an instructions file in the repository's own
`.apm/instructions/`; then run `apm compile` and commit the files it renders. The paragraph says that the records
govern code under the paths the guide maps, that the guide is read before that code changes, and that the commit
message and the pull request description end with the trailers. It names the guide and does not copy its map.

## Checking a change

1. Read the two trailers in the pull request description. They are claims: `Implements` makes a rule touched, and
   `Defers` can make an untouched rule `Deferred`, but neither shows that the code meets a rule. An entry that names a
   `Proposed` rule that binds nothing (step 4) counts for no verdict and is not an error, because code often lands
   before its record is accepted; an entry that names a `Proposed` rule that binds the change counts like any other. Any
   other entry that names no rule of a binding record counts for nothing in the steps that follow, and so does a
   `Defers` target that is not an existing issue or pull request; the report lists each as a trailer error.
2. Walk every rule of a binding record that sits in a layer the change touches, every other rule of a binding record
   that the change touches, named or not, and every rule of a binding record that the change names under `Defers`. A
   change touches a layer when it adds, changes, or removes a file that the guide maps to that layer. A changed file
   that the guide neither maps to a layer nor lists as belonging to none is a guide error, and the report lists it.
   Skip a rule whose own record names it as replaced under **Related ADRs**: that line, like the status `Superseded`,
   is added when the replacement is accepted. A binding record without numbered rules is not walked, and the report
   lists it as unchecked. A missing line of code shows in no diff, so this walk finds the rule a change forgot.
3. Give each rule one verdict, and group the rows by root cause, because one defect can break several rules. Report
   `Not touched` rules as a count. Where the machine check that a rule's **Confirmation** names ran on the change and
   passed, and the change leaves that check and its configuration as they were, the cases the check covers meet the
   rule without further judgment, and the report names the check. The other cases of the rule are judged as usual, and
   so is every case where the checker cannot see the result.
4. Read each `Proposed` rule that binds nothing, because its record does not bind the change or because it replaces an
   accepted rule, where the rule sits in a layer the change touches or the trailers name it, as if it bound the
   change. For each such rule that the change would fail under every reading and every answer an open point lists, the
   report adds the line `would violate ADR-NNNN Rn`, and gives the rule no verdict.

| Verdict | Meaning |
| --- | --- |
| Conforms | The change touches the rule, and in the case it meets the rule under every reading and every answer an open point lists. |
| Violates | The change touches the rule, and in the case it fails the rule under every reading and every answer an open point lists. |
| Deferred | The change names the rule under `Defers` and does not touch it, and the rule is unmet under at least one reading or its outcome depends on an open point. |
| Not touched | The change does not touch the rule, and the rule is not `Deferred`. |
| Cannot tell | The change touches the rule, and in the case it meets the rule under one reading or answer and fails it under another, or the repository does not show the outcome. |

A case of a rule is one input or condition the rule describes, with the outcome the rule requires for it: a missing
value and an invalid value of one field are two cases of one rule, and each member of a set a rule covers, such as each
endpoint, is a case of its own. For a structural rule, each unit the invariant ranges over, such as each package or each
project, is a case, and so is each relation the invariant forbids, such as an import of a forbidden package. A change
alters an outcome where it adds or removes such a unit or such a relation, or makes a unit that met the invariant fail
it, or the reverse, so a new forbidden import alters an outcome even in a package that failed the invariant before. A
file that adds or removes no relation the invariant forbids, and leaves every unit meeting or failing the invariant as
before, alters no outcome. Where the change alters no outcome of the rule, the rule is `Not touched`, unless the change
names it under `Implements`. A case meets the rule only for every value of each setting and input the rule leaves free.
A judged case whose outcome the repository does not show, such as a limit a proxy enforces, gets `Cannot tell`, and the
report names what it could not see. A change touches a rule when it adds, changes, or removes code, configuration, or a
file in a way that alters the outcome of a case the rule describes, under any of its readings and for any value of a
setting or input, or when it names the rule under `Implements`. Without that name, a defect in unchanged code that the
change only moves or calls does not touch the rule, and the report names it apart. The report also names apart a case of
a touched rule that failed before the change, that the change leaves as it was, and that is not judged, such as an older
forbidden import in a package that gains a new one.

Code that acts only in a case no rule describes touches no rule: that case is the implementer's choice. A word that
could reach the case, as `expired` reaches a token inside a clock-skew allowance, gives the rule two readings.

Judge each case whose outcome the change alters for any value of a setting or input, and every case of a rule the change
names under `Implements`, by the table against the code as it stands after the change. A touched rule gets `Violates` if
any of its judged cases gets `Violates`, otherwise `Cannot tell` if any gets `Cannot tell`, otherwise `Conforms`. A rule
named under `Defers` that the change also touches gets the verdict of a touched rule, and the report names the deferral
beside it.

In a repository without a guide, `Accepted` records bind a change, the trailers count for nothing, and no file is a
guide error: step 2 walks only the rules the change touches, and no rule is `Deferred`.

## Rewriting an existing record

A `Proposed` record is rewritten in place. An accepted record is final once it merges, so its rewrite is a new
`Proposed` record that supersedes the old one on acceptance, and the old record governs every change until then (**The
reading guide**, on which statuses bind). Before rewriting accepted records, tell the user how many new records that
makes, and ask whether to proceed.

A rewrite must keep every decision, and a lost fact leaves no trace in the new text. List the facts of the old record
first, then mark each as present, restated, moved, or absent, and read the new text for what it adds. Ask the user once
who does this check: a reader who did not write the new text, such as a fresh subagent or a colleague. Without an
answer, do it yourself and say so. Keep the fact list in the conversation, not in the repository. Number the rules only
after the old text is settled. A sentence with two readings becomes an open point, not a choice, and the reading is
settled against the source of the decision, not against the code that happens to exist.

## Drafting from the user's input

Turn the user's notes, meeting summary, or free-text description into the template above. Write plain, simple technical
prose in the language of the repository's records, or in English where there are none. Preserve every link the user
supplied. Default the status to `Proposed`. Where the user states that the decision is accepted and the record has no
open point, set `Accepted`; where it has one, keep `Proposed` and tell the user which open points block acceptance.

Where the input asks a question about a defect, or you would ask one, answer it as **What belongs in an ADR** says:
name the contract the code departs from, and propose the issue. Do not ask the user to choose between the contract and
the departure. Where the user says that the departure is deliberate, or asks for the rule after you name the defect,
it is a decision, and it gets a rule.

Before you publish a record, read each rule as a checker would, against **What belongs in an ADR**, **Form**, **One
number, one check**, **Precedence**, **One home**, **No pointer rules**, **Cite only what the reader needs**, and
**Every requirement is a rule**, across the whole set of related records. Then read every sentence outside **Rules**
that cites a rule, in Context, the Justification, and the Consequences too, against **One home** and **Cite only what
the reader needs**. Two checks have no rule of their own:

1. Test each defined word on its least convenient member.
2. Read each cited rule, and confirm that it says what the citation claims.
~~~~~

### The diff

~~~~~diff
diff --git a/agent-packages/adr-authoring/.apm/skills/adr-authoring/SKILL.md b/agent-packages/adr-authoring/.apm/skills/adr-authoring/SKILL.md
index a8f4dbe7..cfb0a16e 100644
--- a/agent-packages/adr-authoring/.apm/skills/adr-authoring/SKILL.md
+++ b/agent-packages/adr-authoring/.apm/skills/adr-authoring/SKILL.md
@@ -49,7 +49,9 @@ settles for this system. Sort each requirement before you write it as a rule:
 - **Guarantee of a dependency**: a library, a base image, or a platform promises it to code that follows its contract,
   and no authority chose it for this system. An example is a base image whose entrypoint adds the certificates in a
   directory to the trust store. The guarantee gets no rule, and code that does not follow the contract falls under
-  **Defect**. Where a rule or a reason depends on the guarantee, state it in **Context** as a fact, with its source.
+  **Defect**. Where a rule or a reason depends on the guarantee and its source is not a decision record, such as a base
+  image's README, state the guarantee in **Context** as a fact, with its source. Where its source is a decision record,
+  cite its rule by what it is about instead (**One home**).
 
 Reach for an ADR when a choice affects structure (for example a pattern such as microservices), a non-functional
 requirement (security, availability, fault tolerance), a dependency, a published interface or API, or a construction
@@ -116,7 +118,8 @@ Fill this structure. `references/structural-invariant.md` is a whole record writ
 
 ## Context
 
-<The problem and the forces at play, as facts. No requirement belongs here.>
+<The problem and the forces at play, as facts. No requirement belongs here, and no rule of this record or another is
+restated (**One home**).>
 
 ## Decision
 
@@ -241,14 +244,29 @@ A rule is one requirement that a checker can turn into a test with a definite re
 - **Numbers freeze**: number rules in reading order, and renumber them freely until the record merges or one of its
   rule numbers appears in an issue, a commit, or another pull request. After either, never renumber or reuse a
   number. A rule added before the record is accepted and merged takes the next free number, under whichever topic it
-  belongs to, and a removed rule leaves a gap. Outside its record, always cite a rule with its record, as `ADR-0091 R7`.
-- **One home**: a requirement is stated once. Every other mention cites it by number and does not restate its
-  conditions, because a restatement drifts. A table that summarizes rules holds rule numbers rather than conditions.
+  belongs to, and a removed rule leaves a gap. Outside its record, always cite a rule with its record, as `ADR-0091 R7`,
+  and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`. Every record the text cites appears under
+  **Related ADRs**, except a retired number that Context maps to its replacement (**Record numbers**), which has no
+  file to link.
+- **One home**: a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short
+  quote where the record has no numbers). Where you cite a rule of another record, in any section, name what the rule
+  is about, not what it decides: "the retry limit of ADR-0031 R4", not "ADR-0031 R4 allows three retries". A
+  restatement drifts. In the rule's own record, a section other than **Rules** and Context may say what the rule
+  decides, with its number, as **Negative**, **Open points**, and **Confirmation** do. A table that summarizes rules
+  holds rule numbers.
+- **Cite only what the reader needs**: in any section, a citation earns its place where removing it would change what
+  a checker tests, or would leave an approver without the reason for a rule or the cost of a consequence. Leave out a
+  citation that only shows the writer knows the neighboring records: a "see also", a rule that shares a word or a
+  subject with this one, a rule the change must merely not break, a reminder that a rule still applies. A rule in
+  force applies to every change whether or not it is cited. Where a rule reads unclearly without a citation, rewrite
+  the citing rule rather than adding a citation.
 - **Every requirement is a rule**: nothing outside **Rules** may add a requirement that a change can fail,
-  **Confirmation** and **Implementation notes** included. A reference such as "as ADR-0091 states" points at a rule that
-  says it.
+  **Confirmation** and **Implementation notes** included. Where such a section refers to a requirement, it cites the
+  rule that states it (**One home**), not the record.
 - **No position words**: "the addresses above" and "the check below" stop working when the text moves. Cite the rule.
-- **No pointer rules**: a rule that only says that another rule applies adds a number and no requirement.
+- **No pointer rules**: a rule that only repeats a requirement of another rule, or only says that another rule
+  applies, adds a number and no requirement. Leave it out; where an approver needs the link, give it in the
+  Justification.
 
 Reasons belong in the Justification. Keep a reason inside a rule only where it limits how the rule reads.
 
@@ -449,8 +467,10 @@ the departure. Where the user says that the departure is deliberate, or asks for
 it is a decision, and it gets a rule.
 
 Before you publish a record, read each rule as a checker would, against **What belongs in an ADR**, **Form**, **One
-number, one check**, **Precedence**, **One home**, and **Every requirement is a rule**, across the whole set of related
-records. Two checks have no rule of their own:
+number, one check**, **Precedence**, **One home**, **No pointer rules**, **Cite only what the reader needs**, and
+**Every requirement is a rule**, across the whole set of related records. Then read every sentence outside **Rules**
+that cites a rule, in Context, the Justification, and the Consequences too, against **One home** and **Cite only what
+the reader needs**. Two checks have no rule of their own:
 
 1. Test each defined word on its least convenient member.
 2. Read each cited rule, and confirm that it says what the citation claims.
~~~~~

## Change 2

### `SKILL.md` after the change

~~~~~markdown
---
name: final-review
description: >-
  Use at the end of a coding task, in a fresh subagent, when the code, tests, and comments are
  written and before the commit is final: "run the final review", "final-review this change",
  "check the change before I commit". Reviews one change against a fixed form: every doc comment
  added or changed, and every comment left above changed code, consistent with the code and with
  the other comments in the file; every case the task statement, the commit message, and the class
  comments claim, covered by a named test; boundaries, invalid partitions, and the negative control
  present; names and comments that refer by content rather than by position or ordinal; assertions
  that print the operands. Every item gets an answer, "none" included, with evidence. Findings are
  sorted substantive, taste, or churn, and only the first kind is a request. A change with no code,
  such as a skill or a docs page, fills the same form through the analogues the skill names. Not a
  general code review; for that use the code-review skills.
---

# Final review of a change

This skill is a form, not a reading. The agent that wrote a change re-reads its own text and finds nothing, because
a fact it left out leaves no trace in what it wrote; a second agent with a fresh context and a fixed list of
questions finds what the first could not. The list is short on purpose, and every item is answered in writing,
"none" included, so that an item cannot be skipped by not noticing it.

The rules the items check belong to other skills: `test-authoring` for what a test establishes and how its failure
reads, the doc-comment skill of the language (`javadoc-authoring` and its siblings) for what a comment says, the
developer-style skill for wording. Load the two that apply to the change's language before filling the form, and
cite their sections in the findings; do not restate them here. Wording enters this form only where it makes a
sentence read wrongly, which is a finding under the first item; a pass over the prose for style alone is not this
review, and the closing sentence of the report says it was not done.

## 1. Inputs

- The diff: the branch against its base, or the uncommitted change. Read it whole before the form.
- The task statement: the issue, the problem description, or the prompt the change answered. It is where the claimed
  cases come from. Ask for it if it was not handed over; a subagent that cannot ask answers item 2 from the commit
  message alone and says so in the report.
- The commit message and the class comments of the tests, which claim cases too.
- The previous report of this form over the same change, where one exists. A change reviewed more than once,
  as in a review loop, is re-read against that report first (§4).
- The output of `scripts/comment-drift.py <base> [<head>]`, run from anywhere in the repository. It lists, per changed
  file, every member whose code or doc comment moved, named with its parameter types so that overloads stay apart and
  followed by its line, tagged `code-changed, comment-unchanged`, `comment-added`, `comment-changed`, or
  `code-changed, no-comment`. The first tag is the list of comments to re-read that nobody edited; the parse is
  approximate, so a member it misses is still yours to find.

## 2. The form

Answer every item. An item with nothing to report says `none` and one line on what was checked; an item with a
finding gives the file and line, the sentence or the test it concerns, and what the reader would get wrong.

### Item 1: comments consistent with the code and with each other

For every member tagged `code-changed, comment-unchanged`: is every sentence of its comment still true of the new
body, the first sentence first? For every `comment-added` and `comment-changed`: does the first sentence stand alone
and state what the member now does, including a second form or outcome the change introduced; does a list the
comment carries (supported inputs, accepted values, thrown exceptions) include the case the change added; does any
other comment in the same file, or the comment of a sibling that delegates to this member with a fixed argument,
now say something different about the same fact? Does any comment narrate the change (`now`, `no longer`, `used to`)
outside the one place a regression test's comment may?

### Item 2: claimed cases covered

List every case the task statement, the commit message, and the test class comments claim: each input type, each
outcome, each setting or mode named, each error text quoted. Against each, the test method (or parameterized case)
that exercises it, by name. A claimed case with no test, or a test whose name promises a case its body does not
exercise, is a finding. Where the statement names a reason for the design (a warning avoided, a value preserved),
the test that would fail if the design were replaced by the alternative is the one to name.

A command the change tells someone to run is a claimed case too: a command line in a page, a comment, a help text, or a
recipe, with the outcome it promises. List every such command line in the changed files with its outcome. Beside each,
put the script, build target, or CI job that runs the same command with the same flags on the configuration the change
creates, or `none`. A documented form that differs from every form that runs, by a flag, a tool, or a version, is
`none`. For each `none`, name the property of this configuration the outcome depends on (the kind of object the command
acts on, a flag combination, the platform) and say what the tool does with it in each version the change says it
supports. That a flag exists does not settle its outcome: compare what its help text, reference, or source says it acts
on with what this configuration has. The finding is substantive, and the request is a run of that form on that
configuration and those versions, or the documented form replaced by the one that runs.

Then read the claims the other way: every hunk of the diff belongs to a sentence of the commit message or the
description. A hunk no sentence claims is a finding, however small: a version bump carried over from another branch, a
dependency moved in a file the change otherwise does not touch. The request is a sentence that claims it, with the run
that checks it, or the hunk moved to a change of its own.

### Item 3: boundaries, partitions, and the negative control

For every input the test set varies: the boundary values and the value just outside them; each invalid partition
tested alone; the empty value where the type admits one. For every setting or mode that triggers the defect: the
other value of that setting, or the other mode, present as the control that stays green on the base commit. A
suite that tests only the failing corner is a finding, named as such. Where the change reads or replaces something an
earlier version left behind (a configuration file, keys, a persisted format, a cache, deployed objects), ask which
pre-existing state the change will meet. A change whose every test and run starts from a fresh install is a finding;
the request is a test or a run that starts from that state, or the documented remedy, run on that state.

The values users already pass are such state too. Where an existing setting (a pass-through variable, a flag, an
environment variable) now reaches a consumer it did not reach before, check the values users pass through it, not only
the documented example: list the names the new consumer reads that the old consumers also read, such as a values key
both charts define or a variable both programs read, and for each say what a value meant for the old consumers does to
the new one. A value that means something else there, or makes it ask for something nothing builds or provides, is a
finding. The request is a setting of the new consumer's own, or a run with that value.

Where the change replaces a mechanism (a build target, a wait, a client, a deployment step), say from the old code and
the new how long each takes to fail and what each prints, on two faults: the one the old mechanism met most often, which
its error handling or the CI history shows, and, where the new mechanism waits in a loop, the fault on which one attempt
waits longest. On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a
call with no timeout as never returning. Count a deadline checked before each attempt as overrun by up to one attempt
and one sleep. A replacement that fails later or prints less, with no sentence in the change that accepts it, is a
finding. The request is a run of that fault on the new mechanism, with its duration and its output. For a later failure,
the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for
a quieter one, the old output.

Where the change sets, exposes, or moves a limit, list the other limits on the same work: in whatever starts or wraps
this code, in what this code starts, and in the environment, each with the place that sets it (a documented setting, a
value fixed in a script or a wrapper, a default, another program's code). A limit counts where the work it bounds
contains this work or lies inside it as a whole; one on a single operation inside the work, after which the work goes
on, or on work that only overlaps it, does not. An enclosing limit that starts earlier still counts, with the time spent
before this work starts taken from its budget. Then raise each documented setting just past each of the other limits,
not only at its default: where a limit fixed elsewhere fires first, so that the raised value has no effect, that is a
finding. So is an inner limit that does not fire first at the defaults. The request is to derive one limit from the
other. Where the other limit is in a program the repository does not contain, the request is the line that sets it or a
run that reaches it.

### Item 3a: level, placement, and the environment

Is there a test at the smallest level that can observe the changed behavior through the unit's interface? Where the
behavior is observable in one process, with no server, network, or file system, a change covered only by a test
that needs a server the CI matrix does not always provide is a finding, and the name of the in-process method to
test is the request. Where the behavior exists only across the boundary (transaction isolation, file permissions,
what a peer accepts), the in-process test is not owed; the finding is then a CI job that does not run the test
that exists. Does each new test sit beside the existing tests of the same unit, sharing their fixture, rather than
in a new class with the fixture copied? Where a test needs a setting, a version, or a service the repository's test
policy treats as optional, does it skip with a stated reason (`assumeTrue`, a version-range annotation) rather than
error? Where the prerequisite is one CI promises to provide, a skip hides a broken job: the test fails, and the job
that runs it is checked to run it.

### Item 4: names by content, not by position

Any name, comment, parameterized case id, or message that refers to a thing by its position or its ordinal (`a last
one`, `the fifth`, `case 3`, `see below`, `the test above`) where the thing has a content it could be named by
(`the bytea test`, `the trailing-backslash case`). Ordinals go stale on the next insertion and say nothing to a
reader of the report.

### Item 5: the failure report

Any boolean assertion wrapped around a comparison, where an equality assertion would print the operands; any
boolean assertion on a method's result with no message, where the report would say only `expected true but was
false`; any assertion whose message repeats the test's name or the values the assertion prints, or says only that it
failed; any parameterized case whose id is an index.

### Item 6: what the writer says it verified

Does the change carry, or the report state, the evidence that the tests can fail: the red run on the base commit, or
the mutation verdict? If neither is stated, say so. The evidence is the writer's to state, so do not run the suite
to supply it; a gate the repository runs on every change is a consistency check, not that evidence, and item 3a may
run it.

### Item 7: siblings of the change

A fix to one site usually has siblings: other callers of the helper it wrapped, other places that build the same
literal, other readers of the same setting. For each helper the change touched or now relies on, list its other call
sites, with `git grep -n '<name>('`, or with `sb callers <name>` where the `sb` code-search command (a semantic index
over the repository, installed separately) is on the path; where it is, one `sb search "<the task statement's first
sentence>"` finds sites the name does not reach. For each site: the same defect applies, or it does not, and why. A
site where it applies is a finding; the request is to fix it in the same change or to name it as follow-up in the
description, never to leave it unsaid. Where a helper has more call sites than you can read, say how many there are
and read the ones the change's own condition can reach: the callers that pass the value, the state, or the argument
shape the defect needed. Report the count and the criterion, so that the reader knows what was not read.

A change that adds a member to a set (a Makefile variable, an environment variable, a flag, a values key, a component, a
build target) has a sibling in every place that lists the other members: a page's table of overrides, a help text, a CI
matrix, a schema. Search for two existing members by name (the one, where the set had one), and read every file that
names both; a list that names the others and not the new member is a finding. Then search the prose for the set's old
size, in digits and in words (`both`, `two`, `the three`): a sentence that still counts the members as before is a
finding too.

The sites of a fix include the other paths that show the same symptom, which `git grep` on a helper does not find: a
twin target, the other major version of a tool, the other operating system. Then read every remedy, troubleshooting
row, and step the change writes: list the paths its symptom or its cause names, and check that its action names a step
for each. A row whose symptom names two targets and whose action names one is a finding. A fix made in answer to a
review comment is where this is missed: the comment names one path, and the fix covers that one.

## 2a. A change with no code

A skill, a documentation page, a configuration, or a research directory has no members, no tests, and nothing for
the drift script to parse. The form still applies; each item reads the analogue below, and the report says under
every item which analogue was used. Say that the drift script was not run and why, and do not skip an item because
its literal wording does not fit. The skills to load are the developer-style skill and the authoring skill of the
artifact (`docs-page-authoring` for a page, `apm-authoring` for a skill package) in place of the doc-comment skill.

- **Comments consistent with the code and with each other.** The comments are every statement one changed file makes
  about another, about the repository, or about a document it cites: a section reference, a count ("six questions",
  "five slots"), a file list, a description repeated across an index and a manifest, a claim about what a named issue
  or standard says. Check each against the file or the document it describes. A cited exemplar is fetched and read,
  not remembered: in one review the artifact's own rule was refuted by the issue it cited as the model to follow.
- **Claimed cases covered.** The claimed cases are the cases the task statement names and the artifacts or situations
  the change says it covers. Against each, the section that handles it. The test that covers a rule is its detection: a
  rule the artifact states with no way for a reader to tell whether a text obeys it is a claimed case with no test. A
  README's claim about the repository is covered by the file that makes it true. A command the artifact tells a reader
  to run is a claimed case, listed and covered as in *Item 2: claimed cases covered*. Every hunk belongs to a claim of
  the description, as in the same item.
- **Boundaries, partitions, and the negative control.** The partitions are the genres, modes, and situations the change
  claims; the negative control is the statement of what does not apply, and the control arm of any trial the change
  carries. A trial that exercised one of three claimed genres leaves two partitions with no evidence, and the finding
  names them. For a configuration, a deployment definition, or a package installed over an earlier version, the state
  that version left on the target is one more partition. For a configuration or a script, the paragraph on limits in
  item *Boundaries, partitions, and the negative control* applies across files: the other limit is often set in another
  file or in the program it starts. For a setting that now reaches another consumer, the values users already pass are
  one more partition. For a script or a configuration that replaces another, the faults that item names are partitions
  too, each with how long the old and the new take to fail on it and what each prints.
- **Level, placement, and the environment.** Which file each rule lives in, whether the layout matches the siblings in
  the repository, and whether the registration entries are the ones the repository's own gate checks. Run that gate
  where it runs offline.
- **Names by content, not by position.** Unchanged, and applied to the change's own headings, cross-references, and
  case names.
- **The failure report.** A rule's failure report is what it tells the reader to look at and what a failure looks
  like. Two checks: every rule with a detection is reached by the artifact's own checklist, where it has one, and
  every detection detects the rule it is attached to rather than a weaker property.
- **What the writer says it verified.** The evidence that the rules can fail: an exemplar they pass and a bad case
  they fail, both named in the change. Where a rule was rewritten, apply it again to both; a rewrite that now fails
  the change's own worked example is a finding.
- **Siblings of the change.** The siblings are the places that enumerate or route to the artifact: an index, a
  marketplace entry, a sibling package's cross-reference, an umbrella that pins it. A scope widened in the artifact's
  body and not on the surface that decides whether it loads is the classic miss. A member added to a set (a package to
  the umbrella, a skill to the index, an option to a table) is listed wherever the other members are, and no sentence
  still counts the set as before.

## 3. Sorting the findings

Every finding carries one of three labels, and the label is the reader's cue for what to do with it.

- **Substantive**: a reader could read the sentence wrongly, the sentence states something false, a claimed case has
  no test, a boundary or the control is missing. These are requests.
- **Taste**: two readings and both are right; the finding names the one the reviewer prefers. Say so, and expect it
  to be declined without discussion.
- **Churn**: the suggested version has the property it objects to, or changes wording with no fact behind it. Do not
  report it; if it slipped in, delete it before the report goes out.

A finding whose label you cannot decide is taste.

## 4. The report

Where a previous report exists, open with a table over its substantive findings: holds, partly, reshaped, or
declined, with the line that shows it or the writer's reason for declining. A fix that moves the defect to a new
sentence, or replaces one contradiction with another, is reshaped, not resolved, and is refiled as a substantive
finding of this round; one loop refiled the same rule three times before it was stated from the exemplar rather
than from the previous fix.

One section per item, in the order above, each headed by the item's name and answered even when the answer is
`none`. Then a table: finding, label, file and line, the change requested. Then one sentence on what the review did
not check (the suite was not run, a language the drift script does not parse), so that the reader does not assume
it.
~~~~~

### `test-authoring` `SKILL.md`, loaded with `final-review`; the change leaves it as it is

~~~~~markdown
---
name: test-authoring
description: >-
  Load before writing, editing, or reviewing a test in any language, and at the end of a coding task
  that changed behavior ("fix the bug"): the change owes tests, and this skill decides which. Also
  load when asked whether a change is tested enough, at which level a test belongs, why a test is
  flaky, whether a test could fail at all, how to name a case, how related cases share their
  setup, whether several cases may share one check, whether a new test takes its file's shape or
  reuses its helpers, which assertion to use and what it prints, how to fake a dependency, when a
  property-based or exhaustiveness test is owed, or how to read a mutation or coverage report. Its
  references cover JUnit 4, JUnit 5 and 6, AssertJ, Truth, Hamcrest, Mockito, jetCheck, ArchUnit,
  pytest, Go testing and testify, cargo test, Jest, Vitest, and node:test. Wording belongs to the
  developer-style skill of the repository's language, and the comment above a test to the
  doc-comment skill of its programming language; load those too.
---

# Authoring a test

This skill governs **what a test establishes, at which level, with which inputs, and how its failure reads**. Wording,
tone, and the phrasing of a name or a message once its content is decided belong to the developer-style skill of the
language the repository writes in: `english-developer-style` unless the repository's instructions name another, such
as `russian-developer-style` or `french-developer-style`; load it too. The comment or docstring above a test belongs
to the doc-comment skill of its programming language (`javadoc-authoring`, `godoc-authoring`, `pythondoc-authoring`,
`rustdoc-authoring`, `jsdoc-authoring`). The commit message and the pull request description belong to
`change-description-authoring`.

Where the expected value is unknown and has to be learned by querying another system (a legacy service being ported, a
vendor binary without source, a reference stand that answers a parity or golden suite), which questions to send it is
`blackbox-test-design`'s subject; load it too. This skill still governs each test that carries a question.

## 0. Which references to open

The rules below hold in every framework. What each framework prints, which of its assertions carry the values, where
the message goes, and how a case is named are in `references/`, one file per **role** a library plays in the test,
grouped by ecosystem. **Before writing the first assertion, read the file for the project's test engine and the file
for its assertion library** (a matcher library on JUnit adds the JUnit assertions file, as the rule on report forms
below says). Open the other roles' files where the change calls for them, and no other.

| Role | Decides | Files |
| --- | --- | --- |
| Test engine | The container and the name in the report (§7), parameterized case names, random order (§8) | `java/junit5.md` (JUnit 5 and 6), `java/junit4.md`, `python/pytest.md`, `go/testing.md`, `rust/libtest.md`, `javascript/jest.md`, `javascript/vitest.md`, `javascript/node-test.md` |
| Assertion library | Which call prints the operands, the operand order, where the message goes, grouped assertions, error assertions (§7) | `java/junit5-assertions.md`, `java/junit4-assert.md`, `java/assertj.md`, `java/truth.md`, `java/hamcrest.md`, `go/testify.md`. pytest, Go `testing`, cargo test, Jest, Vitest, and `node:test` are both engine and assertions, and their engine file covers this role |
| Test doubles | How the shapes of §5 and §6 look in the library, what a verification failure prints | `java/mockito.md` |
| Property-based testing | The seed, the reproducer, the explicit example a counterexample becomes (§4) | `java/jetcheck.md` |
| Structural tests | The test on an open set of classes (§4) | `java/archunit.md` |
| Mutation | What the tool's verdicts mean (§1, §10) | `mutation-tools.md`, one table covering every ecosystem |

Which files, in this order:

1. **The repository's instructions name the stack.** A line such as `Tests: JUnit 5 engine, JUnit 5 assertions; Mockito
   for doubles; jetCheck for property-based tests; ArchUnit for structural tests` selects the files, and nothing else is
   opened. Where the line is missing, propose it in one sentence: to the user where the session has one, in the review
   where the task is a review, and in the pull request description otherwise. The proposal edits no file. Write the line
   into the repository's instructions file (`AGENTS.md`, `CLAUDE.md`) only after the user agrees. A change made with no
   user to ask, a change to a repository that somebody else maintains, and a review all stop at the proposal. Where the
   instructions file is generated, as its header or the repository's build shows, the agreed line goes into the source
   the file is generated from. An edit to the output is lost at the next generation. Where the repository has no
   instructions file, ask the user whether to add the line in a new `AGENTS.md`, and create no instructions file
   unasked. A change that finds the line present adds to it only a fact about the harness that the change had to
   establish (§7), under the same condition. The line names the major version where the reference files split by it
   (`junit4.md`, `junit5.md`). Besides the libraries, it may carry a rule that decides how a new test is written, such
   as a library new tests do not use. For a harness that has no reference file here, the project's own or a library's,
   it also says whether one call of the harness reports every mismatch and how it names each case (§7). Maintainers may
   write their tests as if a harness reported every mismatch, or named each case by content, before it does, and accept
   a harder diagnosis until the harness does; the line then says so (§7). It may name the follow-up that asks a harness
   for what it lacks, such as a label (§7). It carries no more: no rationale, and nothing about one test.
2. **Otherwise the imports of the nearest existing test of the same unit decide** (`org.junit.jupiter` against
   `org.junit.Test`, `org.assertj` against `org.junit.jupiter.api.Assertions`), then the build file. §9 already
   requires reading that test. In a repository with more than one test stack, the stack is the module's, not the
   repository's: the nearest test and the module's build file decide, and a stack line in the module's own
   instructions beats one at the root.
3. **The report rules of §7 come from the assertion library's file, never from the engine's.** `assertAll` is
   JUnit's grouping and `assertSoftly` AssertJ's; a project on AssertJ does not get the JUnit form because its engine
   is JUnit. A matcher library on JUnit (Hamcrest, Truth) borrows grouping and throw assertions from the JUnit
   assertions file, so such a project opens both.
4. **A reference is written for the latest minor of the major it names**, and marks no minor of its own. Where the
   project resolves an older minor and a call the reference names does not exist there, use the form that does. The
   compiler says so on the JVM, in Go, and in Rust; pytest, Jest, Vitest, and `node:test` say so at collection or on
   the first run; and the resolved version is one `grep` of the lock or build file away when a call looks new. A
   file covers one major, and where two majors differ in how a test is written they have two files (`junit4.md`,
   `junit5.md`).
5. **A role whose library has no file here** (Spock, Kotest, RSpec, PHPUnit, xUnit.net, GoogleTest, a doubles
   library other than Mockito, a property tool other than jetCheck) still follows the section that names the role.
   Take §7's report rules from the library itself: write one deliberately failing assertion in each form the change
   needs, read what it prints, and keep the form that prints the operands. Do not substitute the nearest file: a
   JUnit form inside an AssertJ test compiles and reports worse.

## 1. The correction that matters most

**A test exists to fail.** Its value is the production change it would catch, and a test that stays green under every
change of the code has established nothing, however many assertions it carries. The writer of the test is usually the
writer of the change, is rewarded when the suite is green, and can reach green by asserting less, by mocking the unit
under test, by computing the expected value with the code under test, or by restating the implementation. Every rule
below therefore says what a reviewer checks, because the letter of a rule can be satisfied by a test worth nothing.

**The test for a test is the change that breaks it, not the run that passes it.** Before writing the body, name the
production change that would make this test fail, and confirm that the change is a bug and not a decision. If the only
thing that would fail the test is a renamed field, a reordered call, or a changed constant, the test guards a decision
and will fire on the next redesign while sleeping through the next bug (§5, the change detector). If nothing you can
name would fail it, do not write it.

Two oracles turn that judgment into evidence, and a reviewer may ask for either:

- **Red on the base commit.** A regression test is observed failing on the code before the fix and passing after it,
  and the pull request carries the evidence: the test in its own commit ahead of the fix, or the pasted failing output
  with its file and line. A test the reviewer has only been told exercises the bug is a claim. Check that the failure
  on the base commit names the bug's symptom, not a missing symbol.
- **A surviving mutant on a changed line.** Where the repository runs a mutation tool, read its verdict as the tool
  defines it: *no coverage* is a missing test; a mutant that does not compile is no information; *survived* on a line
  the change touched is a candidate gap, and the writer settles it. A survivor that changes behavior the
  specification defines is a missing or weak test, and the test is strengthened or added; a survivor that changes no
  observable behavior is equivalent, and is explained in the pull request, since no test is owed to tell two
  equivalent implementations apart; a survivor the writer cannot place is reported as unresolved, not as covered.
  Scope the run to the diff.

**A coverage figure is evidence of neither.** A line can be executed by a test that asserts nothing about it, so
`coverage is 92%` in a pull request answers no question about whether a test can fail. Do not offer it, and do not
demand it as the gate; ask for the red run or the mutation verdict.

## 2. The four readers

A test is read in four situations, and the same line is essential to one reader and noise to another. Every rule
below names the reader it exists for.

| Reader | Situation | Holds |
| --- | --- | --- |
| **T1 Red-build reader** | A test just failed, often in CI, often not their own | The runner's report: the container, the test name, the message, the values, the stack trace; frequently no IDE |
| **T2 Reviewer** | Deciding whether a change is adequately tested | The diff of the code and of the tests |
| **T3 Refactorer** | Changing the implementation with the behavior fixed | A green suite, and the expectation that it stays green |
| **T4 Next author** | Adding a case, a feature, or a fix beside existing tests, or reading them as the examples the documentation lacks | The test directory, and the question of where the new test goes and at which level |

The test, applied to every test and every line in it: **name the reader and what they learn from it.** T1 learns what
broke from the report alone; T2 learns which change the test would catch; T3 learns nothing, because a good test does
not mention them; T4 learns where the next case goes.

## 3. What a change owes in tests

**A change owes no test when it cannot change behavior.** A rename, a move, a formatting pass, a comment, and a
regenerated file whose output is unchanged owe nothing; the pull request says so in one line. A dependency bump, a
regeneration whose output moved, and a build or configuration change are the other case: they can change behavior,
and an unchanged green suite is evidence only over the surface that suite already covers. Name that surface, or test
the behavior the bump was made for. A test written for a change that cannot alter behavior asserts the decision
rather than the behavior, which is §5's change detector.

**Otherwise, choose the smallest level at which the changed behavior is observable through the unit's interface, and
state the choice.** Levels are defined by what a test may touch, not by how much code it covers: a small test runs in
one process with no network, database, file system, sleep, or system property; a medium test may use the local
machine; a large test spans machines. These three names are this skill's. Where the repository says unit,
integration, and end to end, unit maps to small, integration to medium or to a small test with a real in-process
dependency, and end to end to large; choose by the definitions above, and write the repository's own name in the pull
request and in the directory the test lands in. A change owes its first test at the smallest level that can observe
it. It owes a second, larger test where that test establishes a failure mode the smaller one cannot: the wiring
between components, the behavior of a real dependency a fake cannot reproduce, persistence, or a contract that
crosses a process boundary (bytes on a socket, a schema, a message format, a value read from the deployment
environment). The process boundary is the usual case, not the definition. Where a larger test that exercises the
path already exists, name it in the pull request instead of adding one.

**A change made for speed or memory owes a test of the behavior it preserves and a measurement of the improvement.**
Assert that the result and the observable state are what they were, on the inputs the optimization special-cases and
on the one it does not. Measure the improvement where the repository measures: its benchmark job, its allocation or
operation-count check, a deterministic count the test can assert (calls to the backend, bytes copied, allocations
under a tracking allocator). Where none exists, the measurement is a before-and-after figure in the pull request with
the conditions it was taken under. A wall-clock bound in an ordinary functional test is §8's assertion range that
excludes valid outputs, and it fails on a loaded CI runner rather than on a regression.

**A deliberate behavior change updates the tests that encode the old behavior, and names them.** Find them before
writing the new test: they are the ones that fail on the change. Each is either updated, because the behavior it
asserted is the behavior that moved, or kept, because it caught a defect in the change. The pull request names every
test whose expectation moved and the behavior that moved with it. A test edited until the suite is green, with no such
sentence, is §5 arriving through the diff of the tests.

**A change to how the system reads or replaces what an earlier version left behind owes a test or a run that starts
from that state, not only from a fresh install.** The state is whatever the earlier version created and the new one
meets: a configuration file, keys or certificates, a persisted format or schema, a cache, a lock file, Kubernetes
objects that an older chart or `kubectl apply` created. Name what the earlier version leaves behind, where the test
gets a faithful copy of it, and the outcome the change promises: it keeps working, it migrates, or it fails with a
message that names the remedy. A faithful copy is a fixture recorded from the earlier version, or the earlier version
installed first and the change applied over it. A fixture that the new code writes and then reads back is not one,
because it tests the format the change agreed with itself. Where the project decides not to automate a one-time
transition, the change owes the documented remedy, verified by running it on the inherited state.

**A change that replaces a mechanism owes a run of its failures, not only of its success.** A mechanism here is what
brings the system to a state and reports when it cannot: a build target, a wait loop, a client, a deployment step. Two
faults are owed: the one the old mechanism met most often, which its error handling or the CI history shows, and, where
the new one waits in a loop, the fault on which one attempt waits longest. On the second fault, count each attempt at
its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning. Count a
deadline checked before each attempt as overrun by up to one attempt and one sleep. For each fault, name from the old
code how long the old mechanism took to fail and what it printed, run the new one on the same fault, and state both
durations and both outputs in the pull request. Where the new one fails later than the old, it gets a deadline that
bounds the whole wait, last attempt included, at the old one's time to fail; where it prints less, it prints what the
old one printed; either may instead give its reason in the pull request.

The rows below are examples, not a list to match a change against. Write the row a change needs from the rule: name
what the changed behavior is observable through, then ask what a larger test would establish that the small one
cannot.

| Change | First test | Second test | What the reviewer checks |
| --- | --- | --- | --- |
| A bug fix in a private helper | Small, through the caller that reaches the helper, on the input that triggered the bug | None, unless a larger test would establish wiring, a real dependency, or persistence the small test cannot | The test reaches the helper through its caller, not by reflection or widened visibility; the red run on the base commit is in the pull request |
| A new method on a unit's interface | Small, one case per partition and boundary of its inputs (§4), through the method itself | Medium only where the outcome depends on a real dependency a fake cannot reproduce | The partition list against the specification; no mock of a collaborator where a fake exists |
| A change to an error or failure path | Small, on the input that triggers it, asserting the type or the sentinel and the state left behind | None, unless the error crosses a boundary in a form a peer reads | The assertion is on error semantics, not on the message string (§7); the state after the failure is asserted, not only the throw |
| A change to what crosses a process boundary: bytes on a wire, a schema, a message format, a serialized value | Small, feeding recorded or hand-built bytes or records to the reader with no socket or file | Medium, against the real peer or its wire-level fake, because the contract crossed a process boundary | The expected bytes are literals or captures, not produced by the writer under test; the medium test exists or is named |
| A change in a configuration default | Small, asserting the behavior the code shows when nothing is set, through the accessor the rest of the code reads | Medium or large, where the default is read at deployment and the change altered the deployment path | The test asserts the behavior that depends on the default, not that the constant equals itself |
| A change to how state an earlier version created is read or replaced: a file, a key, a schema, a cache, deployed objects | Where code reads the state: small, feeding the reader a copy recorded from the earlier version | Medium or large, installing the earlier version first and the change over it, where the replacement happens at deployment | The copy comes from the earlier version, not from the code under test; the promised outcome is asserted: keeps working, migrates, or fails naming the remedy |

Three questions tell a chosen level from a defaulted one: does the pull request name the level; does the small test
mock the very boundary the change altered, which establishes nothing about that boundary; does an existing larger
test already cover the path. `Covered by the integration tests` with no test name is a claim, not an answer.

## 4. Which inputs

Inputs come from the signature and the specification, never from the branches of the implementation: a partition read
off an `if` in the code tests that the code does what the code does. **Partition the input whose handling the change
touched, not every input the signature has.** The other arguments keep the value the existing tests already use,
unless one of them can influence the changed behavior (another encoding, another mode, a prior state), and then it is
varied too: one case per partition of it that the changed behavior distinguishes, and the reviewer checks that each
such case would fail with the changed behavior wrong for that value alone. The decision table and the transition list
below are scoped the same way, to the conditions and the states the change reached.

This section counts cases, and §7 decides their form. A case is usually a test of its own. §7 says when cases are the
rows of one table, and when a case stands beside its controls in one act. The counts of this section hold in every
form.

- **One case per equivalence partition.** Partition each input into classes the specification treats alike, valid and
  invalid; the classes do not overlap and none is empty. One value stands for its whole class. A second value from
  the same class earns its place only where it is a boundary, a distinct representation (another encoding, a
  different collection shape, a Unicode form), an interaction with another input, or a known regression; otherwise
  it is a redundant case, not a stronger suite. Test each invalid class alone, because two invalid inputs in one call
  mask each other: the first one rejected hides whether the second would have been. Two inputs that one act evaluates
  separately, such as two lines of one linted source, are not one call; §7 says when they share an act.
- **Each boundary and its neighbors.** For an ordered input, test the minimum, the maximum, and the value just outside
  each (two-value analysis); add the value just inside where a wrong operator is plausible, since `x <= 10` written as
  `x == 10` passes 10 and 11 and fails only on 9.
- **A limit set elsewhere on the same work.** Where the change sets or moves a limit and another layer bounds the same
  work (the caller or the wrapper, what the code starts, the environment), two cases are owed: the changed limit set
  just past the other, asserting which one fires and what the user sees, and the defaults, asserting that the inner
  limit fires first. A limit on one operation inside the work, or on work that only overlaps it, is not such a layer.
  For a duration, control the clock (§8) or assert the relation between the configured values where the code reads them,
  rather than waiting the duration out. Where the first case cannot pass because the other limit is fixed outside the
  documented configuration, the defect is in the code, not in the test.
- **A decision table when the outcome depends on a combination of conditions.** One case per feasible column, so the
  happy column is not the only one tested.
- **A state-transition test when the behavior depends on history.** Every valid transition once; each invalid transition
  as a case of its own.
- **The state the system starts from, where the change reads or replaces what an earlier version left behind.** A
  fresh install and the inherited state are two partitions of that input, and a suite whose every run starts clean
  tests one of them. §3 says what the inherited-state case carries.
- **A property-based test for an invariant over a large domain**, where enumeration would list examples forever. It
  costs the T1 reader a reproducer. A failure carries what replays it: the seed or the reproduce blob the framework
  prints, or a seed the test pins where the framework prints none. Each shrunk counterexample the tool ever found
  is added as an explicit example, so that the failure can be rerun by name. Ordinary runs explore fresh inputs; a
  pinned seed is for replaying a failure, not for every run.
- **A test on an open set when the change adds a member to one**: a constant to an enum, an implementation to an
  interface, an entry to a registry, a type to a mapping. The test enumerates the set from the code (`values()`, a
  class-path scan) and asserts the property every member has to satisfy, or compares the set with the second place
  that enumerates it, so it fails on the next author who adds a member and handles it nowhere. Reading the set from
  the code is right here: the set is the input, and the property is still stated by hand, as §5's row *Expected value
  computed by the code under test* asks of the expected value. Where the compiler checks exhaustiveness (`match` on a
  Rust enum, `switch` on a sealed type, a `never` check in TypeScript), rely on it and write no test.

The partition set against the specification is a judgment no tool checks. Make it from the specification and the
existing tests, state it in the pull request, and stop when every partition of the changed input has one case, every
boundary of it has a case, every partition of a varied argument that the changed behavior distinguishes has one, and
every feasible column and transition the change reached has one, counting the tests that already exist. Ask about a
partition only where the specification leaves the expected behavior open.

## 5. A test that cannot fail

These are the shapes a writer optimizing for green produces, and each is visible in the diff. The T2 reader looks for
them first; a mutation run confirms most of them.

| Shape | How it shows in the diff | Repair |
| --- | --- | --- |
| No assertion, or a print of the result in its place | No `assert`, `expect`, or `verify` after the act; a `print` or `console.log` of the value | Assert the value the behavior defines |
| Expected value computed by the code under test, or by a helper that repeats its arithmetic | The expected operand calls production code; a loop builds both sides | A literal or a hand-derived fixture, checked against the specification, not pasted from the code's output |
| Assertion on a value the test itself supplied | The operand is a test-local object also used in setup, with no call on the unit between | Read the value back through the unit's interface |
| The unit under test, or the collaborator the test names, replaced by a mock | The mock target is the symbol the test name or the diff changed; a spy on the unit; a partial mock | Remove the double, or move it below the side effect the test depends on |
| An assertion on the mock | The operand is a configured return value; a `was called` check is the only assertion | Assert the unit's output; delete the assertion on the double. Where the call is the behavior (a notification sent, a row written), verify the recipient and the payload, as §6 allows |
| Passes only because nothing threw | A bare call; `assertDoesNotThrow` alone; `try { … } catch { fail() }` with no assertion after | Assert the returned value or the resulting state. Where completing without an exception is the contract (a second `close()` that used to throw), the test is a regression test: its name says what no longer throws, and the red run on the base commit is its evidence |
| A change detector | An in-order verification chain that mirrors the method body; a constant compared with its own literal; a snapshot of private structure | Test the behavior that depends on the decision: `retried five times and made no sixth attempt`, not `MAX_RETRIES == 5` |
| An assertion weakened until it passes | Equality replaced by not-null, a type check, `contains`, `length > 0`; a widened range or delta | Assert the value. An existence check where the behavior defines a value is a sanity check, not a test |
| A snapshot accepted unread | The snapshot file updated in the same commit as the behavior, with no note on what changed | Read it, name what changed and why, and narrow it to the output the behavior defines |
| A regression test never seen red | No failing run, no test-first commit, no pasted output in the pull request | The red run on the base commit (§1) |
| An assertion that is never executed | The assert is not on the test's straight-line path: behind a condition that is false, in a loop over an empty collection, after an early return, inside a callback nothing invokes, or after a line in the same `try` block that throws first, with a `catch` that swallows it | Move the assertion to the top level of the test, or assert the condition that was supposed to hold before it (the collection is not empty, the callback ran); delete the swallowing `catch`, or assert on the exception |

Each repair can be gamed in turn, and the reviewer checks the second step too: an assertion added to satisfy the row
*No assertion, or a print of the result in its place* can be a sanity check (*An assertion weakened until it passes*);
a literal added to satisfy *Expected value computed by the code under test* can be the pasted output of the code
under test, so the reviewer derives the value from the specification or by hand; a mock moved one level down can
still swallow the side effect the test depends on, so the reviewer lists the side effects the double drops.

## 6. Keeping the test green across a refactoring

The T3 reader changes the implementation with the behavior fixed and expects no test to go red. A test that fails on a
pure refactoring found nothing and cost them a fix; a refactoring pull request that edits tests is the moment the
change detectors of §5 show themselves, so flag every test it touches and examine it.

- **Test through the unit's interface, at the boundary the project draws.** That boundary is the stable behavioral
  interface the rest of the code uses, public or package-internal; it is not language-level visibility. A private
  helper is tested through the caller that reaches it; a focused internal test is right where the caller's setup is
  disproportionate or hides the failure, as long as the name is already an interface for a production reason:
  production code in another file or module calls it, the module exports it, or the neighboring tests of sibling
  units bind at the same level. A name only the test would reach is not one, whatever it is called. Never widen
  production visibility, and never add an export for a test. A test bound to an incidental name, by reflection, a
  test-only export, a widened visibility annotation, or a `_private` call, breaks on every rename.
- **Verify state, not interactions.** Assert the return value or the observable state. Verify a call only where the
  call is the behavior: a state-changing call to a collaborator outside the unit, such as a message sent or a row
  written. Verifying that a query was made is redundant and brittle, because the code can call the right method and do
  the wrong thing with the result. Absence, count, and order are verified where the contract defines them: rejected
  input causes no outbound call; a cache hit is established by the backend seeing one call, not by the second read
  returning the right value; the notification is sent after the commit, not before. `verifyNoMoreInteractions` over
  every collaborator and an `InOrder` over an incidental sequence pin the mechanism instead, and fail on the next
  refactoring.
- **Prefer the real dependency; then a fake; then a stub; and interaction verification only where the interaction
  is the contract**: an outbound command to an unmanaged out-of-process dependency, or a call the behavior
  promises to avoid. Leave the real thing only where it is slow, non-deterministic, or cannot be constructed
  in the test. A fake is a working implementation with a shortcut (an in-memory store); a stub returns canned values. A
  mock of an in-process collaborator tests a fiction. `Unavoidable` is a claim: the reviewer asks which of the three
  reasons applies, and which side effects the double drops.
- **Do not mock types you do not own.** A mock of a library class encodes today's assumption about the library, and
  the test keeps passing after the library changes its answer. Wrap the type and fake the wrapper, or use the real
  implementation.
- **Assert the fields the behavior defines.** Compare a whole value only where the whole value is the behavior, such as
  a pure function's result, and keep at most one whole-equality test per common case. Whole-object equality on an
  entity fails the day an unrelated field is added.
- **No logic on the path to an assertion.** No condition that decides whether an assertion runs, no loop or computed
  string that produces the expected value. A condition that *is* the comparison (`if got != want { t.Errorf(…) }`) is
  the assertion, and stays. A test with logic can be wrong in the same way as the code: an expected URL built by
  concatenation hides the double slash the literal would show. A loop that feeds a table of cases to `t.Run` or a
  parameterized runner is the runner, not logic: each row still carries its expected value as a literal.
- **Test the contract your code makes at its boundary, not the framework's mechanics.** That a router invoked a
  registered handler is the framework's test. A constructor, a getter, or a forwarding method earns a test only where
  it validates, defaults, derives, or causes a side effect.
- **Production code carries no test-only method.** A `reset()` that only tests call is test logic in production and a
  hook for shared state (§8). Cleanup lives in test utilities.

## 7. The failure report

A failing test is read as a bug report by someone holding only the runner's output. Four things write that report,
and each fact belongs in exactly one of them. Decide what each carries before writing the next.

| Part | Carries | Not |
| --- | --- | --- |
| **The container** (class, module path, `describe` block, parent test) | The unit under test and the condition every test in it shares | A file name; a fact true of one test |
| **The test name** (method, subtest, `it` string, parameterized case id) | The scenario and the expected outcome, so the failure line reads as a sentence: `a negative count is refused`. A test that holds a case with its controls states the rule they establish, and the case's partition where the rule has several tests: `a type variable is rejected only when its declared bound admits null` | A location (`testEnsureBytes`), an ordinal (`case 3`), an issue number, `and` or `but` joining the outcomes of two inputs or two scenarios (`rejects a negative count and accepts zero`) |
| **The assertion** | The values: got and want, printed by an assertion built to print them, in the operand order the framework labels | A boolean wrapped around a comparison, which prints `true` and `false` or the expression text |
| **The message** | The function and the input where the assertion cannot print them: `ensureBytes(-2147483648)` | The scenario the name states; the values the assertion prints; `failed` |

The name is printed in the report; the comment above the test is read only once someone opens the file. So the
comment may repeat the rule the message states, and the message may not repeat the name.

- **Use the assertion that prints the operands.** `assertEquals(expected, actual)` prints both; `assertTrue(expected
  == actual)` prints `expected: <true> but was: <false>`, with or without a message, and leaves the reader to
  reverse-engineer the values from a stack trace. The same holds for `assert!(a == b)`, `assert.ok(a === b)`, and a
  boolean computed one line before a bare `assert ok`. A boolean assertion on a method that returns a boolean is
  right: it prints what there is to print.
- **Keep the framework's operand order**, so the labels are right: got before want in Go; expected before actual in
  JUnit and testify; the actual value first in Hamcrest (`assertThat(actual, is(expected))`), AssertJ, Truth, Jest,
  Vitest, and `node:assert`. A swapped pair prints the bug as the expectation. The references carry the order per
  framework.
- **A parameterized case carries a name that identifies it.** An index alone is a location, and two cases with one
  name hide each other. Name the case by its condition (`minus one`, `empty list`), not its ordinal; whether the names
  are unique is checked by running the suite and reading the ids.
- **Several assertions on one behavior report together.** `assertAll`, `expect.soft`, `t.Error`, and `EXPECT_*` show
  every failed assertion in one run; a hard abort (`t.Fatal`, `require`, `ASSERT_*`) is for the point after which
  continuing is meaningless, such as a nil result the next line dereferences.
- **Compare error semantics, not message strings.** Assert the exception type, the sentinel, or the code; match a
  message only on the part the behavior defines. A pinned message is a change detector for wording.
- **A wait that fails reports what it waited for and the last state it saw.** `Timed out after 60 s waiting for the
  pod to enter Running; last state Pending` is a report; `Timeout` is not.
- **One behavior per test.** The signal for a second behavior is an act after an assert: after asserting the output of
  one call on the unit, the test calls the unit again. Several assertions on the fields of one result are one behavior;
  a second call on an unrelated input is a second scenario, whose failure masks the first and whose name cannot say
  both. Split it, or parameterize. Where the relation between the calls is the behavior (the second call is a no-op, the
  second read is served from the cache, the retry succeeds, one transition of §4's state machine), the calls are one
  scenario and the name says which relation it establishes. The reviewer checks that the test fails when the claimed
  relation is violated: a cache test that also passes when the backend is queried twice, or an idempotency test that
  also passes when the second call changes the state, has established nothing. Several cases share one test only in
  the forms the next bullet allows.
- **Related cases.** Cases that differ in one value or one clause, a positive and a negative case, the neighbors of a
  boundary, the columns of a decision table, the partitions a fix moves, are written under four principles. Three
  words carry them. An *act* is one call on the unit, or one run of a harness over one input: one parse, one request,
  one compilation of one source, one validation of one batch. A loop over rows inside one test is one act per row. A
  *case* is an input with the outcome the test establishes for it; §4 counts the cases, and a run on the base commit
  (§1) shows which inputs the change moves. A *control* is an input that differs from a case in one respect and has
  the opposite outcome, and whose expectation holds on the base commit (with the check absent, where the change adds
  one). It shows that the case's outcome follows from the condition and not from the setup. In a fix that removes a
  false report, the case is the input that falls silent and its controls are the inputs that still report.

Two facts about an act belong to the harness, not to the test: whether one act reports every mismatch or stops at the
first, and whether it names a mismatch by content (a label, the source line, the expected text) or by position (a line
number, an index), for every kind of mismatch the test can produce. Learn them once per harness. The reference file says
them for a library this skill covers; the stack line of the repository's instructions (§0) or the harness's
documentation says them for any other. Where none says, break two cases on purpose and read what the report names, or
cite the harness's source by file and line, and propose the answer for the stack line under §0's condition. The
instructions may accept a form ahead of the harness, tests written as if it reported every mismatch or named each case,
and every principle below then takes the line's answer. The change then proposes nothing about the harness for what the
line accepts: no issue, no change, and no new stack line. A writer's preference for fewer tests is not such a line, and
neither is the shape of the neighboring tests. A test that asserts on the result of one act itself has no such fact to
learn: it uses the grouped form that reports every failure (*Several assertions on one behavior report together*), each
with a message that names its case where the assertion cannot, or, where the library has none, one comparison of the
whole result reduced to the fields the behavior defines (§6). Where the behavior defines no order, it is compared as a
sorted list or a multiset, so that a duplicated entry still fails; a set fits only where the behavior leaves the count
of each entry open (§8). The reference file names the runner option that prints a long comparison whole.

  1. **Each case fails on its own, under a name of its own.** A failure of one case hides no other case, and the report
     names the failed case without the file. Cases that are separate acts are separate tests, the rows of one
     parameterized test, or subtests under one parent, and the runner names each. A loop inside one test hands each row
     to the runner as its own case, or asserts with a call that continues and names the row in its message
     (`t.Errorf("parse(%q) = %v, want %v", …)`); an assertion that stops the test hides the rows after the first
     failure, and no loop uses one. Cases that one act evaluates share that act only where it reports every mismatch and
     names each by content; then the cases of one rule may share one test, named for the rule, and cases of different
     rules are separate tests. Otherwise one act holds one case with its controls, and a second case of the same rule is
     a second test whose name adds the case's partition. A case and its controls count as one case: a control that fails
     shows the case's setup wrong, so one hiding the other loses nothing. Where the act names a case only by position
     for some kind of mismatch, give each case a label where the harness offers one. Where it offers none, the test's
     name is the only label, and the pull request names the label as a follow-up: a change to the harness where its
     source is in the repository, an issue against the library otherwise, checked against its tracker. Recording that
     the harness offers no label is not that proposal. Where the stack line already names the follow-up, or accepts the
     tests as if the harness named each case, the pull request proposes nothing. A name that joins the outcomes of two
     inputs with `and` or `but` names two tests. The reviewer checks: with two cases of the test broken, the report
     names both, or the test holds one case; the two facts of the harness are cited from the reference, the stack line,
     a run, or the harness's source; a form ahead of the harness is backed by the instructions and not by the writer or
     the neighbors; every case a report names only by position carries a label or is proposed one.
  2. **The reader sees each input whole, and the difference between two cases on one line.** Write what related cases
     share once: in one act's input where principle 3 puts the cases there; in a helper beside the tests that takes the
     varying value; as the rows of one table; or in the engine's per-test fixture, for the part no expectation depends
     on (§8, §9). Repeat a setup only where a reader takes it in without comparing two bodies, as §12's *Three behaviors
     in one test* repeats one deposit; a document or a source of several lines is not that short, whether one line
     differs or many, since copies of it state the difference nowhere and drift apart. A new helper that builds what an
     existing helper builds, the same client, fixture, or document with a few settings or return values different, is
     the copy one level up, however many lines differ: give the existing helper the differences as arguments or options,
     have both callers use one body, and keep the existing tests' expectations (§9). Those arguments are settings and
     values of the object the helper builds; a source or a document the expectation depends on stays out of them, and
     the rest of this principle says what a helper may take there. A helper that builds a textual input takes a value
     the input's grammar has a slot for (`configWithTimeout("-1")`, one literal in a query or a request body), sets or
     omits one key of a record (`orderWithout("address")`), or wraps one whole fragment the test writes out in fixed
     text no expectation depends on (`lintInMethod(body)`). It never assembles the input from two or more pieces of
     syntax, and never splices a piece into text the expectation depends on: a query built from clauses, or a source
     built from a type parameter list, a statement, and a marker, shows the reader the input only after the helper has
     run. Cases that differ in the structure of the input each write it out whole, or stand side by side in one act's
     input under principle 3; the copy is the price of an input the reader sees whole. An example-based case carries its
     input and its outcome as literals; a property-based test shows its generator and its property, and its failure
     carries the reproducer (§4). The reviewer checks: no two cases have to be compared line by line to find what
     differs; every line the expectation depends on is in the test body in one piece; every argument of a helper that
     builds an input is a value, one key of a record, or the one whole fragment the helper wraps; no two helpers in the
     file build the same thing with a few lines different.
  3. **A case that expects nothing stands with a control that expects something.** Silence establishes nothing on its
     own, since it may come from the setup rather than from the rule. A silent case (nothing rejected, nothing
     reported) has a nearest control that reports, and the two share one act's input where the unit evaluates several
     inputs in one act and each on its own; otherwise they reach their setup through one helper. An act evaluates its
     inputs on their own where each has the outcome it would have alone: an atomic batch that rolls back the valid
     record with the rejected one does not, and neither does a compilation where one declaration changes what the
     compiler infers for the next; there the inputs are separate cases. Where the unit takes one input per act (a
     parser, a statement sent to a database), the case and its control are separate acts, and principle 1 places
     them. A control is not a redundant case: §4's rule on a second value from one class does not reach an input whose
     expectation holds on the base commit, and a rewrite keeps every such input. A new case joins an existing test
     only where every input of that test is a control of the new case, with the existing expectations unchanged; a
     test that already holds a case of its own takes no second case under an act that stops at the first mismatch
     (principle 1), and the new test carries controls of its own. The reviewer checks: every control differs from its
     case in one respect and its expectation holds on the base commit; with the other inputs removed from the act,
     each expectation still holds; no input whose expectation held on the base was dropped by a rewrite.
  4. **The form follows the assertions.** Cases that run the same assertions are the rows of one table, the arguments
     of one parameterized test, or separate tests on one helper, and the file's neighbors choose among these (§9).
     Cases that need different assertions, one expecting a throw and one a returned value, are separate tests or
     subtests on one helper, or one table for each kind: a row field that selects the assertion is the condition that
     decides whether an assertion runs (§6). A table whose column can state only a weaker expectation than the case
     has, such as a boolean that means some error was returned, does not take that case; the case goes beside the
     table, and the table keeps its rows and its assertions (§9). The reviewer checks: no row field or flag selects
     which assertion a case runs; no case joined a table that asserts less than the case needs.

  Where a form the harness already offers reports cases apart (a subtest or a parameterized case for separate acts, a
  grouped assertion over the result of one act), use it and propose nothing; only a limitation no offered form removes
  earns the follow-up of principle 1. The task files nothing.

## 8. Determinism

A flaky test is neither retried until green nor deleted; it is diagnosed, and the code under test is inspected
before the test is. Each cause below has one fix, and every cause but the last is visible in the file.

| Cause | In the file | Fix |
| --- | --- | --- |
| Waiting on a fixed delay | `sleep`, `Thread.sleep`, `setTimeout` used as a wait | Poll or await the condition, with the wait message of §7 |
| Shared mutable state | A static or class-level field a test writes; a fixture mutated in place; rows or files left behind | A per-test fixture; teardown; the random-order run below |
| The wall clock | `now()`, `Date()`, `time.Now()` read by the code under test | Inject the clock |
| Unseeded randomness | `random()` with no seed, in the test or the code | Inject or fix the seed, and print it on failure |
| The network or the platform | A real host name; a port; a locale, timezone, or path separator assumed | Fake the endpoint; pin the locale and timezone; build paths |
| Iteration order of an unordered collection | A `set` or hash map compared as a sequence | Sort before comparing; compare as a set only where the behavior leaves the count of each element open, since a set passes a duplicate |
| Exact floating-point equality | `==` on a computed float | Compare within a tolerance the specification allows |
| An assertion range that excludes valid outputs | `elapsed < 100ms`; a bound tighter than the specification | Widen to the specification's range, or assert the ordering rather than the duration |
| Order dependence | Not always visible | Run the suite in random order with the seed printed; fix by removing the shared state, never by pinning the order |

## 9. Organization and test data

- **DAMP over DRY.** The values an assertion depends on, the input that varies between cases and the expected value,
  appear in the test body, where the reader can check the test by inspection, since tests have no tests of their own. A
  property-based test shows its generator and its property there instead (§7). A value hidden in `setUp`, in a loop, or
  in a file the test reads without showing is a mystery guest. Helpers and per-test fixtures construct value objects and
  infrastructure, and the part that related cases share (a request skeleton, a fixture record, a document with one
  varying value) is infrastructure. Where it is too long to repeat, it is written once, in one of the forms §7 lists:
  one act's input that holds the cases, a helper that takes the varying value, a table, or the engine's fixture. What
  varies between the cases stays in the body: the one value where the cases differ in a value, and the whole input where
  they differ in its structure, whatever kind of text the input is (§7). A helper that hides the input or the
  expectation is the mystery guest; one that hides the incidental part is not. A constant the expectation depends on is
  not incidental: the balance of 5 that makes a withdrawal of 6 fail stays visible, as an argument or in the helper's
  name, `accountWithBalance(5)`. A validation helper asserts one conceptual fact.
- **A new test takes the shape of its neighbors.** Where the file writes one case per method, several cases in one
  source, or rows of a table, the new test does the same, since a file with two shapes is read twice. Where the
  neighbors' shape breaks §7, the skill wins: the new test takes the form §7 asks for, and the pull request names the
  principle. The usual such shapes are several cases in one act that stops at the first mismatch, a loop whose
  assertion stops at the first failing row or whose report does not name the row, a long setup copied into every test,
  and a silent case kept apart from its control. The neighbors' shape is not a stack line that accepts a form ahead of
  the harness (§7). The neighbors stay as they are unless the task is to rewrite them, with one exception: the existing
  test of the same rule. The new case joins it where §7's principle 3 lets the two share an act, or through a helper
  both now call, with the existing expectations unchanged and the name restated for the rule; otherwise the new test
  stands beside it and shares its setup through that helper. A reference file may name the ecosystem's idiom for a
  table and say which new cases join it; any other case goes beside the table in the smallest form that asserts what
  §5 to §7 ask, and the table keeps its rows.
- **A new test uses the helpers the file already has.** Read the helpers of the file, and of the package's shared test
  utilities, before writing one. Where an existing helper builds the same setup except for some values, settings, or
  return values, give it those as arguments or options and have the old callers keep calling it, so that the existing
  tests stay as they are. An argument is a setting or a value, never a piece of a source or a document the expectation
  depends on (§7). Two helpers that build the same thing with a few lines different are the copied setup of §7 one level
  up, however many lines differ: the reader compares the bodies to learn which one a test needs. This holds for a helper
  the change itself added beside an existing one. A helper that assembles an input from pieces of syntax (§7) is neither
  called by the new test nor copied: the new test writes its input out whole, leaves that helper and its callers as they
  are, and the pull request says so.
- **A new test goes beside the nearest existing test of the unit it exercises**, in the file or directory named for
  the code under test, not in a file named for the ticket or the author. A test class splits when its fixture no
  longer serves every test in it; a fixture with fields only some tests use is the signal.
- **Arrange, act, assert**, in that order, once. The act is the call on the unit, or the sequence of calls whose
  relation is the behavior (§7); §7's one-behavior rule follows from it.

## 10. What you can decide from the diff, and what needs a run

The rules above fall into four buckets, and a review says which bucket each finding sits in.

| Bucket | Rules | What it takes |
| --- | --- | --- |
| **From the diff** | The shapes of §5; the robustness rules of §6; the report rules of §7; the file-visible causes of §8; placement and DAMP of §9; the boundary cases of §4 | Reading the test file and the diff |
| **A run of the suite, or a citation of the harness** | Red on the base commit; the random-order run; the run that starts from the state an earlier version left behind, or the run of the documented remedy on it, where no test starts from it (§3); the runs of a replaced mechanism's failures on its replacement, with both durations and outputs (§3); the other limits on the work a changed limit bounds, each cited by the file and line that sets it (§4); the uniqueness of parameterized names; a property test's reproducer; which inputs of a test are cases and which are controls, settled on the base commit (§7); whether one act reports every mismatch and names each case by content, for each kind of mismatch, where no reference, stack line, or documentation of the harness records it: the run with two cases broken, or the harness's source cited by file and line | A run you make and whose output you paste, or the file and line you cite |
| **A tool's verdict** | The mutation verdict, read as the tool defines it; coverage as the non-signal it is | The tool's own report, scoped to the diff |
| **A judgment** | The partition set against the specification; the three reasons to leave the real dependency; whether a flaky fix belongs in the code; whether a surviving mutant is equivalent; the level choice of §3; whether the cases of one test belong to one rule, and whether one act evaluates each of its inputs on its own (§7) | Made from the specification, the code, and the repository's conventions, and stated in the pull request in a sentence each. A question only where an unresolved ambiguity would change the expected behavior, the scope, or the test strategy. A surviving mutant is a candidate gap the writer settles: a missing or weak test where it changes behavior the specification defines, an equivalent mutant explained in the pull request where it does not, and an unresolved one reported as such |

## 11. Review checklist

Run this over a test you wrote or one you are reviewing.

- Which production change would make this test fail, and is it a bug rather than a decision (§1)?
- For a regression test: was it seen red on the base commit, and does the pull request show it (§1)?
- Can the change alter behavior at all? If not, does the pull request say so; if it is a dependency bump, a
  regeneration, or a build change, does the pull request name the surface the green suite covers (§3)?
- For a change made for speed or memory, is the behavior preserved asserted, is the improvement measured where the
  repository measures or reported with its conditions, and is no wall-clock bound in a functional test (§3)?
- Is the level named, and is it the smallest at which the behavior is observable through the unit's interface (§3)?
- Is every existing test whose expectation moved named, with the behavior that moved with it (§3)?
- Does a small test mock the boundary the change altered (§3)?
- Where the change reads or replaces state an earlier version left behind, does a test or a run start from a copy
  taken from that version, with the outcome named: keeps working, migrates, or fails naming the remedy? Where the
  project does not automate the transition, is the documented remedy shown run on that state (§3, §4)?
- Where the change replaces a mechanism, are the fault the old one met most often and, for a loop, the fault on which
  one attempt waits longest run on the new one, each attempt counted at its call's own timeout and a deadline with its
  overrun (§3)?
- Does the pull request state both durations and both outputs, and does a later failure get a deadline that holds at
  the old time to fail, last attempt included, and a quieter one the old output back, or a reason (§3)?
- Is there one case per partition, as a test of its own or in a form §7 allows, each invalid partition alone, and a
  case at each boundary and its neighbors (§4)?
- Where the change sets or moves a limit, is there a case just past each other limit on the same work, and one showing
  that the inner limit fires first at the defaults (§4)?
- Where another argument can influence the changed behavior, is it varied, one case per partition the behavior
  distinguishes, and would each fail with the changed behavior wrong for that value alone (§4)?
- Does the change add a member to an open set, and does a test enumerate the set from the code (§4)?
- Do the partitions come from the specification, or from the branches of the code (§4)?
- Any expected value computed by the code under test, or pasted from its output (§5)?
- Any assertion on a value the test supplied, or on the mock where the call is not the behavior (§5)?
- Is the unit under test, or the collaborator the test names, replaced by a double (§5)?
- Any test whose only failure is an exception, where the contract defines a result, or whose assertion was weakened
  to pass (§5)?
- Any verification of a query, of call order, or of `no more interactions` that the contract does not define (§6)?
- Any private name reached by reflection, a test-only export, or widened visibility (§6)?
- Any mock of a type the repository does not own (§6)?
- Any loop or concatenation that produces the expected value, or condition that decides whether an assertion runs (§6)?
- Does the test name state the scenario and the outcome, or a location, or the outcomes of two inputs or scenarios
  joined by `and` or `but` (§7)?
- Does the assertion print the operands, in the framework's order (§7)?
- Do the grouping, error, and message forms come from the assertion library's reference, not the engine's (§0)?
- Where the repository's instructions carry no stack line, was the line proposed in one sentence, to the user, in the
  review, or in the pull request (§0)? Was an instructions file edited only after the user agreed, in its source where
  the file is generated, and was none created unasked (§0)?
- Does the message repeat the name or the values, or say only `failed` (§7)?
- Is there an act after an assert that starts an unrelated scenario (§7)?
- Does each case fail on its own, under its own name: is every case that is a separate act a test, a row, or a subtest,
  or under a continuing assertion that names the row; do cases share one act only where it reports every mismatch and
  names each by content, cited from the reference, the stack line, a run, or the harness's source; and where the tests
  are written as if the harness did either before it does, does the stack line say so (§7)?
- Is a case kept with its controls and counted as one case, and does every control differ from its case in one
  respect, with an expectation that holds on the base commit (§7)?
- Does a silent case share an act, or a helper, with a control that reports, and does each expectation of a shared act
  hold with the other inputs removed (§7)?
- Does the reader see each input whole and the difference on one line: no two cases compared line by line; every line
  the expectation depends on in the body in one piece; every argument of a helper that builds an input a value, one
  key of a record, or the one whole fragment it wraps; input and outcome as literals in an example-based case, and the
  generator and the property in a property-based one (§7)?
- Does a row field or a flag select which assertion runs, or did a case join a table that asserts less than it needs
  (§7)?
- Where the act names a case only by position, does each case carry a label the harness prints, or does the pull
  request propose the label as the follow-up, unless the stack line already names it (§7)?
- Did a rewrite drop an input whose expectation held on the base commit (§7)?
- Any sleep, wall-clock read, unseeded random, real host, or unordered collection compared as a sequence (§8)?
- Any expected value hidden in a fixture, a helper, or a file (§9)?
- Is the new test beside the existing tests of the same unit, in the shape of its neighbors unless that shape breaks
  §7, joined to the existing test of the same rule where §7 lets them share an act or a helper, and on the file's
  helpers rather than on a new one that builds what an existing one builds with a few lines different (§9)?
- For each finding: which of the four buckets, and what settles it there: the diff, a run or a citation of the
  harness, the tool's report, or a judgment stated in a sentence (§10)?

## 12. Worked examples

### A mirror assertion

**Before**: the expected value is produced by the function under test, so the assertion holds whatever the function
does.

```java
@Test
void buildsTagQuery() {
    String expected = SearchQuery.build(Map.of("tag", "urgent"));
    assertEquals(expected, SearchQuery.build(Map.of("tag", "urgent")));
}
```

**After**: the expected value is a literal derived from the specification, the name states the scenario and the
outcome, and the assertion prints both operands when it fails.

```java
@Test
void aTagFilterRendersAsAQuotedTagClause() {
    assertEquals("tag:\"urgent\"", SearchQuery.build(Map.of("tag", "urgent")));
}
```

The production change that fails the second test is any change to how a tag renders. Nothing fails the first.

### Three behaviors in one test

**Before**: three scenarios, one name, and the second failure masked by the first.

```java
@Test
void withdraw() {
    account.deposit(usd(5));
    assertEquals(usd(5), account.withdraw(usd(5)));
    assertThrows(InsufficientFundsException.class, () -> account.withdraw(usd(1)));
    account.setOverdraftLimit(usd(1));
    assertEquals(usd(1), account.withdraw(usd(1)));
}
```

**After**: an act after an assert marked each split.

```java
@Test
void canWithdrawWithinBalance() {
    account.deposit(usd(5));
    assertEquals(usd(5), account.withdraw(usd(5)));
}

@Test
void cannotOverdrawWithoutALimit() {
    account.deposit(usd(5));
    assertThrows(InsufficientFundsException.class, () -> account.withdraw(usd(6)));
}

@Test
void canOverdrawUpToTheLimit() {
    account.deposit(usd(5));
    account.setOverdraftLimit(usd(1));
    assertEquals(usd(6), account.withdraw(usd(6)));
}
```

Each name now reads as a finding in the report, and a failure in the third leaves the first two green.

### Two cases that share a long setup

**Before**: two tests, the same document in each, one line different, and the difference stated nowhere.

```java
@Test
void aNegativeTimeoutIsRefused() {
    String config = """
        server:
          host: localhost
          port: 8080
          timeout: -1
        logging:
          level: info
        """;
    assertThrows(ConfigException.class, () -> Config.parse(config));
}

@Test
void aZeroTimeoutIsAccepted() {
    String config = """
        server:
          host: localhost
          port: 8080
          timeout: 0
        logging:
          level: info
        """;
    assertEquals(Duration.ZERO, Config.parse(config).timeout());
}
```

**After**: the document is built once, the varying value is the helper's argument, and each case carries its name, its
input, and its expected outcome on one line. The outcomes differ in kind, one throws and one returns, so the cases are
two methods. Cases that assert the same way may instead be the arguments of one parameterized test, and the file's
neighbors choose (§9).

```java
private static String configWithTimeout(String timeout) {
    return """
        server:
          host: localhost
          port: 8080
          timeout: %s
        logging:
          level: info
        """.formatted(timeout);
}

@Test
void aNegativeTimeoutIsRefused() {
    assertThrows(ConfigException.class, () -> Config.parse(configWithTimeout("-1")));
}

@Test
void aZeroTimeoutIsAccepted() {
    assertEquals(Duration.ZERO, Config.parse(configWithTimeout("0")).timeout());
}
```

The reviewer reads `-1` against `0` without comparing documents, a change to the document touches one place, and the
report still names each case.

### A case and its control in one act

The harness lints one source and matches each `// expect:` marker against a finding on the next line. A finding on a
line with no marker fails the test too, so a line without a marker expects no finding. The harness stops at the first
marker without a finding and names it by line number, and it names an unexpected finding by line number too. It offers
no label for a marker, so the report carries the test's name and a line. The repository's stack line records these facts
and names the issue that asks the harness for a label, so the pull request does not propose the label again (§7).

**Before**: the case and its control are two tests, and each carries its own copy of the class. The silent test
establishes the rule only while the reporting one fires on the same source, and nothing keeps the two sources the same.
One lint run could evaluate both, so they join whatever the length of the class (§7).

```java
@Test
void anUnusedLocalIsReported() {
    lint("""
        class Example {
          void run(int used) {
            // expect: unused-variable
            int unused = 1;
            System.out.println(used);
          }
        }
        """);
}

@Test
void aLocalThatIsReadIsNotReported() {
    lint("""
        class Example {
          void run(int used) {
            int read = 1;
            System.out.println(used);
            System.out.println(read);
          }
        }
        """);
}
```

**After**: one source holds the case beside its control, the name states the rule, and the reader sees the whole
program. A rule about fields would be a second test, since this act stops at the first mismatch.

```java
@Test
void aLocalIsReportedOnlyWhenNothingReadsIt() {
    lint("""
        class Example {
          void run(int used) {
            // expect: unused-variable
            int unused = 1;
            int read = 1;
            System.out.println(used);
            System.out.println(read);
          }
        }
        """);
}
```

A helper `lintLocal(declaration, marker)` would also remove the copy, and it would hide the program behind a template:
it assembles the source from two pieces of syntax, and the reader never sees the program whole.

### A report that says nothing

**Before**: the container is a file, the name is a location, the assertion prints `true` and `false`, and the message
repeats the name.

```java
class EnsureBytesTest {
    @Test
    void testEnsureBytes() {
        assertTrue(stream.ensureBytes(-1) == 0, "testEnsureBytes failed");
    }
}
```

**After**: each fact in its slot. The failure line reads `PGStreamTest > aNegativeCountIsRefused` followed by
`ensureBytes(-1) ==> expected: <0> but was: <-1>`, and the reader knows the unit, the scenario, the input, and both
values without opening the file.

```java
class PGStreamTest {
    @Test
    void aNegativeCountIsRefused() {
        assertEquals(0, stream.ensureBytes(-1), "ensureBytes(-1)");
    }
}
```
~~~~~

### The diff

~~~~~diff
diff --git a/agent-packages/final-review/.apm/skills/final-review/SKILL.md b/agent-packages/final-review/.apm/skills/final-review/SKILL.md
index 516beede..c3a287b6 100644
--- a/agent-packages/final-review/.apm/skills/final-review/SKILL.md
+++ b/agent-packages/final-review/.apm/skills/final-review/SKILL.md
@@ -99,13 +99,14 @@ the new one. A value that means something else there, or makes it ask for someth
 finding. The request is a setting of the new consumer's own, or a run with that value.
 
 Where the change replaces a mechanism (a build target, a wait, a client, a deployment step), say from the old code and
-the new how long each takes to fail and what each prints, on two faults: the one the old mechanism met most often (a
-missing image, a peer that does not answer, a wrong credential), which its error handling or the CI history shows, and,
-where the new mechanism waits in a loop, the fault on which one attempt waits longest. A loop takes its number of
-attempts times the sum of the longest attempt and the sleep after it, and an attempt can wait as long as its command's
-own timeout, the default where no flag sets one. A replacement that fails later or prints less, with no sentence in the
-change that accepts it, is a finding. The request is a run of that fault on the new mechanism, with its duration and its
-output, or a bound on the wait.
+the new how long each takes to fail and what each prints, on two faults: the one the old mechanism met most often, which
+its error handling or the CI history shows, and, where the new mechanism waits in a loop, the fault on which one attempt
+waits longest. On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a
+call with no timeout as never returning. Count a deadline checked before each attempt as overrun by up to one attempt
+and one sleep. A replacement that fails later or prints less, with no sentence in the change that accepts it, is a
+finding. The request is a run of that fault on the new mechanism, with its duration and its output. For a later failure,
+the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for
+a quieter one, the old output.
 
 Where the change sets, exposes, or moves a limit, list the other limits on the same work: in whatever starts or wraps
 this code, in what this code starts, and in the environment, each with the place that sets it (a documented setting, a
~~~~~

## Change 3

### `SKILL.md` after the change

~~~~~markdown
---
name: problem-report-authoring
description: >-
  Load before writing or reviewing a report of a problem someone else has to act on: a bug report or
  issue in any tracker (GitHub, GitLab, Jira, a team's own backlog) or on a mailing list, a feature
  or change request, a question when you are not sure it is a defect, a vendor support ticket, a
  comment on an existing report, or a short problem message to a colleague. A session that
  reproduced something reaches this point when asked to write it up, file it, or tell the team. Also
  load for "review this draft", "is this ready to file", and before `gh issue create`, `glab issue
  create`, or a Jira create screen. Governs what the report establishes before its first sentence,
  what each slot carries, how evidence is attributed, the test an expected-behavior block must pass,
  and the reports that pass every rule and are still useless. Not
  for a commit message or pull request description (change-description-authoring), a docs page
  (docs-page-authoring), or the regression test (test-authoring).
---

# Authoring a problem report

This skill governs **what a problem report establishes before it is written, what each part of it
carries, and how a reviewer detects a bad one without the author present**. Wording, tense, sentence
length, and dialect belong to the developer-style skill of the language the report is written in
(`english-developer-style` for English); load it too.

The artifacts under it share one structure: a bug report, a feature or change request, a question
where you are not sure the behavior is a defect, a support ticket to a vendor, and a short problem
message to a colleague. The channel can be any tracker, a forum, a support portal, or a mailing list,
and the project can be someone else's or your own: the person who picks the report up months from now
knows no more than a stranger would. What differs between them is length, what may be left unsaid,
which rules lapse, and the slots each genre adds: the opening and the slots of a request are in
`references/request-genre.md`, the question and the support ticket in
`references/question-and-support-ticket.md`, the colleague message in `references/colleague-message.md`,
and what a team's own backlog reduces in `references/project-conventions.md`. The head of §11 says
which checks each genre owes.

**The form you already know is the wrong one.** A change description is written for a reader who
holds the diff: it names the symptom and moves at once to the mechanism and the fix, inside a
project both of you work on. A triager holds no diff, your cause is a guess, and the fix is the
project's to choose, so that shape produces a report that opens inside the target project's
internals and argues for a patch. Writing a report in the shape of a pull request description is the
failure this skill exists to prevent.

## 1. The readers

Every rule below names the reader it exists for. A sentence that answers none of their questions
belongs somewhere else.

| Reader | Holds | Asks |
| --- | --- | --- |
| **R1 Triager** | Your text, the project's templates and support policy, about a minute | Is this a defect in our project? Does it reproduce? On a version we support? Is it a duplicate? |
| **R2 Maintainer** | The whole report, plus the project's design constraints | Which behavior is correct here? Whom does this affect? What breaks if we change it? For a request: who is blocked, what does it cost, how will we know it worked? |
| **R3 Whoever picks it up** | The report and a fresh checkout, months later | How do I reproduce this? Is the expectation precise enough to write a test against? |
| **R4 A searcher** | The same error string, or their own use case | Is this my problem? On which versions? What do I do until it is fixed? |
| **R5 A colleague** | Three lines of chat, mid-task | Is this mine? What do you need from me? What did you already rule out? |

## 2. Five steps, in this order

The expensive work happens before any prose exists. Steps 1 and 2 can invalidate the whole report,
and step 2 can send you back to step 1: a support window read there can rule the version out, and a
routing rule can move the report to another project, whose channel you then read. A step you cannot
complete does not hold the report back: the report says what was not established where a claim
rests on it or a triager asks it (§10), and the hand-over note carries the step. The
routing and the security lookups are not gaps to file past: a suspected vulnerability with no
private channel found stays with you (§4). What every report has to carry is an observation, the
context a reader needs to act on it, and the ask; the steps raise the confidence a reader can place
in it.

1. **Step 1. Establish ownership and currency.** Which project owns the defect and whether it survives
   on a version that project still supports (§4). The channel you read next is that project's.
1. **Step 2. Read the channel.** Where that project takes reports of this kind, the form or template
   and its required fields in their order, the markup the channel renders, the contribution guide,
   the AI policy, the security channel, and the support window; then search it for the report (§4).
   Record the required field names and their order before writing a sentence. Where the person
   filing has already named the format or the fields, what they named stands in for the form: write
   into it, and skip the lookup that would have established it. A channel they named is still
   checked against the routing and the security policy. Where you cannot reach the project (a
   sandboxed session, an offline checkout), read what a local clone carries and list the lookups you
   could not do in the hand-over note (§10). What to read on each platform:
   `references/project-conventions.md`.
1. **Step 3. Write the core (§7) where the form's opening goes, then the fields in the form's
   order,** with §3 governing what goes in each and §6 governing how each piece of evidence is
   attributed and pasted. Count the reports and the expected blocks (§4) once the expected outcomes
   are written down, because the count is taken over them.
1. **Step 4. Apply the expected-behavior test** to every expected block (§5). This is the center of the
   skill.
1. **Step 5. Answer what the project asks of a report written with a tool** (§7), fill or mark every
   required field (§8), and hand over what you could not do (§10).

## 3. Framing

- **Open with the user-facing symptom, in the project's vocabulary.** "I do X, Y breaks", before any
  statement about the project's internals. R1, R4, R5. *Test:* read the first paragraph. Its subject
  is an action you took or the surface the project documents for its users: a public method or type,
  a command, an endpoint, a configuration key, a screen. For a library the public API is that
  surface, so "`getObject(int, LocalDateTime.class)` returns the wrong hour across a DST change"
  passes. A first paragraph whose subject is a private class, a source file, or a commit inside the
  target project fails: it opens inside internals a triager has not seen. In your own project, and
  in a message to a colleague, a class, a service, or a commit is shared vocabulary and may be the
  subject, as long as the paragraph still says what the user or the caller observed
  (`references/project-conventions.md`, `references/colleague-message.md`). A request and a question
  open with the task you could not complete instead, in your own words
  (`references/request-genre.md`, `references/question-and-support-ticket.md`); the test there is
  that the first paragraph names the task before it names anything the project lacks.
- **The title names the symptom, not the fix you have in mind.** R1, R4. Where the channel prefixes
  titles with a component or a tag, keep the prefix and put the symptom after it. *Test:* a defect
  title containing `add`, `make`, or `change` aimed at the project is naming a solution. A request's
  title names the task you cannot do or the capability, not the API you propose.
- **Mark causal analysis with the confidence you have, and make the report stand without it.** R1, R2.
  A reading of the source is a guess, and the block says so once, at its head, and says there that the
  rest stands without it. A cause established by an experiment, such as a revert or a bisect, is not a
  guess: say which experiment and paste it, and it becomes evidence under §6. Either way the project
  has to see the failure happen before it fixes anything, and a report that leans on the analysis is a
  report about your theory. Add the analysis as a section of your own, or write it into a form field
  whose own text asks for a cause or a diagnosis. The rule says nothing about position, so it holds
  under any field order and inside a single description box.

  *Test (the analysis deletion test):* two questions. **Delete the block you marked. Do the symptom,
  the expected behavior, the steps and the pasted output still stand on their own?** If what remains
  no longer states the problem, the analysis was carrying the report. **Then: does any sentence you
  wrote name a place in the project's code as the cause, inside the symptom or the steps?** Each one is
  a defect there, wherever the form puts its fields. A pasted stack trace, a profile, or a diagnostic
  the project itself raises names the project's code on its own; that is evidence, and it stays
  verbatim (§6). The expected block is not covered by the second question either: grounding an
  expectation in the project's own code, its documentation, or the error it raises is required by §5,
  and saying why the behavior is wrong is not the same as saying where it breaks.

- **State the goal where the step you got stuck on may not be the only way to it.** R2, R5. A
  maintainer who knows another way to the task answers the goal, not the step. A crash, a red build,
  a typo, or a broken page is its own goal, and the report needs no sentence for it. *Test:* where a
  reader could know another way to what you were doing, a sentence names the task you, or the user
  you stand for, could not complete, in words that do not depend on the project's API.
- **Describe what you did and what the machine did, in order.** R1, R3. Each step has an observable
  result. A step is a command, a click, a request, or a deploy; the result is what you saw after it.
- **Where the target form disagrees with this skill on order or on the meaning of a field, the form
  wins.** R1. Projects order actual and expected behavior differently, and one project can order its
  bug form and its feature form oppositely. Every ordering preference in this skill yields: actual
  before expected, the workaround after the problem, the analysis in a section of its own. A field
  labeled for expected behavior, a proposed solution, or a workaround carries what its label asks for,
  wherever the form puts it, and never the actual behavior because it happened to come first. What
  survives any field order is the opening: the first field whose label asks what happened, for a
  description, or for the steps, wherever the form places it after version and environment pickers,
  starts with an action you took and what you observed. Where a form has no such field, that sentence
  opens the first free-text field under a heading of its own (§8). For a request or a question the
  opening names the task you could not complete, and the field it goes in is the one
  `references/request-genre.md` names. *Test:* compare your fields, or your headings where the form
  is a template, against the form's own labels, in sequence, and read each field against its label.
- **Say when you are not sure it is a defect.** R1. A report that claims a bug and turns out to be a
  misuse costs a triager a round trip; a question that says "I expected X from the documentation at Y,
  I got Z, is this a defect or my misuse" goes where the project takes questions and is answered
  there. The slots of that form: `references/question-and-support-ticket.md`.
- **A message to a colleague is the same structure, shortened.** R5. What may be dropped is the context
  you share; what may never be dropped is the ask itself. `references/colleague-message.md`.
- **A request leads with the problem, not with the API you want.** R2. The first section names a task
  you could not complete, not a construct the project lacks. The rest of the request genre is
  `references/request-genre.md`.
- **A known workaround goes after everything that states the problem, and the expected behavior must
  not depend on it.** R2, R4. A workaround is a setting or a step that makes the failure go away. A
  report framed around its own workaround is read as "configuration is enough for me" while it asks
  for the default to change. Where the form has a workaround field, the workaround goes there. *Test
  (the workaround deletion test):* delete every sentence that mentions a workaround. If what remains no
  longer states a requirement, the workaround was carrying the report. A setting that defines the
  failing case is not a workaround and stays: "with `maxRetries=0` the client still retries" is the
  symptom, and deleting the setting would delete the report. A workaround you ran carries the
  measurement that shows what it changed, such as the failure rate before and after it; where the
  measurement you would expect to move did not, say which one did.
- **A setting you tried that does not solve the problem is a negative result, not a workaround.** R2.
  It belongs with the symptom, under a heading or in a sentence that says it does not fix the problem.
  A setting that fixes one symptom and not another is a workaround for the first and a negative result
  for the second, and the workaround section says which. A failed setting filed under a workaround or
  alternatives heading hides the strongest argument that configuration cannot answer the request.
  *Test:* find where the report says what happened when the setting was tried. If it never says that
  the setting fails, the setting is in the wrong role.

## 4. Before you file: ownership, currency, duplicates, count

- **Isolate which project owns the defect, where more than one could, and put the evidence in the
  report.** R1, R2. A symptom seen through a stack is not evidence about any layer in it. Where the
  symptom sits in the project's own files, as a typo, a dead link, or a crash whose trace stops in
  its code, the place the report names is the evidence, and no isolation is owed. Where the
  project's guide publishes its own isolation procedure, run that one. Where none is published and
  the failure can be re-run, remove one layer at a time and record each result. Where nothing can be
  re-run (a production incident, a hosted service, a visual defect), isolate by observation with one
  thing varied: which layer's code the trace stops in, which browser or theme or platform shows it
  and which does not, which build first showed it. Report the elimination, not the conclusion.
  *Test:* the report contains either a sequence a reviewer can re-run whose last step uses only the
  target project, or the observations that vary one thing at a time and what each showed. Where the
  defect only appears through a dependency, the last step is the shortest chain that still fails,
  and the report names the dependency that stays and why: either it was removed and the failure went
  with it, or the symptom cannot exist without it. For a request there is no failing run, and the
  argument comes from the contract instead (`references/request-genre.md`).
- **Reproduce on a version the project still supports, and say which.** R1, R2. A defect already
  fixed in a release you did not test is a common reason a report comes back as not reproducible. For
  a team's own project, the supported version is the release that is deployed or the branch the team
  maintains. *Test:* the version is stated as an identifier that resolves to one build: a release
  number, a commit, an image tag with its digest or build SHA, a CI build number; for a hosted
  service, the environment URL and the timestamp of the observation with its timezone; for a
  documentation defect, the page URL and the version it shows. It falls inside the support window,
  and where the reproducer declares a version, it declares the same one. A regression declares two,
  the last good and the first bad, and the bisected commit where you have it.
- **Search for the report, and act on what you find.** R1, R4. Search the tracker with closed and
  resolved items included, or the list archive where reports travel by email, and write the nearest
  hit into the report with what makes yours different. The nearest hit is the closest item the
  search returned, one with another symptom included: the sentence on the difference spares a
  triager the same search. An open report of the same defect takes your
  evidence as a comment, not a second report, unless the project's process says otherwise. The
  comment carries the version you saw it on, what in your case differs from the thread, and your
  transcript where the thread has none or a different one; it restates nothing the thread already
  says, and it is not a bare "same here". A report closed as fixed sends you back to the version
  check. A report closed as will-not-fix or a rejected proposal is cited, with what changed since. A
  related but different problem gets a linked report. Record the query in the slot the form or the
  genre has for what you searched. Where it has none and the search found something, the report
  names the nearest hit and the difference in one sentence, and the query goes to the hand-over
  note. An open pull request that already makes the change is the nearest hit; whether a comment
  there serves better than a new report is for the person filing (§10). Where the search
  found nothing, the report says so only in a slot the form or the genre has for what you searched,
  and the sentence there carries the query, because a null result establishes nothing on its own
  and a reader can judge it only by the query; with no such slot, the query goes to the hand-over
  note. Where you cannot reach
  the tracker, the hand-over note (§10) carries the queries the person filing should run; an
  unreachable tracker is a gap to hand over, not a step to drop.
- **File one report per owner, one expected block per independently actionable problem, and describe
  the dependencies you know.** R1, R2, R3. *Test:* count the distinct expected outcomes, then ask two
  questions, in order. Do they live under different owners, in different repositories, or in
  components with different maintainers? That makes two reports, always. Under one owner: could a
  maintainer fix one without touching the other? If so, they are two expected blocks in one report
  where the symptoms share a component and the project's guide does not ask for one problem per
  issue (a step 2 lookup), and two linked reports where they share no component or the guide asks
  for one problem per issue. Two outcomes a maintainer cannot fix separately are one block. Where
  you cannot tell, file separately and link the two: a maintainer can merge two reports and cannot
  split one. Where the count produced several reports, or a related report is known, each report
  says what it depends on: nothing, the other report, or a coordinated change on both sides, as in a
  protocol change that needs the client and the server together. A single report with no known
  relative says nothing about dependencies.
- **Obey the project's routing.** R1. Contact links, "ask here instead" lines, issue types, and
  component questions decide where this belongs. A correct report in the wrong queue is moved or
  closed, and either way it waits. A suspected vulnerability never goes to a public tracker, forum,
  or list, and never into a public search or a public reproducer run with the exploit in it. The
  project's security channel takes it; where none is published, the platform's private reporting, a
  security address, or a maintainer contact stands in, and until one is found the report stays with
  you. The human decides whether to send it and to whom (§10). The private report carries the
  versions you saw it on, the observation or the proof of concept in the form the private channel
  accepts, the impact you observed and, marked as unconfirmed, the impact you suspect, and what you
  expect about disclosure. Where the platform has a private reporting form, that form has fields of
  its own, and it is the form step 2 reads for this report.

## 5. The expected-behavior test

Send every expected block through seven questions in order. The first "no" is the finding.

1. **Question 1. Is there something a machine could check?** At least one literal, such as a string, a
   number, an exit status, or an emitted artifact, or one relation between observables, such as
   "keyboard focus stays inside the dialog" or "a retried request creates no second payment". An
   expected block built from adjectives, such as correct, consistent, or works, states nothing.
1. **Question 2. Does it separate acceptable from unacceptable behavior?** Hand the block to a reviewer
   and ask them to write the assertion from it alone. If they cannot, it fails. An invariant, a range,
   or a relation passes when the assertion follows from it; an exact literal is required only where
   the exact value matters, and then it is stated.
1. **Question 3. Does every identifier resolve by content?** Name the thing; do not index it. An ordinal, an
   offset, or a position identifies nothing to a reader who holds only your text, and it moves when
   the underlying data changes. Where the artifact's own vocabulary is positional, such as a byte
   offset, a line number, or an array index, keep the ordinal and put the content beside it.
1. **Question 4. Is the grounding named, and how strong?** State what the expectation rests on,
   naming something fetchable, in the block or in a section of its own that the block points to.
   Where the observation shows the expectation by itself, as a crash, a misspelled name beside the
   right one, or a link that returns 404 does, the observation is the grounding and needs no
   sentence of its own. Seven sources, strongest first. (1) The project's own documentation or
   specification, which includes its compatibility promise, so a documented or tested behavior that
   changed with no changelog entry, a public API a semantic versioning statement covers, and a
   behavior an earlier release the project still supports had, with the last good and the first bad
   named, are all grounded here, whether or not a page states the behavior; where the project's
   compatibility statement excludes undocumented behavior, a regression of such behavior is source
   6. (2) Runtime logic, meaning a crash, an assertion, or an error the project itself raises. (3)
   The expectation of its user community. Weaker: (4) an industry standard the project does not
   claim to implement, (5) another product's behavior, (6) a behavior the project never documented
   and you relied on, and (7) your own preference. The order is not taste: maintainers act on the
   first three, a report grounded only in the next three is the one commonly closed as invalid, and
   a personal preference is weak because nothing outside you supports it. Use a weak grounding where
   it is all you have, and say what it rests on in plain words, such as "nothing in the
   documentation promises this; it rests on our own setup"; do not write the word "weak" into the
   report. Where the artifact follows the rule you expect everywhere except in the place you report,
   as with a file that pins every call but one, that consistency supports the block once you have
   checked that the exception has no stated reason: a comment, a document, or a difference in what
   it does. It is not the project's specification. Name the strongest grounding first, and add
   another only where it establishes a requirement the first does not: a policy the project is bound
   by, such as one of the organization that owns it, or a constraint of the person asking,
   attributed to them, that explains why an existing option does not serve them
   (`references/request-genre.md`).
1. **Question 5. Was every claim about today's behavior observed, or read from a document?** The
   expected behavior may not exist anywhere yet, so nothing runs it. Everything you say around it
   can be checked: that a setting does not help, that another consumer of the same data shows the
   value, that the previous release behaves differently, that a reader could re-run one case from
   the proposed form. Each of those is a claim about a tool you have, and each needs a transcript or
   an observation, attributed under §6. A claim about what a document states, such as a limit, a
   default, or a service level, cites the document at the sentence that makes it; a claim that a
   tool does something when run is observed, because a page can be stale. Proposing a shape because
   it would let a reader do something, without having tried it, is how a report acquires a claim
   that is simply false. Mark the proposed rendering as one possible shape; make the claims around
   it verifiable. *Test:* every sentence about what a tool does today has a pasted command, output,
   attributed observation, or cited document behind it, and a claim about a run has a run.
1. **Question 6. One block per independently actionable problem (§4), and where the ask is about the shape
   of an output, is the requirement separated from the rendering?** For a name, a message, a layout,
   or a format, say which part you need and which part is the project's to choose. A maintainer must
   be able to accept the requirement and reject the shape.
1. **Question 7. Where the obvious shape is impossible, does the block say so?** Ask what a
   maintainer will say first against the requirement. Where it is that the thing cannot be done and
   you hold a shape that works, checked against a document or a run, give it in one sentence marked
   as one possibility. Where you hold none, say what makes the obvious shape impossible and leave
   the mechanism open: not knowing how to implement it does not fail the block, and neither does a
   crash, an outage, or a new capability whose fix nobody outside the project can know. An
   unchecked shape is marked as untested (question 5). An objection that something already covers
   it is answered where §3 puts a negative result, not repeated here. *Test:* the block does not
   read as asking for something the maintainer knows to be impossible.

Whatever the grounding, state the value you expect. A block grounded in another system's behavior
alone says what that system does, not what this one promised, and it says in plain words that this is
all it rests on. Worked repairs: `references/worked-cases.md`.

## 6. Evidence and the reproducer

- **Every claim carries its source.** R1, R2. There are four kinds, and the report says which
  wherever a reader could take one for another; a report whose evidence is all your own pasted
  output needs no label. The kinds:
  reproduced by you in this session, with the transcript; observed by the reporter or another
  person, with their transcript, log, or recording and their name or role; documented, with the
  document; inferred, and marked as such. The inferred kind is the kind of a causal analysis no
  experiment established (§3) and never of a claim about today's behavior, which question 5 of §5
  requires observed or documented. Evidence someone else gathered is evidence, attributed to them,
  and the report does not present it as your reproduction. The rule against invention: **never write
  a step nobody executed.** A step the reporter ran counts, attributed; a CI run counts by its link;
  a step nobody ran is stated as not established, and the command goes in the hand-over note (§10).
- **Everything needed to reproduce is in the report.** R1, R3. Every file, version, and command it
  references is present or publicly fetchable. A suspected vulnerability is the exception: its
  reproducer travels only through the private channel (§4).
- **Remove what is secret in every channel, rename what is private where the channel leaves the
  organization, and keep the reproducer runnable.** R1, R2, R3. A tracker, a chat, and a list
  archive keep what they are given, so read every transcript, log, request, configuration file,
  screenshot, recording, and reproducer before it goes in. A secret or a personal datum (an
  authorization header, a token, a session cookie, a URL with a key in it, a customer's record) is
  replaced with a placeholder that names what stood there, such as `<redacted: bearer token>`, in
  every channel. Where the datum is the input that triggers the failure, as with a record a parser
  or an import rejects, replace it with a synthetic value of the same shape that still fails and
  re-run the reproducer with it; where only the real value fails, say so and offer it through a
  private channel. The report never carries the real value. A name that is not public (an internal
  system or service, a hostname, a company package, a class, a file, a project, a user or a team) is
  replaced only where the channel leaves the organization the name belongs to: a public tracker, a
  list, a vendor's ticket. There it is replaced with a plausible name of the same shape, such as
  `billing-api` for the real service and `com.example.orders` for the real package, used
  consistently across the code, the configuration, the output, and the prose, so that the reproducer
  still builds and runs and the pasted output still matches it. An identifier the reader finds the
  resource by stays: a vendor's support desk locates your tenant, your hostname on its platform, or
  your bucket by that name and by nothing else, and a DNS or TLS failure can depend on the exact
  name (`references/question-and-support-ticket.md`). In the organization's own tracker or chat the
  real names stay, because the reader finds the service, the class, and the host by them; where one
  report has to serve both readers, the sanitized copy is a second document. Code that is public, on
  GitHub, GitLab, or a package registry, is named and linked as it is. Where you changed or removed
  anything, say in one sentence that names were changed and what kinds of value were removed; do not
  list the originals, and where nothing changed, say nothing. Two kinds of
  content take the changes differently. Captured evidence (a log, a trace, an incident record) is
  redacted in place and labeled as redacted; nothing re-runs it, because the event is past. A
  reproducer whose inputs you changed is re-run before it ships, under the run rule below, because a
  substitution can change what triggers the failure. *Test:* no placeholder stands where a value has
  to run, every substitute is spelled the same in every place the original appeared, the pasted
  output of a reproducer was produced by the substituted reproducer, and redacted captured evidence
  says so.
- **Where no reproducer exists, ship the observation set.** R1, R2. An intermittent failure, a
  production incident, or a flaky test may have no command that fails on demand. The report then
  carries how many times it happened in what window, since which build, at what rate, what it
  correlates with (a deploy, a load pattern, a platform), what you tried in order to reproduce it
  and what each attempt showed. A passing attempt is evidence too. A production log goes through the
  rule above before it is pasted: secrets out, and private names substituted where the channel
  leaves the organization. For an application on a user's device, the observation set adds the crash
  report from the reporting service by its ID, symbolicated where the service does that, the device
  and OS versions it covers, and the user's steps attributed to the user.
- **Where the evidence is too large to read or to paste, ship the extract and offer the artifact.**
  R1, R2. A heap dump, a core dump, a support bundle, a dataset, or a recording of hours is not
  attached. The report carries what you extracted from it, such as the failing entries, the
  histogram, or the query that found them, names the artifact with its size and the build it came
  from, and offers it on request or through the channel's private upload. The redaction rule above
  reads the extract; the artifact itself goes only to a reader authorized to hold what it contains.
- **Where the evidence is a measurement, ship the conditions it was taken under.** R1, R2, R3. A
  slowdown, a memory growth, or an output size has no failing line to paste. The report carries the
  exact command measured, the number of runs and their spread, whether the runs were warm or cold,
  the machine and what else it was doing, and the same measurement on the last good release. *Test:*
  a reader could repeat the measurement and know whether their number agrees with yours.
- **Run what you ship, after your last edit to it, from a clean directory.** R1, R2. Reduction
  silently fixes the defect often enough that this is the check with the highest yield. *Test:* the
  pasted output carries incidental detail nobody invents, such as paths, timestamps, and the tool's
  exact punctuation, and it matches the shipped reproducer's own identifiers. A reproducer you did
  not write, from a draft under review or from a reporter, is untrusted code: read it before
  anything runs it, run it only where the task authorizes a run and in an environment whose loss you
  accept, and otherwise mark the run as not established and hand it over (§10).
- **Reduce until nothing outside the target project is needed, then stop.** R1, R2. This is the
  ownership procedure of §4 run to its end: reduction is worth doing because it eliminates suspect
  layers, not because the result is small. Where the defect only appears through a dependency, say so
  and ship the shortest chain.
- **Ship it in the form the channel accepts.** R1. Projects disagree: one requires a repository or an
  archive, another forbids both and wants an inline snippet, a third wants a link to a running
  reproduction, and a mailing list wants it inline or linked because attachments may not arrive. The
  form's own field text, or the project's reporting guide, decides.
- **Paste the failing output verbatim, as text, wherever the artifact is text.** R1, R4. R4 arrives by
  searching for that string, and a screenshot of a log or a paraphrase of it cannot be found. Verbatim
  means the tool's own text with only the placeholders and the substituted names of the rule above
  changed. *Test:* the
  report carries the tool's own output as text, punctuation included, in a code block where the
  markup has one and indented where it has none, and nothing in it was reworded except a placeholder
  that names what it replaces. A visual defect is the exception: it ships the image or the recording,
  one sentence saying what to look at in it, and any text visible in it as text. The run rule above
  becomes: the image was taken with default settings or a fresh profile where the defect survives
  them, and the build is visible in it or stated beside it. The redaction rule reads the image like
  any other evidence: document text, file names, and account names in it are content.
- **Give the version of the target project and of every layer between it and the symptom whose
  behavior the symptom could depend on.** R1, R4. A misspelled name in a README fails under any
  version of the tool that reads it, and the report gives the page and its commit, not the tool's
  version (§4). For an application on a device, the identifier is the build number with the platform and the OS
  version, not the marketing version alone. For a deployment, the chain includes the cluster or
  platform version, the operator or chart version, and the values or the resource that produced the
  failure, with private values substituted. *Test:* every tool, runtime, browser, operating system,
  or service in the reproduction chain whose version could change the outcome has a version or an
  identifier somewhere in the report.
- **Where the project runs reproducers for you, use it and link the run.** R1, R2. A playground, a
  build scan, a CI job for reproducers, or a sandbox the project hosts produces a run a triager can
  open, which no sentence in your report is. A suspected vulnerability never goes there (§4).
  *Test:* where the project offers one, the report carries a link to a run that shows the failure
  being reported.

## 7. Length, impact, and disclosure

These rules hold for every report. Projects state the summary rule and the ban on speculative
consequences as rules about machine-written reports, because those break them most often, and a
report you review is held to all of them whoever wrote it.

- **Put the summary and the critical details where the reader meets them first:** the title and the
  opening sentence of the field §3 names for the opening. R1. Do not make a triager scan pages; each section
  carries at least one fact absent from every earlier one (§9). *Test:* the version, the symptom, and
  the expected value are all reachable without scrolling past a section that restates another.
- **Write the core first, and cut what answers no reader.** R1, R2. The core says what you did or
  observed, what you expected or ask for, and the one piece of evidence that shows the gap; where
  the form or the genre opens differently (§3), the core goes where the opening goes. Every other
  sentence answers a question a reader in §1 asks: reproducing, isolating, routing, whom it affects,
  what to do until it is fixed, how to know it worked, the response you want, or a statement the
  project's policy requires. An answer stays only where it is established: a workaround you ran,
  with the measurement that shows its effect (§3), an affected set you observed or can cite, a
  requirement the project is bound by. An untried workaround, a list of places you did not check,
  and a guess at who is affected go to the hand-over note. *Test (the reader deletion test):* delete
  the sentence; if no reader loses an established answer, it goes, however true it is. The section
  test of the summary rule removes only repetition; this one removes true facts that answer nobody.
  The queries once the report names the nearest hit (§4) and listings that came back empty and
  support no claim go to the note as well; the elimination of §4 and the negative results of §3
  stay. A shape of the fix you have not verified stays only marked as untested (§5, question 5).
- **The report is not a transfer of your notes.** R1, R2. The notes hold everything you established;
  the report holds what its readers need. *Checkpoint:* when the prose outside code blocks runs
  past about 300 words, or past one screen, go through it sentence by sentence with the reader
  deletion test before you add anything else. The number is a trigger for the test, not a
  quota: a report that needs more after the test keeps it.
- **An optional field carries only what passes the reader deletion test.** R1. A Logs or Additional
  information field is not a slot to fill. A log of a run that succeeded belongs there as a control
  or a measurement (§6): the last good release, the variant that does not fail, the timed runs.
  Otherwise one line showing the step you report ran is enough, and a field with nothing that
  passes is left blank (§8).
- **Paste the output that carries the claim, verbatim.** R1, R3. Trim a long listing to the lines
  the report points at and say that you trimmed it; the command stays whole, so anyone can re-run it
  and see the rest. A stack trace is not trimmed, and neither is the incidental detail that shows
  the run happened (§6).
- **Do not enumerate speculative consequences.** R1, R2. "This could allow" with no observed instance
  is the tell triagers name. Keep an impact you actually observed, and paste the observation. Where
  the impact matters to routing, as with a suspected vulnerability, say that it is unconfirmed and
  route it privately (§4).
- **Disclose the tool where the project asks, in the form it asks for.** Read the policy first; some
  projects also constrain who may answer follow-up questions. `references/machine-authorship.md`.

## 8. Filling the form

- **Fill the project's required fields, by their names, so the text drops in unchanged.** R1. Where
  the person filing named the fields, theirs stand in for the form (step 2). Filling the form gets
  the report admitted and routed: projects close reports that skip the checklist, and component
  fields decide who sees it. It does nothing else: a filled form is the condition for being read,
  not a finished report. Where the tracker has fields rather than a text template, such as a Jira
  create screen or a vendor's support form, fill the fields and keep the description for what has no
  field of its own. Where the channel has no fields at all, as on a mailing list, the sections the
  project's reporting guide names are the form, and the version, the environment, and the reproducer
  go in the body. Your own sections may sit inside a field or after the form's last field; they
  never replace one. An optional field you have nothing for, or nothing that passes the reader
  deletion test (§7), is left blank; a required one never.
  Where there is no form and no guide, a defect report opens with the core (§7): what you did and
  what you observed, with the pasted output, and what you expected. The parts below follow it in
  this order, each only where its condition holds: what the expectation rests on, where the core
  does not show it (§5, question 4); the version of every layer, where the symptom could depend on
  more than the project's files at the commit the report names (§6); the reproducer, where
  reproducing takes more than opening the place the report names or running the command it pastes;
  the workaround, where one exists; the analysis, marked, where you have one. A report whose parts
  fit in a few sentences carries no headings: a misspelled name in a document is a title and two
  sentences (`references/worked-cases.md`, case 7). Any form's order replaces this one. A request and
  a question take the slots their references name, in that order, under the same rule: a slot whose
  condition does not hold is left out, and one that fits in a few paragraphs carries no headings.
- **A required field you have no evidence for says what is missing, not a plausible guess.** R1, R2.
  "Not established: I could not test on Windows" is usable. An invented environment is worse than a
  blank. The same sentence in an optional field is noise: leave the field blank.
- **Write in the markup the channel renders.** R1, R4. A fenced block in a channel that renders plain
  text arrives as literal backticks, and Markdown decoration in an email is noise to the reader's
  mail client. *Test:* open an item already filed in the same place and look at how its author entered
  a code block and a heading; use that.

## 9. Reports that pass every rule and are still useless

| Shape | Detection |
| --- | --- |
| Every field filled, nothing said | Cross-field consistency: the version the report states is the one the reproducer declares, where it declares one, and the identifiers in the expected block appear in the reproducer. A form whose fields do not reference each other is filled, not written |
| "It should work" | Question 2 of §5: ask whether a reviewer could write the assertion from the block alone |
| A reproducer that was never run | Re-run it. Composed output lacks incidental detail; this is why the check is a run and not a reading |
| A confident cause for a project that already shipped the fix | The version check and the tracker search of §4, against closed issues and release notes as well as open ones |
| A report framed around its own workaround | The workaround deletion test in §3 |
| A weakness with no failure, padded to look like a bug | Find the one observation that shows the gap (a resolved reference, a permission, a setting). If it sits below standards, policy quotes, or logs that show nothing about the gap, the report is padded. Where the weakness may be a vulnerability, it goes by the private route of §4 |
| The same fact in four sections | Each section must contain a fact absent from every earlier section |
| A grounding that names a document which does not say it | Fetch the named artifact and read the sentence claimed for it |
| Evidence the reporter gathered, written as if you reproduced it | The attribution rule of §6: each transcript names who ran it |

## 10. What is not yours to decide, and what you hand over

Raise these where they are still open, and let the human answer. A question the person filing has
answered already, or one the project's policy settles, is not asked again:

- Whether the person filing can explain and defend the report without the tool that wrote it, where
  the project makes this a condition of filing.
- Whether to file at all when personal preference is the only grounding available, or when the
  project shows no maintainer activity: no release and no reply from a maintainer to a report in a
  long time.
- Whether a pull request that carries the report as its motivation serves better than a report, as
  with a documentation sample that does not compile or a defect you hold a fix for.
- Whether a comment on an open report or pull request that already covers the problem serves better
  than a new report.
- Whether a project's AI policy permits an agent-authored report, where the policy does not say.
- Whether the request is one the project would want, and what it is worth, where the person filing
  has not said so.
- Whether a defect that may be a vulnerability is sent, to which private channel, and in what form.
  It is never filed publicly.

**The report states a gap; the hand-over note says what to do about it.** A tracker you could not
reach, a reproducer you could not run, a version you could not install, a lookup you could not make, a
sign-off only a person can give: the report says, in the field concerned or beside the claim it
would have supported, that this was not established, and never claims the work. A gap that answers
a triager's question (§1: does it reproduce, on a supported version, is it a duplicate) is stated
even where no claim rests on it; any other gap goes to the note alone. The note to the person
filing, kept apart from the report body, carries each gap with the query or the command that would
close it. Where you file through a command such as `gh issue create`, the deliverable is the body in a
file of its own, the command that files it with `--body-file`, and the note outside that file.

## 11. Review checklist

Run it over a draft, yours or someone else's. An item applies only where the rule it asks about
applies, and each rule above says when that is; an item whose condition the draft does not meet is
skipped, not answered with "none". An item that applies is answered by pointing at a sentence the
report already has, or by naming the finding. The answers are the reviewer's, not the report's: they
go in the review or the hand-over note, and a sentence added to the report to answer an item passes
the reader deletion test (§7) first. A report to a team's own backlog is read against every item,
with Ownership, Duplicates, and Redaction reduced as `references/project-conventions.md` says; an
issue you file in your own repository to fix yourself is read the same way, and its Ownership,
Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the
issue. A question owes every item except Expected behavior and Analysis, which it does not carry,
and it owes the Question or support ticket item below. A support ticket owes every item, with
Currency, Reproducer, Ownership, Duplicates, and Grounding read through the table in
`references/question-and-support-ticket.md`. A comment on an existing report owes Channel, Currency,
Execution, Attribution, Redaction, Disclosure, the comment half of Duplicates, and Reproducer for
the transcript it pastes, and Expected behavior where it adds an expected outcome. A colleague
message owes only the items its reference table keeps, and the Colleague message item below.

- Channel: is this the place the project names for this kind of report, and is the markup the one it
  renders?
- Title: does it name the symptom, or a fix you have in mind?
- First paragraph: an action you took or a documented surface you used and what broke, or for a
  request or a question the task you could not complete, or, outside your own project and a
  colleague message, a private class inside the project?
- Summary: are the version, the symptom, and the expected value reachable without scrolling past a
  section that restates another?
- Length: does the report open on the core where the form and the genre allow, does every other
  sentence pass the reader deletion test, and past about 300 words of prose, was it read sentence by
  sentence? Does every optional field carry only what passes the test, and is every pasted output
  trimmed to the lines the report points at (§7)?
- Goal: where a reader could know another way to what you were doing, is the task you could not
  finish stated, and not only the step you got stuck on?
- Routing: does the project want this here, does the report match none of its redirect conditions,
  where you are not sure it is a defect, does the report say so and go where questions go, and where
  it may be a vulnerability, is it kept out of the public queue, the public search, and any public
  reproducer run?
- Ownership: where more than one project could own the defect, is the isolation in the report as
  re-runnable steps or as observations with one thing varied, for a request as the contract
  argument, or only as a conclusion?
- Currency: is the version an identifier that resolves to one build, inside the support window, the
  same one the reproducer declares, and for a regression are last good and first bad both stated?
- Duplicates: where the search found something, is the nearest hit in the report with what makes
  this one different; is the query recorded where §4 puts it; and does an open report of the same
  defect get a comment rather than a second report, carrying the version, the difference, your
  transcript where the thread lacks one, and nothing the thread already says?
- Count: how many owners, so how many reports; under one owner, how many independently fixable
  problems, so how many expected blocks in one report where they share a component, or linked reports
  where they do not or the project asks for one problem per issue; and where there are several
  reports or a related one is known, does each say what it depends on?
- Expected behavior, for a filed report: run the seven questions of §5 over every block, and name which
  question failed.
- Grounding: where the core does not show the expectation, which of the seven sources is it, and
  is a compatibility promise or a documented
  behavior that changed counted as the project's own specification, unless the project's
  compatibility statement excludes undocumented behavior?
- Execution: does every claim about what a tool does today carry a transcript, an attributed
  observation, or a cited document, does a claim about a run carry a run, and is a proposed
  rendering marked as one possible shape?
- Attribution: where a reader could take one kind of evidence for another, does each transcript,
  log, or recording say who produced it, and is nothing the reporter observed written as if you
  reproduced it?
- Analysis: is the block marked with its confidence, does the report stand when you delete it, and
  does any sentence you wrote name the cause inside the symptom or the steps?
- Workarounds: is a setting that works placed after everything that states the problem, or in the
  form's own field for it, and a setting that failed stated as a failure rather than filed as a
  workaround or alternative? Does a workaround you ran carry the measurement that shows its effect?
  Run the workaround deletion test, and keep a setting that defines the failing case out of it.
- Impact: is every consequence the report names one you observed and pasted?
- Reproducer, for a filed report: is it complete, in the form the channel accepts, does it depend on
  nothing outside the target project or name the layer that stays and why, does the pasted output
  carry incidental detail and match the reproducer's own identifiers, does each step have an
  observable result, is the failing output pasted as text where it is text, does every layer in the
  chain whose version could change the outcome carry one, and where the project runs reproducers, is
  the run linked, unless the defect may be a vulnerability? Where the reproducer came from someone
  else's draft, was it read before it ran, and was the run authorized and isolated or marked as not
  established?
- Observation set, where nothing reproduces on demand: count, window, rate, first-seen build,
  correlations, and the attempts made and their results; for a crash on a user's device, the crash
  report by its ID, the device and OS versions, and the user's steps attributed to the user?
- Extract, where the evidence is too large to read or to paste: is the artifact left unattached,
  what was extracted from it in the report with the artifact's size and build, and is it offered on
  request or through a private upload?
- Measurement, where the evidence is a number: the command, the runs and their spread, the machine,
  and the same measurement on the last good release?
- Redaction: was every transcript, log, image, and file read for secrets, personal data, and private
  names; is each secret a placeholder that names what stood there; where the channel leaves the
  organization, is each private name a plausible substitute spelled the same everywhere it appears,
  except an identifier the reader finds the resource by, and where it does not, are the real names
  kept; where a personal datum is the failing input, was a synthetic value tried in its place; does
  the reproducer still run with no placeholder in its way; was it re-run after the substitution; is
  captured evidence labeled as redacted; and where anything was changed, does one sentence say
  what?
- Disclosure: does the project ask anything of a report written with a tool, and is it answered?
- Form: do the form's fields, or the fields the person filing named, appear by name in that order,
  does each carry what its label asks for, are your own sections inside or after them and never in
  place of one, does every required field carry an observation or an explicit "not established", is
  every optional field you had nothing for left blank, and where there is no form, does the report
  open on the core and carry only the parts of §8 whose condition holds, in its order?
- Request: does it state the problem and the acceptance criterion, does it carry each other slot of
  `references/request-genre.md` where that slot's condition holds, and does it pass the API deletion
  test?
- Question or support ticket: are the slots of `references/question-and-support-ticket.md` present,
  and is the ask stated?
- Colleague message: is the ask in the first message, is what you ruled out stated where you ruled
  anything out, does every identifier resolve in the shared repository, are what you expect and what
  you got each stated in a line where the symptom line does not already say them, is the reply you
  want named, and for a post to a channel, is the person asked named or the post marked as asking
  nothing?
- Raised: are the questions of §10 that are still open put to the human, and not answered in the
  report?
- Hand-over: is every step nobody executed and every check or lookup you could not make carried in
  the note with the command that would close it, and stated in the report as not established beside
  each claim that rests on it, or in the field concerned where it answers a triager's question?
- Vacuous shapes: run §9.
~~~~~

### `references/colleague-message.md` after the change

~~~~~markdown
# The short form: telling a colleague

Open this when the artifact is a chat message to someone who shares the codebase, not a filed
report. Shared context may be assumed, and the message is a few lines long. The table says which
rules of the skill hold, which change shape, and which lapse; a rule not listed lapses.

| Rule | In a message to a colleague |
| --- | --- |
| Symptom first (§3) | Holds for the first line. In a shared repository a commit, a branch, or a symbol is shared vocabulary, so "main is red since abc123, run link" is a symptom, not internals |
| The goal, not only the step (§3) | Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none |
| Causal analysis marked with its confidence (§3) | Holds, and the analysis may come right after the symptom, ahead of the steps: a colleague who shares the code often wants the theory early. The message still says what you saw independently of it |
| Expected behavior (§5) | Reduced to one line each: the literal or relation you expect and what you got, where the symptom line does not say them already. "Checkout spins" says both. The seven questions are not run on a chat message |
| Evidence attributed, nothing invented (§6) | Holds. A CI run counts by its link; a step a colleague ran is theirs |
| Secrets removed, private names substituted (§6) | Secrets out: a token in a pasted log is a token in the chat history. Private names stay; the reader shares them |
| Failing output pasted as text (§6) | Holds for the error text; a screenshot may accompany it, never replace it. Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim |
| Reproducer (§6) | The command and its output where a command shows the failure, without packaging it as a project or reducing it; for something you saw on a screen, what you did and where. The versions of your tools only where the failure could depend on them; a failure CI shows too does not |
| Summary first, no speculative consequences (§7) | Hold: the ask in the first message is the summary, and a consequence you did not observe stays out |
| Ownership and currency (§4) | Reduced to naming the branch or the build where it is not the obvious one |
| Duplicate search, routing, form lookup, the project's reproducer service | Lapse |

## The four rules

- **Put the ask in the first message.** A greeting alone costs a round trip and a wait. Send the
  question, the symptom, and what you need in one message. "Checkout spins for me on staging since
  this morning; can you check the payment service?" is complete: an observation, enough context to
  act, and an ask.
- **Say what you already ruled out, where you ruled anything out.** This is the half that makes a
  longer message useful: it tells the reader where not to look and shows what your evidence covers.
  It is also where an attempted fix belongs, rather than described in place of the outcome you
  cannot reach. A one-line notice that ruled out nothing says nothing here; do not invent a list.
- **Name shared artifacts by identifiers that resolve.** A branch, a commit, a file, a symbol, a test
  name, a run link, and the ref they exist at. A colleague reads your message inside the repository;
  anything they cannot grep costs them a question.
- **Say what you want back.** A decision, a pointer, a review, or a look at a service. A message that
  describes a situation and stops has asked for nothing, and the reader has to guess whether it is
  theirs. A post to a channel rather than to a person names who is asked, or says that it asks
  nothing and links the ticket it announces.

## What may be dropped, and what may not

| Drop | Keep |
| --- | --- |
| The project's vocabulary explained | The exact error text |
| The full environment | The version or branch, when it is not the obvious one |
| The template's field names | What you expect and what you got, one line each, where the symptom does not say them |
| Background you both lived through | What you already ruled out, where you did |

## The escalation

Where the answer turns out to matter beyond the conversation, the message becomes the first draft of a
filed report, and the rules that lapsed or were reduced here apply in full: the ownership and currency
checks, the duplicate search, the seven questions on the expected block, and a reproducer someone can
run.
~~~~~

### `references/project-conventions.md` after the change

~~~~~markdown
# Reading the channel before you write

Open this at step 2 of the skill, once step 1 has named the project that owns the defect. Each lookup
is short, and each answer changes the report. Where the
person filing has already told you the format or the fields, use what they said and skip the lookup
that would have established them. The routing and the security lookups are never skipped: a channel
the person named can still be the wrong queue for this report, and a suspected vulnerability never
goes to the public one. Where you cannot reach the project at all, see *When the project is
unreachable* below.

## What to establish, on any platform

| Lookup | Where it usually lives | What it decides |
| --- | --- | --- |
| The channel for this kind of report | The contribution guide or reporting page; the create dialog; the list's information page | Whether this belongs here, in a forum, on another list, or in the security channel |
| The form or template and its required fields | The form file; the create screen; a template pre-filled into the description; the list's expected sections | Your headings and their order |
| The reproducer form | The form's own field text; the contribution guide | Inline snippet, repository, archive, link, or attachment |
| The support window | A release schedule, `SUPPORT.md`, the newest release; for a team's own project, the deployed release or the maintained branch | Whether the version is worth reporting |
| The AI policy | `AI_POLICY.md`, the AI section of the contribution guide, a checkbox in the form | Disclosure (`machine-authorship.md`) |
| The security channel | `SECURITY.md`, a security page, a private-reporting option | Where a suspected vulnerability goes instead of the public queue |
| The markup the channel renders | An item already filed there, opened to see how its author entered a code block | Fenced blocks, wiki markup, or plain text |
| Where to search for duplicates | The tracker's search with closed items included; the list archive | The query and the nearest hit you record |
| Whether the project asks for one problem per issue | The contribution guide; the form's own text | Whether related symptoms under one owner share a report or get linked ones |

## GitHub

- `.github/ISSUE_TEMPLATE/*.yml` are issue forms: read each field's `label`, its order, and
  `validations: required: true`. `*.md` files there are templates. Pick the one that matches your
  artifact; a project's bug form and feature form can order their fields oppositely.
- `.github/ISSUE_TEMPLATE/config.yml` routes: its contact links send questions to Discussions or a
  forum and security to a private channel, and a report filed past them is moved or closed.
- A form's required fields are enforced only in the web UI, so a report created with
  `gh issue create` or the API carries the labels as headings you write yourself.
- A suspected vulnerability goes through the repository's private reporting form where the
  repository has one (the Security tab, "Report a vulnerability"). That form has fields of its own,
  and for that report it is the form this lookup reads; `SECURITY.md` names the route where the
  form is off.

## GitLab

- `.gitlab/issue_templates/*.md`, chosen from the template dropdown; `Default.md` applies without a
  choice, and a project or group can set a default template in its settings, so open the create
  dialog and read what it pre-fills.
- A suspected vulnerability goes in as a confidential issue or through the channel `SECURITY.md`
  names, never as a public one.

## Jira, Bugzilla, and similar trackers

- The issue type is routing: bug, improvement, and task are different queues with different required
  fields. The create screen lists the fields for the type you picked; fill them, and keep the
  description for what has no field. Where the project reserves a field for triagers, such as
  priority or fix version, leave it alone; where the create screen makes such a field required, keep
  its default. In a team's own backlog the field is the reporter's where the team's process says so,
  and it is then set from the impact observed, as a support form's severity is.
- Markup differs per instance: wiki markup (`{code}`, `{noformat}`, `h2.`) on Jira Server and Data
  Center, an editor with its own format on Jira Cloud, plain text on some instances and on Bugzilla.
  Copy what an existing issue in the same project does.
- Where the instance restricts who may create issues, the project's reporting page names the
  route: a mailing list, a web form, or an account request.

## Mailing lists

- Plain text: no HTML and no Markdown decoration, because markers arrive as literal characters and do
  not survive quoting. A small reproducer goes inline; a large one goes to a repository or a paste
  with a link, because attachments may be stripped.
- The subject is the title, after whatever prefix the list uses; read the last ten subjects in the
  archive. A new report starts a new thread, never a reply to an unrelated message.
- No fields exist, so the version, the environment, and the reproducer go in the body. The archive is
  the duplicate search.

## A team's own backlog

The files above rarely exist. What stands in for them: the tracker's required fields, the last few
items other people filed and that were picked up, whatever the team treats as ready to work on, and
the deployed release or the maintained branch as the support window. The reader is a colleague who
can ask you, so the report can be shorter and can leave shared context unsaid. Three checks of the
skill reduce here, and the opening admits more. The ownership isolation of §4 reduces to naming the
service and the request or the input that fails, unless the failure crosses a service boundary,
because the repository path already names the owner. The duplicate search is the backlog itself,
including what was closed as not now. The private names of §6 stay as they are, because the channel
does not leave the organization; secrets still come out. What does not change is the
expected-behavior test and, for a request, the acceptance criterion, the slot a backlog item most
often lacks. The opening still states the symptom first, and its subject may be
internal: a class, a service, or a commit is shared vocabulary here, as in a colleague message, as
long as the paragraph says what the caller or the user observed. An issue you file to fix yourself
owes the symptom, the version, and the reproducer or the observation, because the reader of the
closed issue months later has only them; ownership, duplicates, and disclosure need no line in
it.

## A vendor's support form

A hosted service or a commercial product with no public tracker takes reports through a support
form. The lookups above collapse to three: the form's fields and severity definitions, the status
and known-issues pages, and the vendor's documentation. What each field carries, and what replaces a
version and a reproducer there: `question-and-support-ticket.md`.

## Where the project takes questions

Most projects route "is this a defect?" away from the bug queue: a discussions board, a forum, a
list, a chat channel, or a question issue type, named in the contribution guide or the create
dialog's contact links. Read that before deciding which form to fill; the slots of a question are in
`question-and-support-ticket.md`.

## When the project is unreachable

A sandboxed session or an offline checkout cannot fetch the form, the guide, the policy, or the
tracker. Read what a local clone carries: `.github/ISSUE_TEMPLATE/`, `.gitlab/issue_templates/`,
`CONTRIBUTING.md`, `SECURITY.md`, and the changelog for the support window. Every lookup you could
not make is a gap in the hand-over note, with the URL or the query that closes it, and the report
does not claim the lookup was done. The deliverable is then the body in a file of its own, the
command that files it (`gh issue create --title ... --body-file ...`), and the note outside that
file.

## What a lookup does not establish

A redirect target is not known to accept the report; a search that returned nothing does not
establish absence, because trackers match titles and labels and a duplicate is often worded
differently; a version inside the support window says nothing about the development branch; and the
field text that names the accepted reproducer form does not say that your reproducer reproduces.

## The one rule that overrides the skill

The form wins on order and on the meaning of a field: where the project's required field order
disagrees with any ordering preference in the skill, write into the project's order, and a field
labeled for expected behavior, a proposed solution, or a workaround carries what its label asks for
wherever it sits. Fields the person filing named stand in for the form (step 2 of the skill), and
the same rule reads against them. What survives is stated in §3 of the skill: the first field whose
label asks what happened, for a description, or for the steps opens with an action you took and what
you observed, or for a request or a question with the task you could not complete, and the analysis
rules ask nothing about position.
~~~~~

### `references/request-genre.md` after the change

~~~~~markdown
# The request genre

Open this when the artifact is a feature or change request rather than a defect report. Most of the
skill still applies. What changes is the opening, the slots a defect report does not have, and what
becomes of the rules a defect report owes. There is no reproducer of the behavior you are asking
for, because it does not exist; every claim about today's behavior still carries its transcript or
the document it rests on (question 5 of the skill's expected-behavior test), and a demonstration of
what the current release does is usually the strongest section of a request. The reproduction on a
supported version is replaced by confirming that the current release does not already do this, and
the duplicate search by finding whether someone asked before; what it found goes in the
prior-proposals slot below. Ownership does not lapse: where the behavior sits between two projects, say which one owns
the contract and why it is the right addressee. Only the method changes, because there is no failing
run to bisect, so the argument comes from the contract rather than from a command sequence.

## The opening is inverted

A defect report opens with what broke. A request opens with what you could not do. A project's
feature form can make expected behavior or a proposed solution its first required field while
leaving current behavior optional. The form wins on order and on meaning: that field carries the
solution, marked as one possible shape, and the task you could not complete opens the first field
whose label admits it, such as context, motivation, or a description. Where no field does, the task
is the first sentence of the solution field, before the solution. Where the solution field comes
first and a later field takes the problem, the solution field opens with the task in one sentence
and the later field states it in full; the one-line opening is not a duplicate. The document's order
is the form's, and what the rule asks is that a reader meets the task before any construct the
project lacks.

*Test (the API deletion test):* remove every sentence that names your proposed API. If the remaining
text no longer states a problem, you have written a patch request with a preamble.

The title names the task or the capability, not the API: "no way to limit a retry by elapsed time"
rather than "add `maxElapsed` to `RetryPolicy`". Where you have a patch ready, say so in one line at
the end; a maintainer decides whether to ask for it, and the request has to stand without it.

## The slots

Every request carries the first two. Each other slot appears only where its condition holds, and a
two-paragraph request often needs none of them. A slot is what the request says, not a heading: a
request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting
that does not serve you is stated beside the problem and not again under alternatives.

- **The problem.** A task you could not complete, in your own vocabulary. Not "the API lacks X".
- **The acceptance criterion: how anyone will know it worked.** One sentence that could become a
  test or a measurement. Phrasing it as a question the project can answer later beats any ritual
  template.
- **Who else is blocked, and what it costs, where you know or the change is costly.** Where you know
  of a party other than yourself, or of what leaving it undone costs, name them. Where the change
  costs the project something a maintainer will weigh, such as a new dependency, a changed default,
  or an API to support, a maintainer first asks how far the problem extends: name the party, or say
  that you are the only known case.
- **What is out of scope, where the request could be read as asking for more.** Where a maintainer
  could assume a related change comes with yours, one non-goals sentence names it and keeps the
  review bounded.
- **Whether it has been proposed before, and how yours differs, where the search found something or
  the process asks.** A link to the prior discussion and the difference in one sentence. Where the
  process makes what you searched a required field, the query goes there; otherwise a search that
  found nothing goes to the hand-over note, as §4 of the skill says.
- **Alternatives, where you considered one a maintainer would suggest.** In a slot of its own below
  the problem statement, subordinate, and stated with why it was ruled out. Ruling something out is
  information about your requirements; leading with it is a frame that undercuts the request. One
  kind moves: a setting you tried that does **not** solve the problem is a negative result rather
  than an alternative, and it belongs with the problem statement, in a sentence that says it does
  not fix it, as §3 of the skill says.
- **A sketch, optional and labeled.** A mock-up, a snippet, or before-and-after code helps a
  maintainer see the shape you mean. It sits below the problem statement and is marked as one possible
  shape, not as the requirement. Separate the requirement from the rendering explicitly: say which
  part you need and which part is the project's to choose.

## Grounding, for a request

The grounding order in the skill applies here too, and it costs more here. A request grounded only
in "another product does it this way" or in personal preference is the shape maintainers close.
Ground it in a task the project's own documentation says it supports, in an error the project itself
raises, or in users who hit the same wall. A genuinely new need has no documented promise behind it,
and that does not disqualify it: the grounding is then the task and what it costs today, stated as
such, with who else has it where you know. Evidence of a defect and justification for an improvement are different
things; a request does not borrow the language of a defect report to look stronger.

## A request in a team's own backlog

The forms and guides the skill reads in step 2 rarely exist there; what stands in for them is in
`project-conventions.md`. The slots above still apply, and the acceptance criterion is the one a
backlog item most often lacks.

## What the request does not owe, and the backport ask

Priority, severity, a milestone, an estimate, or a design, on a project's own tracker. Those are the
project's, and offering them is read as scope you have already claimed. Two channels differ: on a
vendor's support form severity is a field the requester sets (`question-and-support-ticket.md`), and
in a team's own backlog priority is the reporter's where the team's process says so
(`project-conventions.md`). A backport is different: where you need the change on a maintenance
line, say which line and why, with evidence that the line still takes changes. That is an ask with a
grounding, not a milestone you have set.
~~~~~

### `references/worked-cases.md` after the change

~~~~~markdown
# Worked cases

Open this when an expected block failed the test in the skill and you need the repair, or when you
want to see the rules applied end to end. Each case pairs a draft that failed a rule with the report
that serves. Cases 1 to 6 come from one investigation into test reporting in a build tool and
a test framework, so they show the rules on a library defect with a reproducer; the rules they
illustrate are the skill's, not the ecosystem's. Case 7 is constructed rather than taken from a
project, and shows the short end: a report that is only its core. Both accepted reports of cases 1
to 6 are public and worth opening:
[gradle/gradle#39079](https://github.com/gradle/gradle/issues/39079) and
[junit-team/junit-framework#6041](https://github.com/junit-team/junit-framework/issues/6041).

## Case 1: an index where the reader needs a value

The draft asked for a test-report entry named `methodInParameterizedClass(String)[2][1]`. Question 1
of the expected-behavior test passes: there is a literal. Question 2 passes: it is unique. **Question
3 fails.** The two ordinals index the argument source, and a reader who holds only the report cannot
tell what ran.

The repair is to name the thing and keep the index only as a tiebreak. The accepted report asks for
`firstParameterizedMethod(String) [1] value = ""` and states the reason in one line: an index does not
say what ran, and it moves when a row is added to the argument source, so a report archived last week
names a different case today.

It also separates the requirement from the rendering, in the report's own words: the exact rendering
is the project's to choose, and what the reporter needs is the method name and the arguments.

## Case 2: a proposed form nobody ran

The same draft argued for the index form partly on the grounds that a reader could re-run a single
case with it. **Question 5 fails:** no transcript, and the claim was never tested.

Running it produced the strongest section of the accepted report. Two invocations fail with
the tool's own message, a third form works, and the report says which one and why it is unavailable
from the report file. A rejected assertion became evidence.

The rule is about the claims around the proposal, not the proposal. The behavior you are asking for
does not exist, so nothing can run it. What can run is every claim you make about a tool you have, and
the argument for a shape is usually one of those.

## Case 3: a setting in the wrong role

The draft for JUnit opened around a configuration setting, so it read as "configuration is enough for
me" while asking for the default to change.

The draft had filed the setting in the workaround role, so the skill's workaround deletion test
applies to it as filed: remove every sentence that presents the setting as a workaround. The
remaining text no longer stated a requirement, so the setting was carrying the report.

The accepted report puts the setting in the role the evidence supports. It does not fix the problem,
so it is neither a workaround nor an alternative: it is a negative result, and it appears under a
heading that says so, "Even `junit.jupiter.params.displayname.default` does not fix it", between the
symptom and the ask. Placed there it is the strongest argument that configuration cannot answer the
request, and placed last it would have been an aside.

A setting that does work is the other case, and it goes after everything that states the problem. The
accepted Gradle report carries its `Workaround` section there, with the causal analysis below it.

## Case 4: two symptoms in one block

The draft merged two symptoms: one class of parameterized test losing the method name, and another
losing the arguments of the class invocation.

The owner question settles it. The method name is lost by the build tool that writes the report
file; the class-invocation arguments are absent from the name the test framework supplies, and the
two are different repositories. So two reports, each stating that it does not depend on the other.
The build-tool report keeps two expected blocks of its own, one per symptom in the file it writes,
because a maintainer there could accept one and refuse the other.

## Case 5: a confident cause for a project that had already fixed it

The draft proposed filing against the test framework without checking whether the framework still had
the defect. It did not: two related reporting defects had been fixed and shipped in a maintenance
release.

The version and tracker checks catch this before any prose exists. The accepted report carries the
repaired form: it names the already-shipped fixes, bounds what each one covers, states that both were
verified on a released version and on a build from source, and then states the gap that remains. It
also carries a section arguing why the remaining gap belongs to that project and not to the build
tool, which is the honest answer when a defect lives at a boundary.

## Case 6: the analysis marked once, and the report standing without it

The accepted Gradle report carries its reading of the source under a heading of its own, and opens
that section with one sentence: this part is a guess and may be wrong, and the sections above stand
without it. Nothing above that section names a class in Gradle as the cause; the symptom, the
expected names, and the reproducer are stated from outside. Delete the section and the report still
states the problem, which is the first question of the analysis deletion test in §3 of the skill.

The draft that failed the same test traced the defect into a Gradle class inside the field that
states the current behavior. Deleting its marked reasoning left the report standing, so it passed the
first question; the trace inside the symptom failed the second.

## Case 7: a misspelled name with nothing past the core

The draft for a misspelled environment variable on a configuration page carried five headings: the
observation, the expected name, the operating system and the version of the service it was run
against, the commit that introduced the misspelling, and the search that found nothing. Every part
was true, and every part past the core failed its condition in §8 of the skill: the name the code reads is the
expectation and its grounding, the service ignores the misspelled name on every version, and nobody
needs the history to fix one word. The report that serves is the core and a title:

```markdown
Configuration page names `LOG_LEVL`; the service reads `LOG_LEVEL`

The "Logging" section of `docs/configuration.md` (at `9c41e07`) tells you to set `LOG_LEVL=debug`.
The service ignores that variable and keeps logging at `info`; `LOG_LEVEL=debug` switches it to
`debug`, and `LOG_LEVEL` is the name `config/env.go` reads.
```

The search queries, the history, and the offer of a pull request go in the hand-over note.

## Published before-and-after pairs worth copying

These come from projects' own guidance rather than from the two reports above.

| Before | After |
| --- | --- |
| "Software crashes." | "Cancelling a File Copy dialog crashes File Manager." |
| "Browser should work with my web site." | "Down-arrow scrolling doesn't work in a `<textarea>` styled with `overflow:hidden`." |
| "How do I get the color picker to take a hexadecimal RGB value?" | "I am trying to replace an image's color table with values of my choosing. The only way I can see is to edit each slot, and the color picker will not take a hexadecimal RGB value." |
| "I get SIG11 errors on kernel compiles and suspect a hairline crack in a motherboard trace. How do I check for those?" | "Kernel compiles die with SIG11 at random points on this board. Here is the hardware, the timings, and what I already swapped out." The theory is gone; the observations stay. |
| "hi" … four minutes … "what time was that thing again?" | "Hi. What time was that thing again?" |
~~~~~

### `references/question-and-support-ticket.md`, which the change leaves as it is

~~~~~markdown
# The question, and the support ticket

Open this for two artifacts the bug form does not fit: a question to a project when you are not
sure the behavior is a defect, and a support ticket to a vendor or a hosted service whose source and
tracker you cannot see. Both keep the skill's evidence rules and its hand-over. The question opens
with the task you could not complete, as a request does; the ticket opens with what you did and what
you observed. What changes otherwise is the slots and the channel.

## The question: "is this a defect, or am I misusing it?"

File it where the project takes questions: a discussions board, a forum, a mailing list, a chat
channel, or the issue type the project names for questions. The routing lookup of step 2 finds the
place; a question filed as a bug is closed or moved, and a defect that was filed as a question is
moved the other way with your evidence intact, so the second mistake is the cheaper one.

The title does not say "bug". It names the task and what happened instead: "`retry` re-sends the
body after a timeout; is that intended?".

The slots, in order:

- **What you are trying to do**, in your own words, without the project's API.
- **What you did**, as steps with observable results, and the version.
- **What you read**, naming the page or the section, and what it led you to expect. This is the
  grounding question of §5 asked early, and it often answers the question before it is posted.
- **What happened instead**, pasted as text.
- **The question itself:** is this a defect, or a misuse, and if a misuse, what is the intended way to
  do the task.

What the question does not carry: a causal analysis of the project's code, a proposed fix, or an
expected-behavior block argued as a requirement. Where the answer is "a defect", the thread becomes
the source for a report under the rest of the skill, and it links back to the thread.

## The support ticket to a vendor

The vendor's form is the channel. There is no source to read, no template file, and no public
tracker to search; the status page, the known-issues page, and the vendor's documentation stand in
for the duplicate search and the grounding.

What replaces the skill's identifiers:

| The skill asks for | A ticket carries |
| --- | --- |
| The version | The account or tenant, the region, the service or plan name, and the timestamp of the observation with its timezone |
| The reproducer | The request and the response as the vendor's tooling shows them: request IDs, correlation IDs, a console URL, an API call with its exact response, a recording for a console defect |
| Ownership isolation | What you observed with one thing varied: another region, another account, another client, the vendor's own console against your client |
| The duplicate search | The status page and the known-issues page at the time of the observation, cited |
| The grounding | The vendor's documentation or the service level it publishes, cited by URL |

Severity is yours to set on a support form, unlike on a project's tracker, and it decides the
response time you get, so set it from the impact you observed and not from urgency you feel: the
form's own definitions of each level decide. Say what you want back, because the vendor cannot guess:
a workaround now, a root cause, a fix date, a credit, or a confirmation that the behavior is intended.

The rule of §6 applies in full, because the vendor is outside your organization and a ticket is
often forwarded further: secrets out, private names substituted. What stays is every identifier the
vendor needs to find the request or the resource: the account or tenant, the request and correlation
IDs, and the hostname, zone, bucket, or resource name on the vendor's platform, because the vendor
finds the resource by nothing else and a DNS or TLS failure can depend on the exact name. What is
substituted is what the vendor needs for nothing: the payload, your internal service and class
names, your users.

Where the ticket turns out to describe a defect in a product the vendor also ships as source, the
vendor's answer names the public tracker, and the report there is written under the rest of the
skill.
~~~~~

### The diff

~~~~~diff
diff --git a/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/SKILL.md b/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/SKILL.md
index 4d833dd5..44154bdd 100644
--- a/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/SKILL.md
+++ b/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/SKILL.md
@@ -123,9 +123,11 @@ in it.
   expectation in the project's own code, its documentation, or the error it raises is required by §5,
   and saying why the behavior is wrong is not the same as saying where it breaks.
 
-- **State the goal, not only the step you got stuck on.** R2, R5. *Test:* a sentence names the task
-  you, or the user you stand for, could not complete, in words that do not depend on the project's
-  API.
+- **State the goal where the step you got stuck on may not be the only way to it.** R2, R5. A
+  maintainer who knows another way to the task answers the goal, not the step. A crash, a red build,
+  a typo, or a broken page is its own goal, and the report needs no sentence for it. *Test:* where a
+  reader could know another way to what you were doing, a sentence names the task you, or the user
+  you stand for, could not complete, in words that do not depend on the project's API.
 - **Describe what you did and what the machine did, in order.** R1, R3. Each step has an observable
   result. A step is a command, a click, a request, or a deploy; the result is what you saw after it.
 - **Where the target form disagrees with this skill on order or on the meaning of a field, the form
@@ -170,19 +172,21 @@ in it.
 
 ## 4. Before you file: ownership, currency, duplicates, count
 
-- **Isolate which project owns the defect, and put the evidence in the report.** R1, R2. A symptom
-  seen through a stack is not evidence about any layer in it. Where the project's guide publishes its
-  own isolation procedure, run that one. Where none is published and the failure can be re-run,
-  remove one layer at a time and record each result. Where nothing can be re-run (a production
-  incident, a hosted service, a visual defect), isolate by observation with one thing varied: which
-  layer's code the trace stops in, which browser or theme or platform shows it and which does not,
-  which build first showed it. Report the elimination, not the conclusion. *Test:* the report
-  contains either a sequence a reviewer can re-run whose last step uses only the target project, or
-  the observations that vary one thing at a time and what each showed. Where the defect only appears
-  through a dependency, the last step is the shortest chain that still fails, and the report names
-  the dependency that stays and why: either it was removed and the failure went with it, or the
-  symptom cannot exist without it. For a request there is no failing run, and the argument comes from
-  the contract instead (`references/request-genre.md`).
+- **Isolate which project owns the defect, where more than one could, and put the evidence in the
+  report.** R1, R2. A symptom seen through a stack is not evidence about any layer in it. Where the
+  symptom sits in the project's own files, as a typo, a dead link, or a crash whose trace stops in
+  its code, the place the report names is the evidence, and no isolation is owed. Where the
+  project's guide publishes its own isolation procedure, run that one. Where none is published and
+  the failure can be re-run, remove one layer at a time and record each result. Where nothing can be
+  re-run (a production incident, a hosted service, a visual defect), isolate by observation with one
+  thing varied: which layer's code the trace stops in, which browser or theme or platform shows it
+  and which does not, which build first showed it. Report the elimination, not the conclusion.
+  *Test:* the report contains either a sequence a reviewer can re-run whose last step uses only the
+  target project, or the observations that vary one thing at a time and what each showed. Where the
+  defect only appears through a dependency, the last step is the shortest chain that still fails,
+  and the report names the dependency that stays and why: either it was removed and the failure went
+  with it, or the symptom cannot exist without it. For a request there is no failing run, and the
+  argument comes from the contract instead (`references/request-genre.md`).
 - **Reproduce on a version the project still supports, and say which.** R1, R2. A defect already
   fixed in a release you did not test is a common reason a report comes back as not reproducible. For
   a team's own project, the supported version is the release that is deployed or the branch the team
@@ -194,7 +198,9 @@ in it.
   the last good and the first bad, and the bisected commit where you have it.
 - **Search for the report, and act on what you find.** R1, R4. Search the tracker with closed and
   resolved items included, or the list archive where reports travel by email, and write the nearest
-  hit into the report with what makes yours different. An open report of the same defect takes your
+  hit into the report with what makes yours different. The nearest hit is the closest item the
+  search returned, one with another symptom included: the sentence on the difference spares a
+  triager the same search. An open report of the same defect takes your
   evidence as a comment, not a second report, unless the project's process says otherwise. The
   comment carries the version you saw it on, what in your case differs from the thread, and your
   transcript where the thread has none or a different one; it restates nothing the thread already
@@ -205,8 +211,10 @@ in it.
   names the nearest hit and the difference in one sentence, and the query goes to the hand-over
   note. An open pull request that already makes the change is the nearest hit; whether a comment
   there serves better than a new report is for the person filing (§10). Where the search
-  found nothing, the sentence that says so carries the query, because a null result establishes
-  nothing on its own and a reader can judge it only by the query. Where you cannot reach
+  found nothing, the report says so only in a slot the form or the genre has for what you searched,
+  and the sentence there carries the query, because a null result establishes nothing on its own
+  and a reader can judge it only by the query; with no such slot, the query goes to the hand-over
+  note. Where you cannot reach
   the tracker, the hand-over note (§10) carries the queries the person filing should run; an
   unreachable tracker is a gap to hand over, not a step to drop.
 - **File one report per owner, one expected block per independently actionable problem, and describe
@@ -218,8 +226,10 @@ in it.
   issue (a step 2 lookup), and two linked reports where they share no component or the guide asks
   for one problem per issue. Two outcomes a maintainer cannot fix separately are one block. Where
   you cannot tell, file separately and link the two: a maintainer can merge two reports and cannot
-  split one. Each report says what it depends on: nothing, the other report, or a coordinated change
-  on both sides, as in a protocol change that needs the client and the server together.
+  split one. Where the count produced several reports, or a related report is known, each report
+  says what it depends on: nothing, the other report, or a coordinated change on both sides, as in a
+  protocol change that needs the client and the server together. A single report with no known
+  relative says nothing about dependencies.
 - **Obey the project's routing.** R1. Contact links, "ask here instead" lines, issue types, and
   component questions decide where this belongs. A correct report in the wrong queue is moved or
   closed, and either way it waits. A suspected vulnerability never goes to a public tracker, forum,
@@ -250,26 +260,29 @@ Send every expected block through seven questions in order. The first "no" is th
    offset, a line number, or an array index, keep the ordinal and put the content beside it.
 1. **Question 4. Is the grounding named, and how strong?** State what the expectation rests on,
    naming something fetchable, in the block or in a section of its own that the block points to.
-   Seven sources, strongest first. (1) The project's own documentation or specification, which
-   includes its compatibility promise, so a documented or tested behavior that changed with no
-   changelog entry, a public API a semantic versioning statement covers, and a behavior an earlier
-   release the project still supports had, with the last good and the first bad named, are all
-   grounded here, whether or not a page states the behavior; where the project's compatibility
-   statement excludes undocumented behavior, a regression of such behavior is source 6. (2) Runtime
-   logic, meaning a crash, an assertion, or an error the project itself raises. (3) The expectation
-   of its user community. Weaker: (4) an industry standard the project does not claim to implement,
-   (5) another product's behavior, (6) a behavior the project never documented and you relied on,
-   and (7) your own preference. The order is not taste: maintainers act on the first three, a report
-   grounded only in the next three is the one commonly closed as invalid, and a personal preference
-   is weak because nothing outside you supports it. Use a weak grounding where it is all you have,
-   and say what it rests on in plain words, such as "I am the only case I know of"; do not write the
-   word "weak" into the report. Where the artifact follows the rule you expect everywhere except in
-   the place you report, as with a file that pins every call but one, that consistency supports the
-   block once you have checked that the exception has no stated reason: a comment, a document, or a
-   difference in what it does. It is not the project's specification. Name the strongest grounding
-   first, and add another only where it establishes a requirement the first does not: a policy the
-   project is bound by, such as one of the organization that owns it, or a constraint of the person
-   asking, attributed to them, that explains why an existing option does not serve them
+   Where the observation shows the expectation by itself, as a crash, a misspelled name beside the
+   right one, or a link that returns 404 does, the observation is the grounding and needs no
+   sentence of its own. Seven sources, strongest first. (1) The project's own documentation or
+   specification, which includes its compatibility promise, so a documented or tested behavior that
+   changed with no changelog entry, a public API a semantic versioning statement covers, and a
+   behavior an earlier release the project still supports had, with the last good and the first bad
+   named, are all grounded here, whether or not a page states the behavior; where the project's
+   compatibility statement excludes undocumented behavior, a regression of such behavior is source
+   6. (2) Runtime logic, meaning a crash, an assertion, or an error the project itself raises. (3)
+   The expectation of its user community. Weaker: (4) an industry standard the project does not
+   claim to implement, (5) another product's behavior, (6) a behavior the project never documented
+   and you relied on, and (7) your own preference. The order is not taste: maintainers act on the
+   first three, a report grounded only in the next three is the one commonly closed as invalid, and
+   a personal preference is weak because nothing outside you supports it. Use a weak grounding where
+   it is all you have, and say what it rests on in plain words, such as "nothing in the
+   documentation promises this; it rests on our own setup"; do not write the word "weak" into the
+   report. Where the artifact follows the rule you expect everywhere except in the place you report,
+   as with a file that pins every call but one, that consistency supports the block once you have
+   checked that the exception has no stated reason: a comment, a document, or a difference in what
+   it does. It is not the project's specification. Name the strongest grounding first, and add
+   another only where it establishes a requirement the first does not: a policy the project is bound
+   by, such as one of the organization that owns it, or a constraint of the person asking,
+   attributed to them, that explains why an existing option does not serve them
    (`references/request-genre.md`).
 1. **Question 5. Was every claim about today's behavior observed, or read from a document?** The
    expected behavior may not exist anywhere yet, so nothing runs it. Everything you say around it
@@ -303,7 +316,9 @@ all it rests on. Worked repairs: `references/worked-cases.md`.
 
 ## 6. Evidence and the reproducer
 
-- **Every claim carries its source.** R1, R2. There are four kinds, and the report says which:
+- **Every claim carries its source.** R1, R2. There are four kinds, and the report says which
+  wherever a reader could take one for another; a report whose evidence is all your own pasted
+  output needs no label. The kinds:
   reproduced by you in this session, with the transcript; observed by the reporter or another
   person, with their transcript, log, or recording and their name or role; documented, with the
   document; inferred, and marked as such. The inferred kind is the kind of a causal analysis no
@@ -336,8 +351,9 @@ all it rests on. Worked repairs: `references/worked-cases.md`.
   name (`references/question-and-support-ticket.md`). In the organization's own tracker or chat the
   real names stay, because the reader finds the service, the class, and the host by them; where one
   report has to serve both readers, the sanitized copy is a second document. Code that is public, on
-  GitHub, GitLab, or a package registry, is named and linked as it is. Say in one sentence that
-  names were changed and what kinds of value were removed; do not list the originals. Two kinds of
+  GitHub, GitLab, or a package registry, is named and linked as it is. Where you changed or removed
+  anything, say in one sentence that names were changed and what kinds of value were removed; do not
+  list the originals, and where nothing changed, say nothing. Two kinds of
   content take the changes differently. Captured evidence (a log, a trace, an incident record) is
   redacted in place and labeled as redacted; nothing re-runs it, because the event is past. A
   reproducer whose inputs you changed is re-run before it ships, under the run rule below, because a
@@ -391,12 +407,15 @@ all it rests on. Worked repairs: `references/worked-cases.md`.
   becomes: the image was taken with default settings or a fresh profile where the defect survives
   them, and the build is visible in it or stated beside it. The redaction rule reads the image like
   any other evidence: document text, file names, and account names in it are content.
-- **Give the version of the target project and of every layer between it and the symptom.** R1, R4.
-  For an application on a device, the identifier is the build number with the platform and the OS
+- **Give the version of the target project and of every layer between it and the symptom whose
+  behavior the symptom could depend on.** R1, R4. A misspelled name in a README fails under any
+  version of the tool that reads it, and the report gives the page and its commit, not the tool's
+  version (§4). For an application on a device, the identifier is the build number with the platform and the OS
   version, not the marketing version alone. For a deployment, the chain includes the cluster or
   platform version, the operator or chart version, and the values or the resource that produced the
   failure, with private values substituted. *Test:* every tool, runtime, browser, operating system,
-  or service named in the reproduction chain has a version or an identifier somewhere in the report.
+  or service in the reproduction chain whose version could change the outcome has a version or an
+  identifier somewhere in the report.
 - **Where the project runs reproducers for you, use it and link the run.** R1, R2. A playground, a
   build scan, a CI job for reproducers, or a sandbox the project hosts produces a run a triager can
   open, which no sentence in your report is. A suspected vulnerability never goes there (§4).
@@ -461,11 +480,17 @@ report you review is held to all of them whoever wrote it.
   go in the body. Your own sections may sit inside a field or after the form's last field; they
   never replace one. An optional field you have nothing for, or nothing that passes the reader
   deletion test (§7), is left blank; a required one never.
-  Where there is no form and no guide, the sections of a defect report are these, in this order:
-  what you did and what you observed, with the pasted output; what you expected and what that rests
-  on; the version of every layer; the reproducer; the workaround where one exists; the analysis,
-  marked. Any form's order replaces it. A request and a question take the slots their references
-  name, in that order.
+  Where there is no form and no guide, a defect report opens with the core (§7): what you did and
+  what you observed, with the pasted output, and what you expected. The parts below follow it in
+  this order, each only where its condition holds: what the expectation rests on, where the core
+  does not show it (§5, question 4); the version of every layer, where the symptom could depend on
+  more than the project's files at the commit the report names (§6); the reproducer, where
+  reproducing takes more than opening the place the report names or running the command it pastes;
+  the workaround, where one exists; the analysis, marked, where you have one. A report whose parts
+  fit in a few sentences carries no headings: a misspelled name in a document is a title and two
+  sentences (`references/worked-cases.md`, case 7). Any form's order replaces this one. A request and
+  a question take the slots their references name, in that order, under the same rule: a slot whose
+  condition does not hold is left out, and one that fits in a few paragraphs carries no headings.
 - **A required field you have no evidence for says what is missing, not a plausible guess.** R1, R2.
   "Not established: I could not test on Windows" is usable. An invented environment is worse than a
   blank. The same sentence in an optional field is noise: leave the field blank.
@@ -520,21 +545,22 @@ file of its own, the command that files it with `--body-file`, and the note outs
 
 ## 11. Review checklist
 
-Run it over a draft, yours or someone else's. For a report filed in a tracker or sent to a list,
-every item gets an answer, "none" included. The answers are the reviewer's, not the report's: an
-item is answered by pointing at a sentence the report already has, or in the hand-over note, and a
-sentence added to the report to answer an item passes the reader deletion test (§7) first. A
-report to a team's own backlog owes every item, with
-Ownership, Duplicates, and Redaction reduced as `references/project-conventions.md` says; an issue
-you file in your own repository to fix yourself owes the same, and its Ownership, Duplicates, and
-Disclosure answers are one line each. A question owes every item except Expected behavior and
-Analysis, which it does not carry, and it owes the Question or support ticket item below. A support
-ticket owes every item, with Currency, Reproducer, Ownership, Duplicates, and Grounding read through
-the table in `references/question-and-support-ticket.md`. A comment on an existing report owes
-Channel, Currency, Execution, Attribution, Redaction, Disclosure, the comment half of Duplicates,
-and Reproducer for the transcript it pastes, and Expected behavior where it adds an expected
-outcome. A colleague message owes only the items its reference table keeps, and the Colleague
-message item below.
+Run it over a draft, yours or someone else's. An item applies only where the rule it asks about
+applies, and each rule above says when that is; an item whose condition the draft does not meet is
+skipped, not answered with "none". An item that applies is answered by pointing at a sentence the
+report already has, or by naming the finding. The answers are the reviewer's, not the report's: they
+go in the review or the hand-over note, and a sentence added to the report to answer an item passes
+the reader deletion test (§7) first. A report to a team's own backlog is read against every item,
+with Ownership, Duplicates, and Redaction reduced as `references/project-conventions.md` says; an
+issue you file in your own repository to fix yourself is read the same way, and its Ownership,
+Duplicates, and Disclosure answers go in the hand-over note where they name anything, not in the
+issue. A question owes every item except Expected behavior and Analysis, which it does not carry,
+and it owes the Question or support ticket item below. A support ticket owes every item, with
+Currency, Reproducer, Ownership, Duplicates, and Grounding read through the table in
+`references/question-and-support-ticket.md`. A comment on an existing report owes Channel, Currency,
+Execution, Attribution, Redaction, Disclosure, the comment half of Duplicates, and Reproducer for
+the transcript it pastes, and Expected behavior where it adds an expected outcome. A colleague
+message owes only the items its reference table keeps, and the Colleague message item below.
 
 - Channel: is this the place the project names for this kind of report, and is the markup the one it
   renders?
@@ -548,33 +574,37 @@ message item below.
   sentence pass the reader deletion test, and past about 300 words of prose, was it read sentence by
   sentence? Does every optional field carry only what passes the test, and is every pasted output
   trimmed to the lines the report points at (§7)?
-- Goal: is the task you could not finish stated, and not only the step you got stuck on?
+- Goal: where a reader could know another way to what you were doing, is the task you could not
+  finish stated, and not only the step you got stuck on?
 - Routing: does the project want this here, does the report match none of its redirect conditions,
   where you are not sure it is a defect, does the report say so and go where questions go, and where
   it may be a vulnerability, is it kept out of the public queue, the public search, and any public
   reproducer run?
-- Ownership: is the isolation in the report as re-runnable steps or as observations with one thing
-  varied, for a request as the contract argument, or only as a conclusion?
+- Ownership: where more than one project could own the defect, is the isolation in the report as
+  re-runnable steps or as observations with one thing varied, for a request as the contract
+  argument, or only as a conclusion?
 - Currency: is the version an identifier that resolves to one build, inside the support window, the
   same one the reproducer declares, and for a regression are last good and first bad both stated?
-- Duplicates: is the nearest hit in the report with what makes this one different, is the query
-  recorded where §4 puts it, and does an open report of the same defect get a comment rather than a
-  second report, carrying the version, the difference, your transcript where the thread lacks one,
-  and nothing the thread already says?
+- Duplicates: where the search found something, is the nearest hit in the report with what makes
+  this one different; is the query recorded where §4 puts it; and does an open report of the same
+  defect get a comment rather than a second report, carrying the version, the difference, your
+  transcript where the thread lacks one, and nothing the thread already says?
 - Count: how many owners, so how many reports; under one owner, how many independently fixable
   problems, so how many expected blocks in one report where they share a component, or linked reports
-  where they do not or the project asks for one problem per issue; and does each report say what it
-  depends on?
+  where they do not or the project asks for one problem per issue; and where there are several
+  reports or a related one is known, does each say what it depends on?
 - Expected behavior, for a filed report: run the seven questions of §5 over every block, and name which
   question failed.
-- Grounding: which of the seven sources is it, and is a compatibility promise or a documented
+- Grounding: where the core does not show the expectation, which of the seven sources is it, and
+  is a compatibility promise or a documented
   behavior that changed counted as the project's own specification, unless the project's
   compatibility statement excludes undocumented behavior?
 - Execution: does every claim about what a tool does today carry a transcript, an attributed
   observation, or a cited document, does a claim about a run carry a run, and is a proposed
   rendering marked as one possible shape?
-- Attribution: does each transcript, log, or recording say who produced it, and is nothing the reporter
-  observed written as if you reproduced it?
+- Attribution: where a reader could take one kind of evidence for another, does each transcript,
+  log, or recording say who produced it, and is nothing the reporter observed written as if you
+  reproduced it?
 - Analysis: is the block marked with its confidence, does the report stand when you delete it, and
   does any sentence you wrote name the cause inside the symptom or the steps?
 - Workarounds: is a setting that works placed after everything that states the problem, or in the
@@ -586,9 +616,10 @@ message item below.
   nothing outside the target project or name the layer that stays and why, does the pasted output
   carry incidental detail and match the reproducer's own identifiers, does each step have an
   observable result, is the failing output pasted as text where it is text, does every layer in the
-  chain carry a version, and where the project runs reproducers, is the run linked, unless the
-  defect may be a vulnerability? Where the reproducer came from someone else's draft, was it read
-  before it ran, and was the run authorized and isolated or marked as not established?
+  chain whose version could change the outcome carry one, and where the project runs reproducers, is
+  the run linked, unless the defect may be a vulnerability? Where the reproducer came from someone
+  else's draft, was it read before it ran, and was the run authorized and isolated or marked as not
+  established?
 - Observation set, where nothing reproduces on demand: count, window, rate, first-seen build,
   correlations, and the attempts made and their results; for a crash on a user's device, the crash
   report by its ID, the device and OS versions, and the user's steps attributed to the user?
@@ -603,15 +634,17 @@ message item below.
   except an identifier the reader finds the resource by, and where it does not, are the real names
   kept; where a personal datum is the failing input, was a synthetic value tried in its place; does
   the reproducer still run with no placeholder in its way; was it re-run after the substitution; is
-  captured evidence labeled as redacted; and does one sentence say what was changed?
+  captured evidence labeled as redacted; and where anything was changed, does one sentence say
+  what?
 - Disclosure: does the project ask anything of a report written with a tool, and is it answered?
 - Form: do the form's fields, or the fields the person filing named, appear by name in that order,
   does each carry what its label asks for, are your own sections inside or after them and never in
   place of one, does every required field carry an observation or an explicit "not established", is
-  every optional field you had nothing for left blank, and where there is no form, are the sections
-  the ones §8 names, in its order?
-- Request: are the slots of `references/request-genre.md` present, and does it pass the API
-  deletion test?
+  every optional field you had nothing for left blank, and where there is no form, does the report
+  open on the core and carry only the parts of §8 whose condition holds, in its order?
+- Request: does it state the problem and the acceptance criterion, does it carry each other slot of
+  `references/request-genre.md` where that slot's condition holds, and does it pass the API deletion
+  test?
 - Question or support ticket: are the slots of `references/question-and-support-ticket.md` present,
   and is the ask stated?
 - Colleague message: is the ask in the first message, is what you ruled out stated where you ruled
diff --git a/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/references/colleague-message.md b/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/references/colleague-message.md
index c861450b..73c5bd73 100644
--- a/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/references/colleague-message.md
+++ b/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/references/colleague-message.md
@@ -7,13 +7,13 @@ rules of the skill hold, which change shape, and which lapse; a rule not listed
 | Rule | In a message to a colleague |
 | --- | --- |
 | Symptom first (§3) | Holds for the first line. In a shared repository a commit, a branch, or a symbol is shared vocabulary, so "main is red since abc123, run link" is a symptom, not internals |
-| The goal, not only the step (§3) | Holds |
+| The goal, not only the step (§3) | Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none |
 | Causal analysis marked with its confidence (§3) | Holds, and the analysis may come right after the symptom, ahead of the steps: a colleague who shares the code often wants the theory early. The message still says what you saw independently of it |
 | Expected behavior (§5) | Reduced to one line each: the literal or relation you expect and what you got, where the symptom line does not say them already. "Checkout spins" says both. The seven questions are not run on a chat message |
 | Evidence attributed, nothing invented (§6) | Holds. A CI run counts by its link; a step a colleague ran is theirs |
 | Secrets removed, private names substituted (§6) | Secrets out: a token in a pasted log is a token in the chat history. Private names stay; the reader shares them |
-| Failing output pasted as text (§6) | Holds for the error text; a screenshot may accompany it, never replace it |
-| Reproducer (§6) | The command and its output where a command shows the failure, without packaging it as a project or reducing it; for something you saw on a screen, what you did and where |
+| Failing output pasted as text (§6) | Holds for the error text; a screenshot may accompany it, never replace it. Where a run link holds the rest, paste the lines that carry the claim and say nothing about the trim |
+| Reproducer (§6) | The command and its output where a command shows the failure, without packaging it as a project or reducing it; for something you saw on a screen, what you did and where. The versions of your tools only where the failure could depend on them; a failure CI shows too does not |
 | Summary first, no speculative consequences (§7) | Hold: the ask in the first message is the summary, and a consequence you did not observe stays out |
 | Ownership and currency (§4) | Reduced to naming the branch or the build where it is not the obvious one |
 | Duplicate search, routing, form lookup, the project's reproducer service | Lapse |
diff --git a/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/references/project-conventions.md b/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/references/project-conventions.md
index 67e2c4f3..1e041968 100644
--- a/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/references/project-conventions.md
+++ b/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/references/project-conventions.md
@@ -79,13 +79,13 @@ service and the request or the input that fails, unless the failure crosses a se
 because the repository path already names the owner. The duplicate search is the backlog itself,
 including what was closed as not now. The private names of §6 stay as they are, because the channel
 does not leave the organization; secrets still come out. What does not change is the
-expected-behavior test and, for a request, the acceptance criterion and the non-goals, the two slots
-a backlog item most often lacks. The opening still states the symptom first, and its subject may be
+expected-behavior test and, for a request, the acceptance criterion, the slot a backlog item most
+often lacks. The opening still states the symptom first, and its subject may be
 internal: a class, a service, or a commit is shared vocabulary here, as in a colleague message, as
 long as the paragraph says what the caller or the user observed. An issue you file to fix yourself
 owes the symptom, the version, and the reproducer or the observation, because the reader of the
-closed issue months later has only them; ownership, duplicates, and disclosure are answered in a
-line each.
+closed issue months later has only them; ownership, duplicates, and disclosure need no line in
+it.
 
 ## A vendor's support form
 
diff --git a/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/references/request-genre.md b/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/references/request-genre.md
index 8a13677b..5465737d 100644
--- a/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/references/request-genre.md
+++ b/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/references/request-genre.md
@@ -7,8 +7,8 @@ for, because it does not exist; every claim about today's behavior still carries
 the document it rests on (question 5 of the skill's expected-behavior test), and a demonstration of
 what the current release does is usually the strongest section of a request. The reproduction on a
 supported version is replaced by confirming that the current release does not already do this, and
-the duplicate search by finding whether someone asked before, which the prior-proposals slot below
-carries. Ownership does not lapse: where the behavior sits between two projects, say which one owns
+the duplicate search by finding whether someone asked before; what it found goes in the
+prior-proposals slot below. Ownership does not lapse: where the behavior sits between two projects, say which one owns
 the contract and why it is the right addressee. Only the method changes, because there is no failing
 run to bisect, so the argument comes from the contract rather than from a command sequence.
 
@@ -34,24 +34,33 @@ the end; a maintainer decides whether to ask for it, and the request has to stan
 
 ## The slots
 
+Every request carries the first two. Each other slot appears only where its condition holds, and a
+two-paragraph request often needs none of them. A slot is what the request says, not a heading: a
+request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting
+that does not serve you is stated beside the problem and not again under alternatives.
+
 - **The problem.** A task you could not complete, in your own vocabulary. Not "the API lacks X".
-- **Who else is blocked, and what it costs.** Both directions: the cost of doing it and the cost of
-  leaving it undone. Name a party other than yourself, or say explicitly that you are the only known
-  case. A maintainer's first question is how far the problem extends.
 - **The acceptance criterion: how anyone will know it worked.** One sentence that could become a
   test or a measurement. Phrasing it as a question the project can answer later beats any ritual
   template.
-- **What is out of scope.** A non-goals sentence keeps the discussion from expanding into the change
-  you did not ask for. Maintainers use it to bound the review.
-- **Whether it has been proposed before, and how yours differs.** A link to the prior discussion, or an
-  explicit statement of what you searched. This is the slot §4 of the skill sends the query to; some
-  processes make it a required field.
-- **Alternatives, including your workaround.** In a slot of their own below the problem statement,
-  subordinate, and stated with why each was ruled out. Ruling something out is information about your
-  requirements; leading with it is a frame that undercuts the request. One kind moves: a setting you
-  tried that does **not** solve the problem is a negative result rather than an alternative, and it
-  belongs with the problem statement, under a heading or in a sentence that says it does not fix it,
-  as §3 of the skill says.
+- **Who else is blocked, and what it costs, where you know or the change is costly.** Where you know
+  of a party other than yourself, or of what leaving it undone costs, name them. Where the change
+  costs the project something a maintainer will weigh, such as a new dependency, a changed default,
+  or an API to support, a maintainer first asks how far the problem extends: name the party, or say
+  that you are the only known case.
+- **What is out of scope, where the request could be read as asking for more.** Where a maintainer
+  could assume a related change comes with yours, one non-goals sentence names it and keeps the
+  review bounded.
+- **Whether it has been proposed before, and how yours differs, where the search found something or
+  the process asks.** A link to the prior discussion and the difference in one sentence. Where the
+  process makes what you searched a required field, the query goes there; otherwise a search that
+  found nothing goes to the hand-over note, as §4 of the skill says.
+- **Alternatives, where you considered one a maintainer would suggest.** In a slot of its own below
+  the problem statement, subordinate, and stated with why it was ruled out. Ruling something out is
+  information about your requirements; leading with it is a frame that undercuts the request. One
+  kind moves: a setting you tried that does **not** solve the problem is a negative result rather
+  than an alternative, and it belongs with the problem statement, in a sentence that says it does
+  not fix it, as §3 of the skill says.
 - **A sketch, optional and labeled.** A mock-up, a snippet, or before-and-after code helps a
   maintainer see the shape you mean. It sits below the problem statement and is marked as one possible
   shape, not as the requirement. Separate the requirement from the rendering explicitly: say which
@@ -63,15 +72,15 @@ The grounding order in the skill applies here too, and it costs more here. A req
 in "another product does it this way" or in personal preference is the shape maintainers close.
 Ground it in a task the project's own documentation says it supports, in an error the project itself
 raises, or in users who hit the same wall. A genuinely new need has no documented promise behind it,
-and that does not disqualify it: the grounding is then the task, who has it, and what it costs them
-today, stated as such. Evidence of a defect and justification for an improvement are different
+and that does not disqualify it: the grounding is then the task and what it costs today, stated as
+such, with who else has it where you know. Evidence of a defect and justification for an improvement are different
 things; a request does not borrow the language of a defect report to look stronger.
 
 ## A request in a team's own backlog
 
 The forms and guides the skill reads in step 2 rarely exist there; what stands in for them is in
-`project-conventions.md`. The slots above still apply, and the acceptance criterion and the
-non-goals are the two a backlog item most often lacks.
+`project-conventions.md`. The slots above still apply, and the acceptance criterion is the one a
+backlog item most often lacks.
 
 ## What the request does not owe, and the backport ask
 
diff --git a/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/references/worked-cases.md b/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/references/worked-cases.md
index 05128214..7a571756 100644
--- a/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/references/worked-cases.md
+++ b/agent-packages/problem-report-authoring/.apm/skills/problem-report-authoring/references/worked-cases.md
@@ -2,9 +2,11 @@
 
 Open this when an expected block failed the test in the skill and you need the repair, or when you
 want to see the rules applied end to end. Each case pairs a draft that failed a rule with the report
-that was accepted. All six cases come from one investigation into test reporting in a build tool and
+that serves. Cases 1 to 6 come from one investigation into test reporting in a build tool and
 a test framework, so they show the rules on a library defect with a reproducer; the rules they
-illustrate are the skill's, not the ecosystem's. Both accepted reports are public and worth opening:
+illustrate are the skill's, not the ecosystem's. Case 7 is constructed rather than taken from a
+project, and shows the short end: a report that is only its core. Both accepted reports of cases 1
+to 6 are public and worth opening:
 [gradle/gradle#39079](https://github.com/gradle/gradle/issues/39079) and
 [junit-team/junit-framework#6041](https://github.com/junit-team/junit-framework/issues/6041).
 
@@ -89,6 +91,25 @@ The draft that failed the same test traced the defect into a Gradle class inside
 states the current behavior. Deleting its marked reasoning left the report standing, so it passed the
 first question; the trace inside the symptom failed the second.
 
+## Case 7: a misspelled name with nothing past the core
+
+The draft for a misspelled environment variable on a configuration page carried five headings: the
+observation, the expected name, the operating system and the version of the service it was run
+against, the commit that introduced the misspelling, and the search that found nothing. Every part
+was true, and every part past the core failed its condition in §8 of the skill: the name the code reads is the
+expectation and its grounding, the service ignores the misspelled name on every version, and nobody
+needs the history to fix one word. The report that serves is the core and a title:
+
+```markdown
+Configuration page names `LOG_LEVL`; the service reads `LOG_LEVEL`
+
+The "Logging" section of `docs/configuration.md` (at `9c41e07`) tells you to set `LOG_LEVL=debug`.
+The service ignores that variable and keeps logging at `info`; `LOG_LEVEL=debug` switches it to
+`debug`, and `LOG_LEVEL` is the name `config/env.go` reads.
+```
+
+The search queries, the history, and the offer of a pull request go in the hand-over note.
+
 ## Published before-and-after pairs worth copying
 
 These come from projects' own guidance rather than from the two reports above.
~~~~~

## Change 4

### `SKILL.md` after the change

~~~~~markdown
---
name: test-authoring
description: >-
  Load before writing, editing, or reviewing a test in any language, and at the end of a coding task
  that changed behavior ("fix the bug"): the change owes tests, and this skill decides which. Also
  load when asked whether a change is tested enough, at which level a test belongs, why a test is
  flaky, whether a test could fail at all, how to name a case, how related cases share their
  setup, whether several cases may share one check, whether a new test takes its file's shape or
  reuses its helpers, which assertion to use and what it prints, how to fake a dependency, when a
  property-based or exhaustiveness test is owed, or how to read a mutation or coverage report. Its
  references cover JUnit 4, JUnit 5 and 6, AssertJ, Truth, Hamcrest, Mockito, jetCheck, ArchUnit,
  pytest, Go testing and testify, cargo test, Jest, Vitest, and node:test. Wording belongs to the
  developer-style skill of the repository's language, and the comment above a test to the
  doc-comment skill of its programming language; load those too.
---

# Authoring a test

This skill governs **what a test establishes, at which level, with which inputs, and how its failure reads**. Wording,
tone, and the phrasing of a name or a message once its content is decided belong to the developer-style skill of the
language the repository writes in: `english-developer-style` unless the repository's instructions name another, such
as `russian-developer-style` or `french-developer-style`; load it too. The comment or docstring above a test belongs
to the doc-comment skill of its programming language (`javadoc-authoring`, `godoc-authoring`, `pythondoc-authoring`,
`rustdoc-authoring`, `jsdoc-authoring`). The commit message and the pull request description belong to
`change-description-authoring`.

Where the expected value is unknown and has to be learned by querying another system (a legacy service being ported, a
vendor binary without source, a reference stand that answers a parity or golden suite), which questions to send it is
`blackbox-test-design`'s subject; load it too. This skill still governs each test that carries a question.

## 0. Which references to open

The rules below hold in every framework. What each framework prints, which of its assertions carry the values, where
the message goes, and how a case is named are in `references/`, one file per **role** a library plays in the test,
grouped by ecosystem. **Before writing the first assertion, read the file for the project's test engine and the file
for its assertion library** (a matcher library on JUnit adds the JUnit assertions file, as the rule on report forms
below says). Open the other roles' files where the change calls for them, and no other.

| Role | Decides | Files |
| --- | --- | --- |
| Test engine | The container and the name in the report (§7), parameterized case names, random order (§8) | `java/junit5.md` (JUnit 5 and 6), `java/junit4.md`, `python/pytest.md`, `go/testing.md`, `rust/libtest.md`, `javascript/jest.md`, `javascript/vitest.md`, `javascript/node-test.md` |
| Assertion library | Which call prints the operands, the operand order, where the message goes, grouped assertions, error assertions (§7) | `java/junit5-assertions.md`, `java/junit4-assert.md`, `java/assertj.md`, `java/truth.md`, `java/hamcrest.md`, `go/testify.md`. pytest, Go `testing`, cargo test, Jest, Vitest, and `node:test` are both engine and assertions, and their engine file covers this role |
| Test doubles | How the shapes of §5 and §6 look in the library, what a verification failure prints | `java/mockito.md` |
| Property-based testing | The seed, the reproducer, the explicit example a counterexample becomes (§4) | `java/jetcheck.md` |
| Structural tests | The test on an open set of classes (§4) | `java/archunit.md` |
| Mutation | What the tool's verdicts mean (§1, §10) | `mutation-tools.md`, one table covering every ecosystem |

Which files, in this order:

1. **The repository's instructions name the stack.** A line such as `Tests: JUnit 5 engine, JUnit 5 assertions; Mockito
   for doubles; jetCheck for property-based tests; ArchUnit for structural tests` selects the files, and nothing else is
   opened. Where the line is missing, propose it in one sentence: to the user where the session has one, in the review
   where the task is a review, and in the pull request description otherwise. The proposal edits no file. Write the line
   into the repository's instructions file (`AGENTS.md`, `CLAUDE.md`) only after the user agrees. A change made with no
   user to ask, a change to a repository that somebody else maintains, and a review all stop at the proposal. Where the
   instructions file is generated, as its header or the repository's build shows, the agreed line goes into the source
   the file is generated from. An edit to the output is lost at the next generation. Where the repository has no
   instructions file, ask the user whether to add the line in a new `AGENTS.md`, and create no instructions file
   unasked. A change that finds the line present adds to it only a fact about the harness that the change had to
   establish (§7), under the same condition. The line names the major version where the reference files split by it
   (`junit4.md`, `junit5.md`). Besides the libraries, it may carry a rule that decides how a new test is written, such
   as a library new tests do not use. For a harness that has no reference file here, the project's own or a library's,
   it also says whether one call of the harness reports every mismatch and how it names each case (§7). Maintainers may
   write their tests as if a harness reported every mismatch, or named each case by content, before it does, and accept
   a harder diagnosis until the harness does; the line then says so (§7). It may name the follow-up that asks a harness
   for what it lacks, such as a label (§7). It carries no more: no rationale, and nothing about one test.
2. **Otherwise the imports of the nearest existing test of the same unit decide** (`org.junit.jupiter` against
   `org.junit.Test`, `org.assertj` against `org.junit.jupiter.api.Assertions`), then the build file. §9 already
   requires reading that test. In a repository with more than one test stack, the stack is the module's, not the
   repository's: the nearest test and the module's build file decide, and a stack line in the module's own
   instructions beats one at the root.
3. **The report rules of §7 come from the assertion library's file, never from the engine's.** `assertAll` is
   JUnit's grouping and `assertSoftly` AssertJ's; a project on AssertJ does not get the JUnit form because its engine
   is JUnit. A matcher library on JUnit (Hamcrest, Truth) borrows grouping and throw assertions from the JUnit
   assertions file, so such a project opens both.
4. **A reference is written for the latest minor of the major it names**, and marks no minor of its own. Where the
   project resolves an older minor and a call the reference names does not exist there, use the form that does. The
   compiler says so on the JVM, in Go, and in Rust; pytest, Jest, Vitest, and `node:test` say so at collection or on
   the first run; and the resolved version is one `grep` of the lock or build file away when a call looks new. A
   file covers one major, and where two majors differ in how a test is written they have two files (`junit4.md`,
   `junit5.md`).
5. **A role whose library has no file here** (Spock, Kotest, RSpec, PHPUnit, xUnit.net, GoogleTest, a doubles
   library other than Mockito, a property tool other than jetCheck) still follows the section that names the role.
   Take §7's report rules from the library itself: write one deliberately failing assertion in each form the change
   needs, read what it prints, and keep the form that prints the operands. Do not substitute the nearest file: a
   JUnit form inside an AssertJ test compiles and reports worse.

## 1. The correction that matters most

**A test exists to fail.** Its value is the production change it would catch, and a test that stays green under every
change of the code has established nothing, however many assertions it carries. The writer of the test is usually the
writer of the change, is rewarded when the suite is green, and can reach green by asserting less, by mocking the unit
under test, by computing the expected value with the code under test, or by restating the implementation. Every rule
below therefore says what a reviewer checks, because the letter of a rule can be satisfied by a test worth nothing.

**The test for a test is the change that breaks it, not the run that passes it.** Before writing the body, name the
production change that would make this test fail, and confirm that the change is a bug and not a decision. If the only
thing that would fail the test is a renamed field, a reordered call, or a changed constant, the test guards a decision
and will fire on the next redesign while sleeping through the next bug (§5, the change detector). If nothing you can
name would fail it, do not write it.

Two oracles turn that judgment into evidence, and a reviewer may ask for either:

- **Red on the base commit.** A regression test is observed failing on the code before the fix and passing after it.
  Check that the failure on the base commit names the bug's symptom, not a missing symbol. A test nobody has seen red
  is a claim. Whether the pull request description mentions the red run, and how, is `change-description-authoring`'s
  to decide; where a reviewer asks for the evidence, it is the test in its own commit ahead of the fix, or the failing
  output with its file and line.
- **A surviving mutant on a changed line.** Where the repository runs a mutation tool, read its verdict as the tool
  defines it: *no coverage* is a missing test; a mutant that does not compile is no information; *survived* on a line
  the change touched is a candidate gap, and the writer settles it. A survivor that changes behavior the
  specification defines is a missing or weak test, and the test is strengthened or added; a survivor that changes no
  observable behavior is equivalent, and is explained in the pull request, since no test is owed to tell two
  equivalent implementations apart; a survivor the writer cannot place is reported as unresolved, not as covered.
  Scope the run to the diff.

**A coverage figure is evidence of neither.** A line can be executed by a test that asserts nothing about it, so
`coverage is 92%` in a pull request answers no question about whether a test can fail. Do not offer it, and do not
demand it as the gate; ask for the red run or the mutation verdict.

## 2. The four readers

A test is read in four situations, and the same line is essential to one reader and noise to another. Every rule
below names the reader it exists for.

| Reader | Situation | Holds |
| --- | --- | --- |
| **T1 Red-build reader** | A test just failed, often in CI, often not their own | The runner's report: the container, the test name, the message, the values, the stack trace; frequently no IDE |
| **T2 Reviewer** | Deciding whether a change is adequately tested | The diff of the code and of the tests |
| **T3 Refactorer** | Changing the implementation with the behavior fixed | A green suite, and the expectation that it stays green |
| **T4 Next author** | Adding a case, a feature, or a fix beside existing tests, or reading them as the examples the documentation lacks | The test directory, and the question of where the new test goes and at which level |

The test, applied to every test and every line in it: **name the reader and what they learn from it.** T1 learns what
broke from the report alone; T2 learns which change the test would catch; T3 learns nothing, because a good test does
not mention them; T4 learns where the next case goes.

## 3. What a change owes in tests

**A change owes no test when it cannot change behavior.** A rename, a move, a formatting pass, a comment, and a
regenerated file whose output is unchanged owe nothing; the pull request says so in one line. A dependency bump, a
regeneration whose output moved, and a build or configuration change are the other case: they can change behavior,
and an unchanged green suite is evidence only over the surface that suite already covers. Name that surface, or test
the behavior the bump was made for. A test written for a change that cannot alter behavior asserts the decision
rather than the behavior, which is §5's change detector.

**Otherwise, choose the smallest level at which the changed behavior is observable through the unit's interface, and
state the choice.** Levels are defined by what a test may touch, not by how much code it covers: a small test runs in
one process with no network, database, file system, sleep, or system property; a medium test may use the local
machine; a large test spans machines. These three names are this skill's. Where the repository says unit,
integration, and end to end, unit maps to small, integration to medium or to a small test with a real in-process
dependency, and end to end to large; choose by the definitions above, and write the repository's own name in the pull
request and in the directory the test lands in. A change owes its first test at the smallest level that can observe
it. It owes a second, larger test where that test establishes a failure mode the smaller one cannot: the wiring
between components, the behavior of a real dependency a fake cannot reproduce, persistence, or a contract that
crosses a process boundary (bytes on a socket, a schema, a message format, a value read from the deployment
environment). The process boundary is the usual case, not the definition. Where a larger test that exercises the
path already exists, name it in the pull request instead of adding one.

**A change made for speed or memory owes a test of the behavior it preserves and a measurement of the improvement.**
Assert that the result and the observable state are what they were, on the inputs the optimization special-cases and
on the one it does not. Measure the improvement where the repository measures: its benchmark job, its allocation or
operation-count check, a deterministic count the test can assert (calls to the backend, bytes copied, allocations
under a tracking allocator). Where none exists, the measurement is a before-and-after figure in the pull request with
the conditions it was taken under. A wall-clock bound in an ordinary functional test is §8's assertion range that
excludes valid outputs, and it fails on a loaded CI runner rather than on a regression.

**A deliberate behavior change updates the tests that encode the old behavior, and names them.** Find them before
writing the new test: they are the ones that fail on the change. Each is either updated, because the behavior it
asserted is the behavior that moved, or kept, because it caught a defect in the change. The pull request names every
test whose expectation moved and the behavior that moved with it. A test edited until the suite is green, with no such
sentence, is §5 arriving through the diff of the tests.

**A change to how the system reads or replaces what an earlier version left behind owes a test or a run that starts
from that state, not only from a fresh install.** The state is whatever the earlier version created and the new one
meets: a configuration file, keys or certificates, a persisted format or schema, a cache, a lock file, Kubernetes
objects that an older chart or `kubectl apply` created. Name what the earlier version leaves behind, where the test
gets a faithful copy of it, and the outcome the change promises: it keeps working, it migrates, or it fails with a
message that names the remedy. A faithful copy is a fixture recorded from the earlier version, or the earlier version
installed first and the change applied over it. A fixture that the new code writes and then reads back is not one,
because it tests the format the change agreed with itself. Where the project decides not to automate a one-time
transition, the change owes the documented remedy, verified by running it on the inherited state.

**A change that lets an existing setting reach a consumer it did not reach before owes a test or a run with the values
users already pass through it, not only with the documented example.** List the names the new consumer reads that the
old consumers also read, such as a values key both charts define, and cite the line that reads each. For each name,
give the new consumer a value meant for the old ones and assert what it does with it; the documented example settles
nothing when it means the same to every consumer. Where the value means something else there, the defect is in the
change, not in the test. A fix that keeps the value from the new consumer makes the test a silent case, and it owes the
control of §7: a value of the new consumer's own setting, where it has one, still reaches it.

**A change that replaces a mechanism owes a run of its failures, not only of its success.** A mechanism here is what
brings the system to a state and reports when it cannot: a build target, a wait loop, a client, a deployment step. Two
faults are owed: the one the old mechanism met most often, which its error handling or the CI history shows, and, where
the new one waits in a loop, the fault on which one attempt waits longest. On the second fault, count each attempt at
its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning. Count a
deadline checked before each attempt as overrun by up to one attempt and one sleep. For each fault, name from the old
code how long the old mechanism took to fail and what it printed, run the new one on the same fault, and state both
durations and both outputs in the pull request. Where the new one fails later than the old, it gets a deadline that
bounds the whole wait, last attempt included, at the old one's time to fail; where it prints less, it prints what the
old one printed; either may instead give its reason in the pull request.

The rows below are examples, not a list to match a change against. Write the row a change needs from the rule: name
what the changed behavior is observable through, then ask what a larger test would establish that the small one
cannot.

| Change | First test | Second test | What the reviewer checks |
| --- | --- | --- | --- |
| A bug fix in a private helper | Small, through the caller that reaches the helper, on the input that triggered the bug | None, unless a larger test would establish wiring, a real dependency, or persistence the small test cannot | The test reaches the helper through its caller, not by reflection or widened visibility; the red run on the base commit is in the pull request |
| A new method on a unit's interface | Small, one case per partition and boundary of its inputs (§4), through the method itself | Medium only where the outcome depends on a real dependency a fake cannot reproduce | The partition list against the specification; no mock of a collaborator where a fake exists |
| A change to an error or failure path | Small, on the input that triggers it, asserting the type or the sentinel and the state left behind | None, unless the error crosses a boundary in a form a peer reads | The assertion is on error semantics, not on the message string (§7); the state after the failure is asserted, not only the throw |
| A change to what crosses a process boundary: bytes on a wire, a schema, a message format, a serialized value | Small, feeding recorded or hand-built bytes or records to the reader with no socket or file | Medium, against the real peer or its wire-level fake, because the contract crossed a process boundary | The expected bytes are literals or captures, not produced by the writer under test; the medium test exists or is named |
| A change in a configuration default | Small, asserting the behavior the code shows when nothing is set, through the accessor the rest of the code reads | Medium or large, where the default is read at deployment and the change altered the deployment path | The test asserts the behavior that depends on the default, not that the constant equals itself |
| A change to how state an earlier version created is read or replaced: a file, a key, a schema, a cache, deployed objects | Where code reads the state: small, feeding the reader a copy recorded from the earlier version | Medium or large, installing the earlier version first and the change over it, where the replacement happens at deployment | The copy comes from the earlier version, not from the code under test; the promised outcome is asserted: keeps working, migrates, or fails naming the remedy |
| A change that lets an existing setting reach another consumer: a pass-through variable, a flag, an environment variable, a property, a values key | Small where the new consumer is code the test calls in one process, such as a parser or a client, with a value users pass for the old ones; medium where it is a tool that reads files, such as a chart under `helm template` with a key both charts read | Medium or large, running the new consumer with that value, where its effect shows only when it runs or is deployed | The names both consumers read are listed; the value comes from what the old consumers read, not only from the documented example; what it does to the new consumer is asserted |

Three questions tell a chosen level from a defaulted one: does the pull request name the level; does the small test
mock the very boundary the change altered, which establishes nothing about that boundary; does an existing larger
test already cover the path. `Covered by the integration tests` with no test name is a claim, not an answer.

## 4. Which inputs

Inputs come from the signature and the specification, never from the branches of the implementation: a partition read
off an `if` in the code tests that the code does what the code does. **Partition the input whose handling the change
touched, not every input the signature has.** The other arguments keep the value the existing tests already use,
unless one of them can influence the changed behavior (another encoding, another mode, a prior state), and then it is
varied too: one case per partition of it that the changed behavior distinguishes, and the reviewer checks that each
such case would fail with the changed behavior wrong for that value alone. The decision table and the transition list
below are scoped the same way, to the conditions and the states the change reached.

This section counts cases, and §7 decides their form. A case is usually a test of its own. §7 says when cases are the
rows of one table, and when a case stands beside its controls in one act. The counts of this section hold in every
form.

- **One case per equivalence partition.** Partition each input into classes the specification treats alike, valid and
  invalid; the classes do not overlap and none is empty. One value stands for its whole class. A second value from
  the same class earns its place only where it is a boundary, a distinct representation (another encoding, a
  different collection shape, a Unicode form), an interaction with another input, or a known regression; otherwise
  it is a redundant case, not a stronger suite. Test each invalid class alone, because two invalid inputs in one call
  mask each other: the first one rejected hides whether the second would have been. Two inputs that one act evaluates
  separately, such as two lines of one linted source, are not one call; §7 says when they share an act.
- **Each boundary and its neighbors.** For an ordered input, test the minimum, the maximum, and the value just outside
  each (two-value analysis); add the value just inside where a wrong operator is plausible, since `x <= 10` written as
  `x == 10` passes 10 and 11 and fails only on 9.
- **A limit set elsewhere on the same work.** Where the change sets or moves a limit and another layer bounds the same
  work (the caller or the wrapper, what the code starts, the environment), two cases are owed: the changed limit set
  just past the other, asserting which one fires and what the user sees, and the defaults, asserting that the inner
  limit fires first. A limit on one operation inside the work, or on work that only overlaps it, is not such a layer.
  For a duration, control the clock (§8) or assert the relation between the configured values where the code reads them,
  rather than waiting the duration out. Where the first case cannot pass because the other limit is fixed outside the
  documented configuration, the defect is in the code, not in the test.
- **A decision table when the outcome depends on a combination of conditions.** One case per feasible column, so the
  happy column is not the only one tested.
- **A state-transition test when the behavior depends on history.** Every valid transition once; each invalid transition
  as a case of its own.
- **The state the system starts from, where the change reads or replaces what an earlier version left behind.** A
  fresh install and the inherited state are two partitions of that input, and a suite whose every run starts clean
  tests one of them. §3 says what the inherited-state case carries.
- **A property-based test for an invariant over a large domain**, where enumeration would list examples forever. It
  costs the T1 reader a reproducer. A failure carries what replays it: the seed or the reproduce blob the framework
  prints, or a seed the test pins where the framework prints none. Each shrunk counterexample the tool ever found
  is added as an explicit example, so that the failure can be rerun by name. Ordinary runs explore fresh inputs; a
  pinned seed is for replaying a failure, not for every run.
- **A test on an open set when the change adds a member to one**: a constant to an enum, an implementation to an
  interface, an entry to a registry, a type to a mapping. The test enumerates the set from the code (`values()`, a
  class-path scan) and asserts the property every member has to satisfy, or compares the set with the second place
  that enumerates it, so it fails on the next author who adds a member and handles it nowhere. Reading the set from
  the code is right here: the set is the input, and the property is still stated by hand, as §5's row *Expected value
  computed by the code under test* asks of the expected value. Where the compiler checks exhaustiveness (`match` on a
  Rust enum, `switch` on a sealed type, a `never` check in TypeScript), rely on it and write no test.

The partition set against the specification is a judgment no tool checks. Make it from the specification and the
existing tests, state it in the pull request, and stop when every partition of the changed input has one case, every
boundary of it has a case, every partition of a varied argument that the changed behavior distinguishes has one, and
every feasible column and transition the change reached has one, counting the tests that already exist. Ask about a
partition only where the specification leaves the expected behavior open.

## 5. A test that cannot fail

These are the shapes a writer optimizing for green produces, and each is visible in the diff. The T2 reader looks for
them first; a mutation run confirms most of them.

| Shape | How it shows in the diff | Repair |
| --- | --- | --- |
| No assertion, or a print of the result in its place | No `assert`, `expect`, or `verify` after the act; a `print` or `console.log` of the value | Assert the value the behavior defines |
| Expected value computed by the code under test, or by a helper that repeats its arithmetic | The expected operand calls production code; a loop builds both sides | A literal or a hand-derived fixture, checked against the specification, not pasted from the code's output |
| Assertion on a value the test itself supplied | The operand is a test-local object also used in setup, with no call on the unit between | Read the value back through the unit's interface |
| The unit under test, or the collaborator the test names, replaced by a mock | The mock target is the symbol the test name or the diff changed; a spy on the unit; a partial mock | Remove the double, or move it below the side effect the test depends on |
| An assertion on the mock | The operand is a configured return value; a `was called` check is the only assertion | Assert the unit's output; delete the assertion on the double. Where the call is the behavior (a notification sent, a row written), verify the recipient and the payload, as §6 allows |
| Passes only because nothing threw | A bare call; `assertDoesNotThrow` alone; `try { … } catch { fail() }` with no assertion after | Assert the returned value or the resulting state. Where completing without an exception is the contract (a second `close()` that used to throw), the test is a regression test: its name says what no longer throws, and the red run on the base commit is its evidence |
| A change detector | An in-order verification chain that mirrors the method body; a constant compared with its own literal; a snapshot of private structure | Test the behavior that depends on the decision: `retried five times and made no sixth attempt`, not `MAX_RETRIES == 5` |
| An assertion weakened until it passes | Equality replaced by not-null, a type check, `contains`, `length > 0`; a widened range or delta | Assert the value. An existence check where the behavior defines a value is a sanity check, not a test |
| A snapshot accepted unread | The snapshot file updated in the same commit as the behavior, with no note on what changed | Read it, name what changed and why, and narrow it to the output the behavior defines |
| A regression test never seen red | No failing run on the base commit, by the author or by a test-first commit | The red run on the base commit (§1) |
| An assertion that is never executed | The assert is not on the test's straight-line path: behind a condition that is false, in a loop over an empty collection, after an early return, inside a callback nothing invokes, or after a line in the same `try` block that throws first, with a `catch` that swallows it | Move the assertion to the top level of the test, or assert the condition that was supposed to hold before it (the collection is not empty, the callback ran); delete the swallowing `catch`, or assert on the exception |

Each repair can be gamed in turn, and the reviewer checks the second step too: an assertion added to satisfy the row
*No assertion, or a print of the result in its place* can be a sanity check (*An assertion weakened until it passes*);
a literal added to satisfy *Expected value computed by the code under test* can be the pasted output of the code
under test, so the reviewer derives the value from the specification or by hand; a mock moved one level down can
still swallow the side effect the test depends on, so the reviewer lists the side effects the double drops.

## 6. Keeping the test green across a refactoring

The T3 reader changes the implementation with the behavior fixed and expects no test to go red. A test that fails on a
pure refactoring found nothing and cost them a fix; a refactoring pull request that edits tests is the moment the
change detectors of §5 show themselves, so flag every test it touches and examine it.

- **Test through the unit's interface, at the boundary the project draws.** That boundary is the stable behavioral
  interface the rest of the code uses, public or package-internal; it is not language-level visibility. A private
  helper is tested through the caller that reaches it; a focused internal test is right where the caller's setup is
  disproportionate or hides the failure, as long as the name is already an interface for a production reason:
  production code in another file or module calls it, the module exports it, or the neighboring tests of sibling
  units bind at the same level. A name only the test would reach is not one, whatever it is called. Never widen
  production visibility, and never add an export for a test. A test bound to an incidental name, by reflection, a
  test-only export, a widened visibility annotation, or a `_private` call, breaks on every rename.
- **Verify state, not interactions.** Assert the return value or the observable state. Verify a call only where the
  call is the behavior: a state-changing call to a collaborator outside the unit, such as a message sent or a row
  written. Verifying that a query was made is redundant and brittle, because the code can call the right method and do
  the wrong thing with the result. Absence, count, and order are verified where the contract defines them: rejected
  input causes no outbound call; a cache hit is established by the backend seeing one call, not by the second read
  returning the right value; the notification is sent after the commit, not before. `verifyNoMoreInteractions` over
  every collaborator and an `InOrder` over an incidental sequence pin the mechanism instead, and fail on the next
  refactoring.
- **Prefer the real dependency; then a fake; then a stub; and interaction verification only where the interaction
  is the contract**: an outbound command to an unmanaged out-of-process dependency, or a call the behavior
  promises to avoid. Leave the real thing only where it is slow, non-deterministic, or cannot be constructed
  in the test. A fake is a working implementation with a shortcut (an in-memory store); a stub returns canned values. A
  mock of an in-process collaborator tests a fiction. `Unavoidable` is a claim: the reviewer asks which of the three
  reasons applies, and which side effects the double drops.
- **Do not mock types you do not own.** A mock of a library class encodes today's assumption about the library, and
  the test keeps passing after the library changes its answer. Wrap the type and fake the wrapper, or use the real
  implementation.
- **Assert the fields the behavior defines.** Compare a whole value only where the whole value is the behavior, such as
  a pure function's result, and keep at most one whole-equality test per common case. Whole-object equality on an
  entity fails the day an unrelated field is added.
- **No logic on the path to an assertion.** No condition that decides whether an assertion runs, no loop or computed
  string that produces the expected value. A condition that *is* the comparison (`if got != want { t.Errorf(…) }`) is
  the assertion, and stays. A test with logic can be wrong in the same way as the code: an expected URL built by
  concatenation hides the double slash the literal would show. A loop that feeds a table of cases to `t.Run` or a
  parameterized runner is the runner, not logic: each row still carries its expected value as a literal.
- **Test the contract your code makes at its boundary, not the framework's mechanics.** That a router invoked a
  registered handler is the framework's test. A constructor, a getter, or a forwarding method earns a test only where
  it validates, defaults, derives, or causes a side effect.
- **Production code carries no test-only method.** A `reset()` that only tests call is test logic in production and a
  hook for shared state (§8). Cleanup lives in test utilities.

## 7. The failure report

A failing test is read as a bug report by someone holding only the runner's output. Four things write that report,
and each fact belongs in exactly one of them. Decide what each carries before writing the next.

| Part | Carries | Not |
| --- | --- | --- |
| **The container** (class, module path, `describe` block, parent test) | The unit under test and the condition every test in it shares | A file name; a fact true of one test |
| **The test name** (method, subtest, `it` string, parameterized case id) | The scenario and the expected outcome, so the failure line reads as a sentence: `a negative count is refused`. A test that holds a case with its controls states the rule they establish, and the case's partition where the rule has several tests: `a type variable is rejected only when its declared bound admits null` | A location (`testEnsureBytes`), an ordinal (`case 3`), an issue number, `and` or `but` joining the outcomes of two inputs or two scenarios (`rejects a negative count and accepts zero`) |
| **The assertion** | The values: got and want, printed by an assertion built to print them, in the operand order the framework labels | A boolean wrapped around a comparison, which prints `true` and `false` or the expression text |
| **The message** | The function and the input where the assertion cannot print them: `ensureBytes(-2147483648)` | The scenario the name states; the values the assertion prints; `failed` |

The name is printed in the report; the comment above the test is read only once someone opens the file. So the
comment may repeat the rule the message states, and the message may not repeat the name.

- **Use the assertion that prints the operands.** `assertEquals(expected, actual)` prints both; `assertTrue(expected
  == actual)` prints `expected: <true> but was: <false>`, with or without a message, and leaves the reader to
  reverse-engineer the values from a stack trace. The same holds for `assert!(a == b)`, `assert.ok(a === b)`, and a
  boolean computed one line before a bare `assert ok`. A boolean assertion on a method that returns a boolean is
  right: it prints what there is to print.
- **Keep the framework's operand order**, so the labels are right: got before want in Go; expected before actual in
  JUnit and testify; the actual value first in Hamcrest (`assertThat(actual, is(expected))`), AssertJ, Truth, Jest,
  Vitest, and `node:assert`. A swapped pair prints the bug as the expectation. The references carry the order per
  framework.
- **A parameterized case carries a name that identifies it.** An index alone is a location, and two cases with one
  name hide each other. Name the case by its condition (`minus one`, `empty list`), not its ordinal; whether the names
  are unique is checked by running the suite and reading the ids.
- **Several assertions on one behavior report together.** `assertAll`, `expect.soft`, `t.Error`, and `EXPECT_*` show
  every failed assertion in one run; a hard abort (`t.Fatal`, `require`, `ASSERT_*`) is for the point after which
  continuing is meaningless, such as a nil result the next line dereferences.
- **Compare error semantics, not message strings.** Assert the exception type, the sentinel, or the code; match a
  message only on the part the behavior defines. A pinned message is a change detector for wording.
- **A wait that fails reports what it waited for and the last state it saw.** `Timed out after 60 s waiting for the
  pod to enter Running; last state Pending` is a report; `Timeout` is not.
- **One behavior per test.** The signal for a second behavior is an act after an assert: after asserting the output of
  one call on the unit, the test calls the unit again. Several assertions on the fields of one result are one behavior;
  a second call on an unrelated input is a second scenario, whose failure masks the first and whose name cannot say
  both. Split it, or parameterize. Where the relation between the calls is the behavior (the second call is a no-op, the
  second read is served from the cache, the retry succeeds, one transition of §4's state machine), the calls are one
  scenario and the name says which relation it establishes. The reviewer checks that the test fails when the claimed
  relation is violated: a cache test that also passes when the backend is queried twice, or an idempotency test that
  also passes when the second call changes the state, has established nothing. Several cases share one test only in
  the forms the next bullet allows.
- **Related cases.** Cases that differ in one value or one clause, a positive and a negative case, the neighbors of a
  boundary, the columns of a decision table, the partitions a fix moves, are written under four principles. Three
  words carry them. An *act* is one call on the unit, or one run of a harness over one input: one parse, one request,
  one compilation of one source, one validation of one batch. A loop over rows inside one test is one act per row. A
  *case* is an input with the outcome the test establishes for it; §4 counts the cases, and a run on the base commit
  (§1) shows which inputs the change moves. A *control* is an input that differs from a case in one respect and has
  the opposite outcome, and whose expectation holds on the base commit (with the check absent, where the change adds
  one). It shows that the case's outcome follows from the condition and not from the setup. In a fix that removes a
  false report, the case is the input that falls silent and its controls are the inputs that still report.

Two facts about an act belong to the harness, not to the test: whether one act reports every mismatch or stops at the
first, and whether it names a mismatch by content (a label, the source line, the expected text) or by position (a line
number, an index), for every kind of mismatch the test can produce. Learn them once per harness. The reference file says
them for a library this skill covers; the stack line of the repository's instructions (§0) or the harness's
documentation says them for any other. Where none says, break two cases on purpose and read what the report names, or
cite the harness's source by file and line, and propose the answer for the stack line under §0's condition. The
instructions may accept a form ahead of the harness, tests written as if it reported every mismatch or named each case,
and every principle below then takes the line's answer. The change then proposes nothing about the harness for what the
line accepts: no issue, no change, and no new stack line. A writer's preference for fewer tests is not such a line, and
neither is the shape of the neighboring tests. A test that asserts on the result of one act itself has no such fact to
learn: it uses the grouped form that reports every failure (*Several assertions on one behavior report together*), each
with a message that names its case where the assertion cannot, or, where the library has none, one comparison of the
whole result reduced to the fields the behavior defines (§6). Where the behavior defines no order, it is compared as a
sorted list or a multiset, so that a duplicated entry still fails; a set fits only where the behavior leaves the count
of each entry open (§8). The reference file names the runner option that prints a long comparison whole.

  1. **Each case fails on its own, under a name of its own.** A failure of one case hides no other case, and the report
     names the failed case without the file. Cases that are separate acts are separate tests, the rows of one
     parameterized test, or subtests under one parent, and the runner names each. A loop inside one test hands each row
     to the runner as its own case, or asserts with a call that continues and names the row in its message
     (`t.Errorf("parse(%q) = %v, want %v", …)`); an assertion that stops the test hides the rows after the first
     failure, and no loop uses one. Cases that one act evaluates share that act only where it reports every mismatch and
     names each by content; then the cases of one rule may share one test, named for the rule, and cases of different
     rules are separate tests. Otherwise one act holds one case with its controls, and a second case of the same rule is
     a second test whose name adds the case's partition. A case and its controls count as one case: a control that fails
     shows the case's setup wrong, so one hiding the other loses nothing. Where the act names a case only by position
     for some kind of mismatch, give each case a label where the harness offers one. Where it offers none, the test's
     name is the only label, and the pull request names the label as a follow-up: a change to the harness where its
     source is in the repository, an issue against the library otherwise, checked against its tracker. Recording that
     the harness offers no label is not that proposal. Where the stack line already names the follow-up, or accepts the
     tests as if the harness named each case, the pull request proposes nothing. A name that joins the outcomes of two
     inputs with `and` or `but` names two tests. The reviewer checks: with two cases of the test broken, the report
     names both, or the test holds one case; the two facts of the harness are cited from the reference, the stack line,
     a run, or the harness's source; a form ahead of the harness is backed by the instructions and not by the writer or
     the neighbors; every case a report names only by position carries a label or is proposed one.
  2. **The reader sees each input whole, and the difference between two cases on one line.** Write what related cases
     share once: in one act's input where principle 3 puts the cases there; in a helper beside the tests that takes the
     varying value; as the rows of one table; or in the engine's per-test fixture, for the part no expectation depends
     on (§8, §9). Repeat a setup only where a reader takes it in without comparing two bodies, as §12's *Three behaviors
     in one test* repeats one deposit; a document or a source of several lines is not that short, whether one line
     differs or many, since copies of it state the difference nowhere and drift apart. A new helper that builds what an
     existing helper builds, the same client, fixture, or document with a few settings or return values different, is
     the copy one level up, however many lines differ: give the existing helper the differences as arguments or options,
     have both callers use one body, and keep the existing tests' expectations (§9). Those arguments are settings and
     values of the object the helper builds; a source or a document the expectation depends on stays out of them, and
     the rest of this principle says what a helper may take there. A helper that builds a textual input takes a value
     the input's grammar has a slot for (`configWithTimeout("-1")`, one literal in a query or a request body), sets or
     omits one key of a record (`orderWithout("address")`), or wraps one whole fragment the test writes out in fixed
     text no expectation depends on (`lintInMethod(body)`). It never assembles the input from two or more pieces of
     syntax, and never splices a piece into text the expectation depends on: a query built from clauses, or a source
     built from a type parameter list, a statement, and a marker, shows the reader the input only after the helper has
     run. Cases that differ in the structure of the input each write it out whole, or stand side by side in one act's
     input under principle 3; the copy is the price of an input the reader sees whole. An example-based case carries its
     input and its outcome as literals; a property-based test shows its generator and its property, and its failure
     carries the reproducer (§4). The reviewer checks: no two cases have to be compared line by line to find what
     differs; every line the expectation depends on is in the test body in one piece; every argument of a helper that
     builds an input is a value, one key of a record, or the one whole fragment the helper wraps; no two helpers in the
     file build the same thing with a few lines different.
  3. **A case that expects nothing stands with a control that expects something.** Silence establishes nothing on its
     own, since it may come from the setup rather than from the rule. A silent case (nothing rejected, nothing
     reported) has a nearest control that reports, and the two share one act's input where the unit evaluates several
     inputs in one act and each on its own; otherwise they reach their setup through one helper. An act evaluates its
     inputs on their own where each has the outcome it would have alone: an atomic batch that rolls back the valid
     record with the rejected one does not, and neither does a compilation where one declaration changes what the
     compiler infers for the next; there the inputs are separate cases. Where the unit takes one input per act (a
     parser, a statement sent to a database), the case and its control are separate acts, and principle 1 places
     them. A control is not a redundant case: §4's rule on a second value from one class does not reach an input whose
     expectation holds on the base commit, and a rewrite keeps every such input. A new case joins an existing test
     only where every input of that test is a control of the new case, with the existing expectations unchanged; a
     test that already holds a case of its own takes no second case under an act that stops at the first mismatch
     (principle 1), and the new test carries controls of its own. The reviewer checks: every control differs from its
     case in one respect and its expectation holds on the base commit; with the other inputs removed from the act,
     each expectation still holds; no input whose expectation held on the base was dropped by a rewrite.
  4. **The form follows the assertions.** Cases that run the same assertions are the rows of one table, the arguments
     of one parameterized test, or separate tests on one helper, and the file's neighbors choose among these (§9).
     Cases that need different assertions, one expecting a throw and one a returned value, are separate tests or
     subtests on one helper, or one table for each kind: a row field that selects the assertion is the condition that
     decides whether an assertion runs (§6). A table whose column can state only a weaker expectation than the case
     has, such as a boolean that means some error was returned, does not take that case; the case goes beside the
     table, and the table keeps its rows and its assertions (§9). The reviewer checks: no row field or flag selects
     which assertion a case runs; no case joined a table that asserts less than the case needs.

  Where a form the harness already offers reports cases apart (a subtest or a parameterized case for separate acts, a
  grouped assertion over the result of one act), use it and propose nothing; only a limitation no offered form removes
  earns the follow-up of principle 1. The task files nothing.

## 8. Determinism

A flaky test is neither retried until green nor deleted; it is diagnosed, and the code under test is inspected
before the test is. Each cause below has one fix, and every cause but the last is visible in the file.

| Cause | In the file | Fix |
| --- | --- | --- |
| Waiting on a fixed delay | `sleep`, `Thread.sleep`, `setTimeout` used as a wait | Poll or await the condition, with the wait message of §7 |
| Shared mutable state | A static or class-level field a test writes; a fixture mutated in place; rows or files left behind | A per-test fixture; teardown; the random-order run below |
| The wall clock | `now()`, `Date()`, `time.Now()` read by the code under test | Inject the clock |
| Unseeded randomness | `random()` with no seed, in the test or the code | Inject or fix the seed, and print it on failure |
| The network or the platform | A real host name; a port; a locale, timezone, or path separator assumed | Fake the endpoint; pin the locale and timezone; build paths |
| Iteration order of an unordered collection | A `set` or hash map compared as a sequence | Sort before comparing; compare as a set only where the behavior leaves the count of each element open, since a set passes a duplicate |
| Exact floating-point equality | `==` on a computed float | Compare within a tolerance the specification allows |
| An assertion range that excludes valid outputs | `elapsed < 100ms`; a bound tighter than the specification | Widen to the specification's range, or assert the ordering rather than the duration |
| Order dependence | Not always visible | Run the suite in random order with the seed printed; fix by removing the shared state, never by pinning the order |

## 9. Organization and test data

- **DAMP over DRY.** The values an assertion depends on, the input that varies between cases and the expected value,
  appear in the test body, where the reader can check the test by inspection, since tests have no tests of their own. A
  property-based test shows its generator and its property there instead (§7). A value hidden in `setUp`, in a loop, or
  in a file the test reads without showing is a mystery guest. Helpers and per-test fixtures construct value objects and
  infrastructure, and the part that related cases share (a request skeleton, a fixture record, a document with one
  varying value) is infrastructure. Where it is too long to repeat, it is written once, in one of the forms §7 lists:
  one act's input that holds the cases, a helper that takes the varying value, a table, or the engine's fixture. What
  varies between the cases stays in the body: the one value where the cases differ in a value, and the whole input where
  they differ in its structure, whatever kind of text the input is (§7). A helper that hides the input or the
  expectation is the mystery guest; one that hides the incidental part is not. A constant the expectation depends on is
  not incidental: the balance of 5 that makes a withdrawal of 6 fail stays visible, as an argument or in the helper's
  name, `accountWithBalance(5)`. A validation helper asserts one conceptual fact.
- **A new test takes the shape of its neighbors.** Where the file writes one case per method, several cases in one
  source, or rows of a table, the new test does the same, since a file with two shapes is read twice. Where the
  neighbors' shape breaks §7, the skill wins: the new test takes the form §7 asks for, and the pull request names the
  principle. The usual such shapes are several cases in one act that stops at the first mismatch, a loop whose
  assertion stops at the first failing row or whose report does not name the row, a long setup copied into every test,
  and a silent case kept apart from its control. The neighbors' shape is not a stack line that accepts a form ahead of
  the harness (§7). The neighbors stay as they are unless the task is to rewrite them, with one exception: the existing
  test of the same rule. The new case joins it where §7's principle 3 lets the two share an act, or through a helper
  both now call, with the existing expectations unchanged and the name restated for the rule; otherwise the new test
  stands beside it and shares its setup through that helper. A reference file may name the ecosystem's idiom for a
  table and say which new cases join it; any other case goes beside the table in the smallest form that asserts what
  §5 to §7 ask, and the table keeps its rows.
- **A new test uses the helpers the file already has.** Read the helpers of the file, and of the package's shared test
  utilities, before writing one. Where an existing helper builds the same setup except for some values, settings, or
  return values, give it those as arguments or options and have the old callers keep calling it, so that the existing
  tests stay as they are. An argument is a setting or a value, never a piece of a source or a document the expectation
  depends on (§7). Two helpers that build the same thing with a few lines different are the copied setup of §7 one level
  up, however many lines differ: the reader compares the bodies to learn which one a test needs. This holds for a helper
  the change itself added beside an existing one. A helper that assembles an input from pieces of syntax (§7) is neither
  called by the new test nor copied: the new test writes its input out whole, leaves that helper and its callers as they
  are, and the pull request says so.
- **A new test goes beside the nearest existing test of the unit it exercises**, in the file or directory named for
  the code under test, not in a file named for the ticket or the author. A test class splits when its fixture no
  longer serves every test in it; a fixture with fields only some tests use is the signal.
- **Arrange, act, assert**, in that order, once. The act is the call on the unit, or the sequence of calls whose
  relation is the behavior (§7); §7's one-behavior rule follows from it.

## 10. What you can decide from the diff, and what needs a run

The rules above fall into four buckets, and a review says which bucket each finding sits in.

| Bucket | Rules | What it takes |
| --- | --- | --- |
| **From the diff** | The shapes of §5; the robustness rules of §6; the report rules of §7; the file-visible causes of §8; placement and DAMP of §9; the boundary cases of §4 | Reading the test file and the diff |
| **A run of the suite, or a citation of the harness** | Red on the base commit; the random-order run; the run that starts from the state an earlier version left behind, or the run of the documented remedy on it, where no test starts from it (§3); the runs of a replaced mechanism's failures on its replacement, with both durations and outputs (§3); for a setting that now reaches another consumer, the names that consumer shares with the old ones, each cited by the file and line that reads it, and its run with a value users pass for the old ones, where no test calls, renders, or parses it with that value (§3); the other limits on the work a changed limit bounds, each cited by the file and line that sets it (§4); the uniqueness of parameterized names; a property test's reproducer; which inputs of a test are cases and which are controls, settled on the base commit (§7); whether one act reports every mismatch and names each case by content, for each kind of mismatch, where no reference, stack line, or documentation of the harness records it: the run with two cases broken, or the harness's source cited by file and line | A run you make and whose output you paste, or the file and line you cite |
| **A tool's verdict** | The mutation verdict, read as the tool defines it; coverage as the non-signal it is | The tool's own report, scoped to the diff |
| **A judgment** | The partition set against the specification; the three reasons to leave the real dependency; whether a flaky fix belongs in the code; whether a surviving mutant is equivalent; the level choice of §3; whether the cases of one test belong to one rule, and whether one act evaluates each of its inputs on its own (§7) | Made from the specification, the code, and the repository's conventions, and stated in the pull request in a sentence each. A question only where an unresolved ambiguity would change the expected behavior, the scope, or the test strategy. A surviving mutant is a candidate gap the writer settles: a missing or weak test where it changes behavior the specification defines, an equivalent mutant explained in the pull request where it does not, and an unresolved one reported as such |

## 11. Review checklist

Run this over a test you wrote or one you are reviewing.

- Which production change would make this test fail, and is it a bug rather than a decision (§1)?
- For a regression test: was it seen red on the base commit (§1)?
- Can the change alter behavior at all? If not, does the pull request say so; if it is a dependency bump, a
  regeneration, or a build change, does the pull request name the surface the green suite covers (§3)?
- For a change made for speed or memory, is the behavior preserved asserted, is the improvement measured where the
  repository measures or reported with its conditions, and is no wall-clock bound in a functional test (§3)?
- Is the level named, and is it the smallest at which the behavior is observable through the unit's interface (§3)?
- Is every existing test whose expectation moved named, with the behavior that moved with it (§3)?
- Does a small test mock the boundary the change altered (§3)?
- Where the change reads or replaces state an earlier version left behind, does a test or a run start from a copy
  taken from that version, with the outcome named: keeps working, migrates, or fails naming the remedy? Where the
  project does not automate the transition, is the documented remedy shown run on that state (§3, §4)?
- Where the change replaces a mechanism, are the fault the old one met most often and, for a loop, the fault on which
  one attempt waits longest run on the new one, each attempt counted at its call's own timeout and a deadline with its
  overrun (§3)?
- Does the pull request state both durations and both outputs, and does a later failure get a deadline that holds at
  the old time to fail, last attempt included, and a quieter one the old output back, or a reason (§3)?
- Where an existing setting now reaches another consumer, are the names it shares with the old consumers listed, and
  does a test or a run give it a value meant for the old ones, not only the documented example, with the effect
  asserted and, where the fix keeps that value out, the §7 control (§3)?
- Is there one case per partition, as a test of its own or in a form §7 allows, each invalid partition alone, and a
  case at each boundary and its neighbors (§4)?
- Where the change sets or moves a limit, is there a case just past each other limit on the same work, and one showing
  that the inner limit fires first at the defaults (§4)?
- Where another argument can influence the changed behavior, is it varied, one case per partition the behavior
  distinguishes, and would each fail with the changed behavior wrong for that value alone (§4)?
- Does the change add a member to an open set, and does a test enumerate the set from the code (§4)?
- Do the partitions come from the specification, or from the branches of the code (§4)?
- Any expected value computed by the code under test, or pasted from its output (§5)?
- Any assertion on a value the test supplied, or on the mock where the call is not the behavior (§5)?
- Is the unit under test, or the collaborator the test names, replaced by a double (§5)?
- Any test whose only failure is an exception, where the contract defines a result, or whose assertion was weakened
  to pass (§5)?
- Any verification of a query, of call order, or of `no more interactions` that the contract does not define (§6)?
- Any private name reached by reflection, a test-only export, or widened visibility (§6)?
- Any mock of a type the repository does not own (§6)?
- Any loop or concatenation that produces the expected value, or condition that decides whether an assertion runs (§6)?
- Does the test name state the scenario and the outcome, or a location, or the outcomes of two inputs or scenarios
  joined by `and` or `but` (§7)?
- Does the assertion print the operands, in the framework's order (§7)?
- Do the grouping, error, and message forms come from the assertion library's reference, not the engine's (§0)?
- Where the repository's instructions carry no stack line, was the line proposed in one sentence, to the user, in the
  review, or in the pull request (§0)? Was an instructions file edited only after the user agreed, in its source where
  the file is generated, and was none created unasked (§0)?
- Does the message repeat the name or the values, or say only `failed` (§7)?
- Is there an act after an assert that starts an unrelated scenario (§7)?
- Does each case fail on its own, under its own name: is every case that is a separate act a test, a row, or a subtest,
  or under a continuing assertion that names the row; do cases share one act only where it reports every mismatch and
  names each by content, cited from the reference, the stack line, a run, or the harness's source; and where the tests
  are written as if the harness did either before it does, does the stack line say so (§7)?
- Is a case kept with its controls and counted as one case, and does every control differ from its case in one
  respect, with an expectation that holds on the base commit (§7)?
- Does a silent case share an act, or a helper, with a control that reports, and does each expectation of a shared act
  hold with the other inputs removed (§7)?
- Does the reader see each input whole and the difference on one line: no two cases compared line by line; every line
  the expectation depends on in the body in one piece; every argument of a helper that builds an input a value, one
  key of a record, or the one whole fragment it wraps; input and outcome as literals in an example-based case, and the
  generator and the property in a property-based one (§7)?
- Does a row field or a flag select which assertion runs, or did a case join a table that asserts less than it needs
  (§7)?
- Where the act names a case only by position, does each case carry a label the harness prints, or does the pull
  request propose the label as the follow-up, unless the stack line already names it (§7)?
- Did a rewrite drop an input whose expectation held on the base commit (§7)?
- Any sleep, wall-clock read, unseeded random, real host, or unordered collection compared as a sequence (§8)?
- Any expected value hidden in a fixture, a helper, or a file (§9)?
- Is the new test beside the existing tests of the same unit, in the shape of its neighbors unless that shape breaks
  §7, joined to the existing test of the same rule where §7 lets them share an act or a helper, and on the file's
  helpers rather than on a new one that builds what an existing one builds with a few lines different (§9)?
- For each finding: which of the four buckets, and what settles it there: the diff, a run or a citation of the
  harness, the tool's report, or a judgment stated in a sentence (§10)?

## 12. Worked examples

### A mirror assertion

**Before**: the expected value is produced by the function under test, so the assertion holds whatever the function
does.

```java
@Test
void buildsTagQuery() {
    String expected = SearchQuery.build(Map.of("tag", "urgent"));
    assertEquals(expected, SearchQuery.build(Map.of("tag", "urgent")));
}
```

**After**: the expected value is a literal derived from the specification, the name states the scenario and the
outcome, and the assertion prints both operands when it fails.

```java
@Test
void aTagFilterRendersAsAQuotedTagClause() {
    assertEquals("tag:\"urgent\"", SearchQuery.build(Map.of("tag", "urgent")));
}
```

The production change that fails the second test is any change to how a tag renders. Nothing fails the first.

### Three behaviors in one test

**Before**: three scenarios, one name, and the second failure masked by the first.

```java
@Test
void withdraw() {
    account.deposit(usd(5));
    assertEquals(usd(5), account.withdraw(usd(5)));
    assertThrows(InsufficientFundsException.class, () -> account.withdraw(usd(1)));
    account.setOverdraftLimit(usd(1));
    assertEquals(usd(1), account.withdraw(usd(1)));
}
```

**After**: an act after an assert marked each split.

```java
@Test
void canWithdrawWithinBalance() {
    account.deposit(usd(5));
    assertEquals(usd(5), account.withdraw(usd(5)));
}

@Test
void cannotOverdrawWithoutALimit() {
    account.deposit(usd(5));
    assertThrows(InsufficientFundsException.class, () -> account.withdraw(usd(6)));
}

@Test
void canOverdrawUpToTheLimit() {
    account.deposit(usd(5));
    account.setOverdraftLimit(usd(1));
    assertEquals(usd(6), account.withdraw(usd(6)));
}
```

Each name now reads as a finding in the report, and a failure in the third leaves the first two green.

### Two cases that share a long setup

**Before**: two tests, the same document in each, one line different, and the difference stated nowhere.

```java
@Test
void aNegativeTimeoutIsRefused() {
    String config = """
        server:
          host: localhost
          port: 8080
          timeout: -1
        logging:
          level: info
        """;
    assertThrows(ConfigException.class, () -> Config.parse(config));
}

@Test
void aZeroTimeoutIsAccepted() {
    String config = """
        server:
          host: localhost
          port: 8080
          timeout: 0
        logging:
          level: info
        """;
    assertEquals(Duration.ZERO, Config.parse(config).timeout());
}
```

**After**: the document is built once, the varying value is the helper's argument, and each case carries its name, its
input, and its expected outcome on one line. The outcomes differ in kind, one throws and one returns, so the cases are
two methods. Cases that assert the same way may instead be the arguments of one parameterized test, and the file's
neighbors choose (§9).

```java
private static String configWithTimeout(String timeout) {
    return """
        server:
          host: localhost
          port: 8080
          timeout: %s
        logging:
          level: info
        """.formatted(timeout);
}

@Test
void aNegativeTimeoutIsRefused() {
    assertThrows(ConfigException.class, () -> Config.parse(configWithTimeout("-1")));
}

@Test
void aZeroTimeoutIsAccepted() {
    assertEquals(Duration.ZERO, Config.parse(configWithTimeout("0")).timeout());
}
```

The reviewer reads `-1` against `0` without comparing documents, a change to the document touches one place, and the
report still names each case.

### A case and its control in one act

The harness lints one source and matches each `// expect:` marker against a finding on the next line. A finding on a
line with no marker fails the test too, so a line without a marker expects no finding. The harness stops at the first
marker without a finding and names it by line number, and it names an unexpected finding by line number too. It offers
no label for a marker, so the report carries the test's name and a line. The repository's stack line records these facts
and names the issue that asks the harness for a label, so the pull request does not propose the label again (§7).

**Before**: the case and its control are two tests, and each carries its own copy of the class. The silent test
establishes the rule only while the reporting one fires on the same source, and nothing keeps the two sources the same.
One lint run could evaluate both, so they join whatever the length of the class (§7).

```java
@Test
void anUnusedLocalIsReported() {
    lint("""
        class Example {
          void run(int used) {
            // expect: unused-variable
            int unused = 1;
            System.out.println(used);
          }
        }
        """);
}

@Test
void aLocalThatIsReadIsNotReported() {
    lint("""
        class Example {
          void run(int used) {
            int read = 1;
            System.out.println(used);
            System.out.println(read);
          }
        }
        """);
}
```

**After**: one source holds the case beside its control, the name states the rule, and the reader sees the whole
program. A rule about fields would be a second test, since this act stops at the first mismatch.

```java
@Test
void aLocalIsReportedOnlyWhenNothingReadsIt() {
    lint("""
        class Example {
          void run(int used) {
            // expect: unused-variable
            int unused = 1;
            int read = 1;
            System.out.println(used);
            System.out.println(read);
          }
        }
        """);
}
```

A helper `lintLocal(declaration, marker)` would also remove the copy, and it would hide the program behind a template:
it assembles the source from two pieces of syntax, and the reader never sees the program whole.

### A report that says nothing

**Before**: the container is a file, the name is a location, the assertion prints `true` and `false`, and the message
repeats the name.

```java
class EnsureBytesTest {
    @Test
    void testEnsureBytes() {
        assertTrue(stream.ensureBytes(-1) == 0, "testEnsureBytes failed");
    }
}
```

**After**: each fact in its slot. The failure line reads `PGStreamTest > aNegativeCountIsRefused` followed by
`ensureBytes(-1) ==> expected: <0> but was: <-1>`, and the reader knows the unit, the scenario, the input, and both
values without opening the file.

```java
class PGStreamTest {
    @Test
    void aNegativeCountIsRefused() {
        assertEquals(0, stream.ensureBytes(-1), "ensureBytes(-1)");
    }
}
```
~~~~~

### `change-description-authoring` `SKILL.md`, loaded with `test-authoring`; the change leaves it as it is

~~~~~markdown
---
name: change-description-authoring
description: >-
  Load before writing the commit message, the pull request title and description, or the changelog
  or release-note entry for a change, including at the end of a coding task ("fix the bug",
  "implement the feature", "prepare the PR"): load it when the code is done and before git commit.
  Also load to rewrite, review, or compare any of them, or to decide whether a change needs a
  changelog entry at all. Governs what each artifact says and for whom: the reviewer, the future
  git blame reader, the on-call engineer holding a stack trace, the upgrading user, the backporter;
  the slots of a commit body and a description; the merge model and what survives it; trailers;
  house style gated on the workflow; identifiers that are never invented. Wording is
  english-developer-style's; load both.
---

# Authoring a change description

This skill governs **what a change description says, in what order, and for whom**. Wording, tense,
mood, sentence length, punctuation, and dialect belong to `english-developer-style`; load it too,
and let it own the sentences. Subject length limits, prefix grammar, and trailer syntax belong to
commitlint or the platform, not to a prompt.

A report of a problem nobody has fixed yet is a different artifact with a different reader, and it is
`problem-report-authoring`'s: an issue, a feature request, a question, a support ticket, or a message
to a colleague. Its reader holds no diff, so it establishes the problem before anything else, and what
it may then say about the cause and the fix is that skill's to decide. Do not carry the mechanism of
the Why slot or the change of the What slot into one.

A change description is three artifacts written at once: the commit message, the pull request
description, and the changelog entry. They are read by five readers, at five different moments,
holding five different things. The rules below name the reader every time, because the same
sentence is essential to one reader and noise to another, and the only way to decide is to ask
whose question it answers.

## 1. The correction that matters most

**Write for the readers who are not in the room.** The reviewer can ask; the other four cannot. The
archaeologist holds a line of code years later, the on-call engineer holds a stack trace at 3 a.m.,
the upgrading user holds release notes, and the backporter holds a list of subjects. Each of them
has
one artifact and one search string, and a description that answers the reviewer's questions in the
pull request while leaving `git log` with a title has served the one reader who needed it least.

| Reader | Holds | Opens | Asks |
| --- | --- | --- | --- |
| **R1 Reviewing maintainer** | The diff | The pull request description | Was something wrong? Is this behavior right? How was it checked? What is left out? |
| **R2 Archaeologist** | A line of code, via `git blame` | The commit message | Why does this exist? Why this approach? Which constraint forced it? |
| **R3 On-call engineer** | A stack trace or a log line, and a version | The changelog, then the commit a bisect reaches | Is this my incident? What triggers it? Am I on an affected version? Is there a workaround? |
| **R4 Upgrading user** | The version they run and the one they want | The release notes | What changed that I can observe? Is it compatible? What must I do? |
| **R5 Backporter** | A maintenance branch | Labels, trailers, and the subject list | Is this a fix? How severe? Which versions? Does it need another change first? |

The test that follows from this, applied to every sentence: **name the reader and the question it
answers.** A sentence that answers none of the questions above belongs in another artifact, or
nowhere.

**The permanent record is the commit, not the pull request.** In a repository that rebases, or
merges with merge commits that carry only the title, the description never reaches `git log`; in a
repository that squashes with the default setting, the body of a multi-commit squash is the list of
branch commit messages, not the description. Write the commit message as if the pull request did
not exist. The description still carries the symptom and the literal error text: search engines
index a pull request, and a user holding an exception has no clone to run `git blame` in.

## 2. The slots

### Commit subject

One slot: **the change, as what it does to behavior**, in a form that stands alone in a one-line
listing. Reader R2, then R1. Test: *R2, reading `git log --oneline`, asks what this commit did.* A
file name, a phase, a ticket number, or `Fix bug` fails it. The subject is change-first even though
the body is problem-first; the two lines serve different reading moments (§4). A type prefix and a
length limit are house style (§6).

- *Fails:* `Fix bug`, `Phase 1`, `Update JobController.go`, `JIRA-1234`.
- *Passes:* `Retry finalizer removal when the orphan pod sync fails`.

### Commit body

Five slots, in this order; the fourth is conditional. Verification is not one of them (§4).

| # | Slot | Reader | Answers | Skip when |
| --- | --- | --- | --- | --- |
| 1 | **Problem** | R2, R1, R3 | What was wrong or missing, before any word about the fix? | Never |
| 2 | **Impact and trigger** | R3, R5, R1 | What does a user or operator observe, under which condition? The diagnostic, quoted as a literal | The change is not a fix, or the defect has no symptom by construction, and the body says so in one clause; for a defect nobody has observed, the slot is the trigger condition alone |
| 3 | **Change and approach** | R2, R1 | What was done; the constraint that forced it; the alternative a reader would propose and why not; the measured trade-off | The problem statement makes the approach obvious |
| 4 | **Outcome** | R3, R4 | For each outcome the change adds or alters that a caller can observe (a test's own assertion message is not one): what the caller observes and the condition, plus the exact text and its error code or exception class where the outcome emits them, one line each under the label `User-visible:`; a deliberate non-change a reader would expect, one line under `Not changed:` | The change alters nothing a caller observes and keeps nothing a reader would expect it to change |
| 5 | **References** | R5, R2, R3, tools | Issue, report, discussion, introducing commit, backport range, as trailers (§5) | Nothing to reference |

Slot 1 opens the body. A description that §4 rule 5 copies into the body and that leads with its
breaks (§2, pull request description) puts the problem right after them. Convince the reader that
there is a problem worth fixing before saying what you did about it. The cheapest shape is "When X,
the caller got Y", and where a few lines of code show it, those lines (§2, show it).

Slot 2 carries what a person outside the code observes: the exception, the log line, the wrong
result, the hang, the regression in latency, and the circumstances that provoke it. Where nobody has
observed the defect, the slot is the condition that reaches it, and it ends there: no predicted
failure, no sentence that none was seen, and no word on the review, tool, or sweep that found it
(measured: drafts for an audited defect predicted a failure, and under a ban on that, five of ten
wrote "no failure has been observed"). Where the defect has no symptom by construction (a leak on an
error path with nothing logged), say so in one clause.

Trace a consequence derived from the code to the point where a caller sees it, through every
mechanism on the way (a lazy initialization, a retry, a fallback), before writing it; then write the
end point alone, marked as derived. The chain is the diff's (measured: two of two drafts that
predicted a symptom from one missing call stopped one step short, and the failure they described
cannot happen).

Slot 3 justifies the way the change solves the problem: why the result with the change is better,
and which alternative was considered and discarded. A rejected alternative earns its sentence only
where a reader would propose it, and a mechanism or a measurement makes it checkable where a
preference does not. A performance claim carries its number and its cost.

Slot 4 is where the pull request's "User-visible changes" slot and the changelog entry take their
outcomes from, so it is written to be lifted, not summarized. A caller is whoever uses what the
change ships: the code that calls a library, the client of a service, the user of a command. The
slot is a paragraph that opens with `User-visible:` and holds one line per outcome, followed by any
`Not changed:` lines; a commit that only keeps an outcome has the `Not changed:` lines alone. Each
line names what the caller observes and the condition under which they get it. An outcome that
emits a diagnostic also carries the text as emitted and its identifier: the SQLState, the HTTP
status, the exit code, or the exception class. A return value, a timing, a side effect, or a
protocol exchange often has no such text, and its line gives the value or the behavior itself:

```text
User-visible:
When every connection is in use, Pool.acquire() waits up to acquireTimeout instead of failing at once.
```

The symptom a fix removes is slot 2's and is not repeated here.

A commit that deliberately leaves an outcome alone that a reader would expect it to change (a
message type left unbounded, a SQLState kept where a sibling's changed) states that in one line
under `Not changed:`. Both labels are plain text, not trailers, and sit after slot 3 and before the
trailers. A fact in slot 4 is not also buried in slot 3's prose, where a later reader summarizing
the body will drop it (measured: eleven drafts of one description dropped every SQLState that sat
inside a slot 3 paragraph, and kept the ones the changelog listed on their own line).

**The one-line why is not replaced by the issue link.** Links rot, trackers move, and a good share
of
linked issues do not contain the reason either. Summarize the relevant point instead of pointing at
the archive. Minimum inline content when an issue exists: one sentence of problem, the identifier,
and the symptom string.

*Before:*

```text
Fix checkpointer assertion

See #4711.
```

*After:*

```text
Fix checkpointer restartpoint assertion failure

When recovery starts from a backup without a signal file, pg_subtrans is
not started and stays unstarted throughout recovery. A restartpoint run
by the checkpointer during recovery nevertheless tried to truncate it,
which failed the assertion:

    TRAP: failed Assert("TransactionIdIsValid(initial)")

Track whether pg_subtrans was started during recovery and have the
checkpointer check the flag before truncating. Skipping the truncation
unconditionally was rejected: it leaves stale pages in the common case
where pg_subtrans is running.

Reported-by: ...
Backpatch-through: 14
```

Slot 1 is the first paragraph, slot 2 the literal `TRAP:` line and the condition "from a backup
without a signal file", slot 3 the fix and the rejected shortcut, slot 5 the trailers. Slot 4 is
absent: the one outcome that changes is the assertion failure slot 2 quotes, which no longer
happens. R3 greps the `TRAP:` line; R5 reads `Backpatch-through:`; R2 gets the why without opening a tracker.

### Pull request title

One slot: **a searchable, accurate summary**. A squash merge turns it into the commit subject,
except under GitHub's default message for a single-commit pull request; a merge commit carries it
as its subject or its first body line, as the setting decides; a rebase and merge leaves it on the
platform (§4). Reader R1, then R2. Test: *R1, reading a list of thirty open pull requests, asks
which one this is.* Accuracy beats brevity here, because the title is read in a list and searched;
the commit subject's limit belongs to the subject.

The imperative form, the prefix, and the absent trailing period carry over from the commit subject;
the length limit does not. A pull request title has about 100 characters, and below that ceiling
accuracy wins: an 82-character line that names the component and the observable change beats a
60-character one that makes the reader open the diff. The 72-character rule belongs to the subject,
which `git log --oneline` shows and whatever quotes it truncates. Where a project squash-merges, the
title seeds that subject rather than becoming it: the merging maintainer edits the line and the
platform may append or strip the number (§4).

### Pull request description

Six slots, in order; the last four are conditional.

| # | Slot | Reader | Answers | Test |
| --- | --- | --- | --- | --- |
| 1 | **Why** | R1; R2 and R3 where the description becomes the commit body | The problem, the symptom, the condition that reaches it | *R1 asks: is there a problem worth fixing?* |
| 2 | **What** | R1, R2 | The behavioral change, not the changed files; why this approach; the rejected alternative a reviewer would raise | *R1 asks: is this the right behavior, and would I have done it differently?* |
| 3 | **User-visible changes** | R3, R4 | Every outcome the change adds or alters that a caller can observe, one line each: what the caller observes and the condition, plus the exact text and its error code or exception class where the outcome emits them. Breaks first: what worked before and now fails or differs, with the version it worked in and what the reader does about it; ahead of slot 1 unless the next release is a major (below) | *R3 asks: is this new text my incident?* *R4 asks: will my upgrade break, and what do I do?* |
| 4 | **Verification** | R1 only | Only what the diff and the CI result do not show: a manual check and its literal output; a test that passes without the change, or needs what CI lacks; a test removed or narrowed; which test guards which site, where the change has several; for a claim about the code that no test establishes, the command or file that checks it | *R1, holding the diff and green checks, asks: what am I still taking on trust?* |
| 5 | **Scope** | R1, R5 | What is deliberately left out; the follow-up by number; related or stacked pull requests, where they overlap, which depends on which; a question from the discussion that only a maintainer can settle, with the decision it needs and the evidence for it | *R1 asks: is this gap intentional?* *R5 asks: does this need another change first?* |
| 6 | **Release note** | R4, R3 | The user-facing sentence, or `NONE`, where the repository's tooling reads a block for it | *R4 asks: what changed for me?* |

The Why slot has no skip condition. A fix, a feature, and a refactor each replace a version that
worked for someone, and the reviewer's first question is why that version should change.

Slots 1 and 2 are the commit body's slots 1 to 3 written for a reader who has the diff open, and
slot 3 is the body's slot 4; where the merge model copies the description into the commit, they
*are* the commit body, and slot 3 is written there as `User-visible:` and `Not changed:` lines (§4).
Slot 4
serves the reviewer and no one else, who already has the diff and the CI result; where neither
leaves anything on trust, the slot is absent. Slot 5 answers the two questions a reviewer finds hardest to settle from the
diff alone, whether this breaks something elsewhere and whether other places need the same change;
a sentence in it is falsifiable when it names a number or a path, and "a follow-up will handle that"
is not. Slot 6 is project-specific: Kubernetes reads a fenced `release-note` block from its
template, Prometheus a `release-notes` block.

Slot 3 carries what the changelog entry's symptom and compatibility parts carry, written where the
reviewer and the on-call reader look before release notes exist. It is present whenever the change
adds or alters an outcome a caller can observe: a new error text, a changed SQLState or status code,
a value that is now refused, a different return value, a behavior that worked before and now fails.
A new error is an outcome even where nothing that worked before breaks; the slot is not a list of
breaks only.

Its lines are data, not prose: one line per distinct outcome, with what the caller observes and the
condition, and, for an outcome that emits a diagnostic, the text quoted as emitted and its error code
or exception class. Breaks come first and add the version the old behavior had and the action the
reader takes, such as the property to raise. Under rebase and merge the lines are taken from the
commits' `User-visible:` and `Not changed:` lines, deduplicated: one line per distinct outcome however
many commits produce it, so eleven commits yield the eight or ten outcomes they share, not forty
lines. A line is carried over as written, not summarized; a commit whose outcome lines are missing
is the place to fix, not the description. A change that alters nothing a caller observes has no
slot 3 and does not write an empty one. A fact stated in slot 3 is not restated in slot 2.

**A break leads the description unless the next release from the target branch is a major.** A
break changes what code that works on the released version gets: a call that succeeded and now
fails, a different return value or result shape (`getUpdateCount()` returning `-1` where it returned
a count), a removed or renamed option, a changed default, a changed error code for a failure a
caller may catch. A failure the change extends to inputs that worked before is a break for those
inputs, even though other inputs failed the same way already; it goes with the breaks, not in the
Scope slot. Whether the old behavior was right does not decide it, with one exception: where the
old behavior broke a contract the API documents (a second `Closeable.close()` that throws, a read
from a closed stream that returns data), the change is a fix, and its outcome is a line in slot 3,
not a lead. A failure that now succeeds is a fix, not a break.

In a release that is not a major, the reviewer's first decision is whether the change may ship in it
at all. A Why and a What read before that decision are wasted on a reviewer who decides no. Read the
next release from the target branch: its version file (`gradle.properties`, `pom.xml`,
`package.json`, `Cargo.toml`), its milestone, or the name of a maintenance branch (`release/1.4`,
`REL_17_STABLE`). Where a release tool bumps the major on a `BREAKING CHANGE:` trailer or a `!` (§5),
the trailer decides, and it is written whatever the description does. Where nothing says which
release it is, the breaks lead: a break read first in a major release costs a paragraph, and a break
missed in a patch release ships.

The description then opens with slot 3's break lines, under a `Breaking changes` heading where the
description has headings, after at most a short paragraph that says which code breaks. Slot 3 keeps
the other outcomes, and the Why slot follows the breaks. Where the next release is a major, the
breaks stay first in slot 3. A change with no break has neither the lead nor an empty heading (§7).

The commit body keeps its order, problem first, with the breaks as the first `User-visible:` lines of
slot 4: R2 opens the commit for the reason, and the label is what R4 and R5 search for. Where §4
rule 5 makes the description the commit body, the lead stays, because the reviewer reads the
description before it becomes a body; that body opens with its breaks and then its problem.

*Before:*

```text
## Summary
Updated the job controller.

## Testing
Ran the unit tests, all green.
```

*After:*

```text
When the pod GC force-deletes a completed job pod and the job is deleted
before the pod's finalizer is removed, the orphan sync fails with
`"syncing orphan pod failed" err="Timeout: request did not complete within
requested timeout"` and is never retried. The pod keeps its finalizer and
cannot be removed.

The orphan sync is requeued with backoff on failure instead of being
dropped. Removing the finalizer synchronously in the GC path was rejected:
the GC has no client for the job namespace.

Fixes #141346. The stale-finalizer metric proposed in #140900 is not part
of this change.
```

The *After* has no Verification paragraph: its new test is in the diff, and CI shows that it passes.

The shape of most small fixes, three short paragraphs and no headings, with the problem shown rather
than told and the outcome stated once:

````text
`Pool.acquire()` after `close()` handed out a connection instead of failing:

```java
pool.close();
pool.acquire();   // returned a live connection
```

`acquire()` on a closed pool now throws `IllegalStateException: Pool is closed`. A connection
handed out before `close()` stays usable until it is returned. Reopening the pool on demand was
rejected: `close()` already returned the sockets of connections in flight, and a reopened pool
would hand them out again.

Fixes #812.
````

Reviewer-only content is not a slot. Checklists, screenshots, the template's own comments, and
round-by-round history live in comments or in a collapsed block, and never in a description that a
squash or merge-commit setting will copy into the commit body (§4).

The heading names are house style. `Why`, `What`, `User-visible changes`, `How to verify`, and
`Scope` is one set that matches the slots; a template's `Summary` and `Testing` are another. Where the repository has a
template, use its headings and fill them with the slots' content.

Where the repository has no template, headings are the exception, not the default. A description of
up to four paragraphs, each plainly answering one slot's question, is prose without headings, and
that is the shape most changes take. A code snippet or a fenced command does not call for a
heading. Use headings where the description leads with breaks, or describes a related or stacked
pull request. Under §4 rule 5 the description is the commit body and takes the body's shape instead.

Without headings, slot 3 is not a section of its own: the What paragraph states each outcome once,
with its literal text, code, and condition, and no line repeats it under a label. A separate
`User-visible changes` list belongs to a description long enough to carry headings.

#### What each paragraph must earn

**Show it; do not retell it.** Where two to six lines show the problem, write those lines and no
prose that retells them: the call with its result in a comment, the old lines marked `// throws` and
`// never reached`, a command with its literal output. A literal (an input, a port, an error text, a
SQLState) is never traded for a description of it: `docker ps shows 25433->5433 and 25434->5434` is
evidence, *each replica got its own port* is a claim. The literal error text is also what the reader
holding the exception searches for, so it is quoted whole: a message cut short with `...` no longer
matches it.

**A reviewer decides, and does not re-investigate.** Carry what changes that decision: what was
wrong, why this behavior is the right one, what changed that the diff does not show, how it was
checked, and what scope or risk is left. The reader should be able to tell whether to engage and
where to look.

**Ask of every paragraph: which review decision becomes harder if this disappears?** Delete a
paragraph with no concrete decision. This is sharper than whether the reader needs the fact,
because almost any true fact can be argued to be needed. *Whether `n <= 0` is the right condition*
is a decision; *whether `Long.MIN_VALUE` needs handling of its own* is one; *that a sibling pull
request touches the same class* usually is. Six assertion messages and a parameter matrix are not.

**Write the result, not the route.** Once the problem and the chosen behavior stand, add a link only
where a reviewer would otherwise need it, and as the conclusion (severity, affected users,
reachability, compatibility, remaining scope): `Inside the driver the defect is latent, and the
class is public API` is the conclusion; the property name, the header arithmetic, and the `assert`
that guards them are the route. How the defect was found (an audit, a review, a sweep, a tool), who
reviewed the change, and what the author checked on the way are not written. A change no caller can
reach (an inconsistency inside a class that no path triggers) gets no sentence: the diff shows it,
and no review decision rests on it. A claim about code outside the diff earns a sentence only where
it answers a reviewer's question (is the same defect elsewhere? does any test cover this?), and then
as the conclusion with its check in the same sentence: `no test turns escape processing off; git
grep setEscapeProcessing over the tests finds nothing` backs the problem a reviewer decides on,
while `, which nothing else in the repository uses` answers no question and is cut. An aside that is
not about this change's own risk (how another server version behaves) is cut, not proven in the
text.

**Length follows the change.** A fix of a few lines takes one to three short paragraphs; a fix in
one class rarely needs more than about 250 words of prose. Past that, re-read the description
paragraph by paragraph under the decision question (measured: a fix in one class was described in
807 words, its maintainer called it verbose, and 420 kept every fact a reviewer decides on; ten
fixes of one to twenty-five lines took 81 to 443 words, and the same maintainers asked for less). The
usual surplus is the old code retold in the Why slot, the tests narrated, a passing run, a neighbor
that has landed, and a derivation whose conclusion is one sentence.

The count is of prose outside fenced blocks. Outcome lines in slot 3, the error texts and other
literals a reader searches for, a snippet that shows the problem, and a manual check's command and
output are outside it; cutting one loses a fact
one to one and is never how a description gets shorter.

**State each causal link once.** The Why slot carries the symptom and the condition that makes it
reachable. The What slot carries the new behavioral boundary, and each outcome once. Verification
carries only what the diff and CI do not show.

**Each artifact has a primary level of detail.** Repeat a lower-level fact only where the reviewer
needs it to understand or challenge the decision.

| Artifact | Its level |
| --- | --- |
| the diff | implementation detail |
| the tests | individual cases, fixtures, parameter matrices, failure output |
| the doc comment | the durable API contract |
| the commit message | why the change was needed, for whoever runs `git blame` years later |
| the changelog | the released, user-visible symptom |
| the pull request | the problem, the decision, the scope, and what the diff and CI do not show |

**In the What slot, name the behavioral change, not the artifacts that carry it.** `Javadoc records
the rule` and `changelog entry added` are changed files the diff already shows. A doc comment earns
a line only where the contract it states is itself under review, and even then do not quote its
wording, which is the part most likely to change before merge. A documentation section the change
adds or rewrites is summarized in a sentence and linked; its configuration table or list of setups
is reviewed in the diff, not copied into the description.

The same holds for the code, in every slot: a sentence whose content the reviewer recovers from one
hunk (`X is removed`, `Y now calls Z`, `the accessor asserts W`, `the first two tested a != null &&
a.length == 0`) is translation, even under a lead-in that states a reason, and so is a sentence that
restates the code comment or the changelog line the same diff adds. The Why slot is where the old
code gets retold; where the old lines show the defect, show them instead. A decision does not
exempt the sentence: state the reason for the decision, not the edit that carries it. A public
identifier the change adds, removes, or renames (a system property, a flag, an option) is the
exception: name it once, because readers search for the change by that string (§5).

*Before:* `With the pool opened at startup, the lazy ensureOpen() calls are removed,
QueryExecutor.execute now uses sendDirect instead of sendWithRetry, and Pool.acquire() checks that
the pool is open.`

*After:* `The pool opens at startup, so a caller that runs before startup completes fails at once
instead of opening the pool on demand. QueryExecutor.execute used sendWithRetry only to reopen a
closed pool; with the pool open from startup it sends directly.`

The removed `ensureOpen()` calls are gone from the text: the diff shows them, and the first
sentence says why they are no longer needed. The `IllegalStateException` that the early caller now
gets from `Pool.acquire()` is an outcome, stated once, with its text (slot 3).

**Keep a value where the decision depends on it.** A threshold, a version, an identifier, or a
magnitude stays when changing it would change the conclusion, the compatibility boundary, or what a
test discriminates. A value that is only test construction leaves with the sentence that carries
it: the detail and the claim resting on it leave together, or neither does.

**An approach you tried and rejected earns a collapsed block, when a reviewer would propose it.**
The What slot names the alternative a reviewer would raise in one sentence, with the mechanism that
rules it out, stated as a fact about the merged code. An obstacle the change itself removes is a step
the change had to take, not a reason against the alternative; check the mechanism against the code
after the change, above all when it is retold from someone else's discussion. An approach you
actually tried, with a measurement, goes in a `<details>` block with a one-line `<summary>`, after
the What slot and before verification. Each entry states a mechanism or a measurement, in one short
paragraph: *the watcher's consumer thread needs the same lock, so the event cannot arrive while the
build waits; measured, 6 timeouts in 6 runs*. An entry that reports the alternative as considered
and this one preferred is unfalsifiable and belongs nowhere, and so does every idea anyone had.

#### Verification

**The reviewer has the diff and the CI result.** Do not write what either shows: which tests exist
or are new, what they run, their parameters, that they fail without the change or pass with it, how
many pass, or the command that runs tests CI already runs (measured: passing runs narrated in two
pgjdbc descriptions of thirteen, and a `./gradlew` command in eight of ten). A new test that
fails without the change is the default, and the default is not stated.

The slot carries the exceptions, one sentence each, and is absent where there are none:

- a test that passes without the change: it pins behavior that already worked, or the side the
  change must not move (an escaped quote that must still not end the string);
- a test that needs what CI does not provide (a server version, a JVM flag, a manual step);
- a test that guards a future change (one that fails when a constant is added without being
  classified);
- a test removed or narrowed, with the coverage lost and the reason;
- which test guards which site, where the change alters several and the diff does not pair them,
  written as the pairing (`| Site | Guarded by |`), not as the mutation run or the search that found it;
- a manual check no test repeats: the command and its literal output, as run.

Name a test class only for one of these. A list of test classes followed by one clause about all of
them is the diff read aloud, and the clause is false for the first class that differs (measured:
drafts named 12 to 16 classes each, and two of three said `all drive a scripted socket` over a list
that included three tests that need a server; with this rule, 2 to 5).

**A claim about the code that neither a hunk nor a test establishes names how it was checked**: the
command, or the file that carries the fact, in the sentence that makes the claim. A docs-only or
configuration change is made of such claims (*every test under this directory is JUnit 5*), and a
reviewer who is not told how they were checked takes them on trust or repeats the search.
*Documentation only* names the kind of change, not what was checked. A claim no review decision
needs is not made at all, and then needs no check.

#### Scope

**A claim about neighboring work is a claim about the world now.** A description that calls a merge
trivial, simple, or mechanical without having looked has predicted rather than reported; two changes
that create the same path conflict over the whole file. Describe the overlap and leave the
difficulty to whoever resolves it. Where both are still open, or one is stacked on the other, name
the paths they share, because that decides merge order. Once one has landed, or a split is done,
the relationship is history: omit it (`which no longer carries this commit`, `this branch is rebased
on #4400`).

For related or stacked pull requests, describe the relationship as scope: one sentence on where they
overlap and whether any of them is a dependency. Do not summarize what each one changes, and do not
describe a neighbor's implementation or tests unless that changes how this one is reviewed. Where a
follow-up exists, name its number; where it does not, state what this change leaves out (`GSS
handling is outside this change`). `A separate pull request follows for that` is unfalsifiable when
written and stale once the number exists.

**A question the issue or the review left open is answered, kept open, or left out.** Where the code,
a test, or another source you verified answers it, give the answer and its evidence, and do not
repeat the question as open. Where only a maintainer can answer it, as with whether a compatibility
break is intended, keep it in the Scope slot as a question, with the decision it needs and the
evidence the maintainer needs to make it: the code shows the break, and not whether the break is
wanted. Leave
a question out only when it does not bear on this change (measured: three of three drafts repeated
as open a question the code answered).

### Changelog entry

Five parts in order, under a category heading. §3 argues the order.

| # | Part | Reader | Answers |
| --- | --- | --- | --- |
| 1 | **Category**: Added, Changed, Deprecated, Removed, Fixed, Security | R4 | Which kind of change is this? |
| 2 | **The observable change**, self-describing without the heading | R4 | What can I now do, or what now happens differently? |
| 3 | **The symptom and the trigger**, diagnostic quoted as a literal, setting or condition named; for a defect nobody has observed, the condition alone (§2, slot 2) | R3 | Can I grep this with my log line? Does the condition match my deployment? |
| 4 | **References**: pull request or commit, issue, CVE | R3, R2, R5 | Where is the detail? |
| 5 | **Compatibility and action**: breaking or not, what the reader must do, and for a regression the version that introduced it | R4, R5, R3 | Will my upgrade break? Am I on an affected version? |

Each entry must be self-describing as if no category heading existed, because dependency bots
quote entries out of context. `json-parser 8.0.2 is fixed (#295)` is the antipattern: it names a
ticket and explains nothing. The introducing version in part 5 is written only where a `Fixes:`
trailer or a bisect established it, never guessed.

*Before:*

```text
### Fixed
- Bug fixes and performance improvements.
- Fixed #19016.
```

*After:*

```text
### Fixed
- Set a request timeout for `docker_sd` and `dockerswarm_sd`. Previously an
  unresponsive daemon could freeze discovery indefinitely, silently pinning
  targets to a stale snapshot. #19237
- Fix silent data loss and a crash loop when `stale_series_compaction_threshold`
  is set in the config file. Regression since 3.12.0. #19016
```

## 3. The changelog entry is the on-call reader's artifact too

The upgrading user and the on-call engineer open the same file with different questions, and most
changelog guidance writes for the first. One entry serves both if its parts are ordered so that each
reader stops where their question is answered: the observable change first, because R4 stops there
for a feature; the symptom and trigger second, because R3 greps for it and R4 skips one clause; the
references third; compatibility last, because R4 and R5 read it and R3 reads the version.

The order is a decision, and its argument is cost: the symptom in second place costs R4 one clause,
while the symptom omitted costs R3 the whole entry, because nothing in it matches their search.

**Breaking changes are marked in place and sorted first within their category**, with a
`**Breaking:**` prefix, so that anyone scanning Changed or Removed sees them where they are. A
separate top block is a house option for release notes long enough that R4 cannot scan every
category. **A Security entry leads with its CVE identifier** where one exists, because R3 and
security tooling match on it.

**Quote the diagnostic as a literal**, everywhere it appears: exception class, error text, error
code, log line, exactly as emitted, punctuation included. Under-reporting the detail means the
reader cannot make the match later; over-reporting buries the distinguishing detail. The entry names
the public identifier the reader will grep, spelled as the code spells it, and both versions where
the project versions its releases: the one that introduced the defect and the one that fixes it.

## 4. The merge model decides where the text ends up

The merge model changes three things: which line becomes the subject of the permanent commit, what
becomes its body, and which of the branch commits survive as commits of their own. Detect it before
applying anything in §5 or §6.

Count the last forty commits on the target branch by shape. Read the branch the pull request
merges into, first-parent only, so that neither the branch's own unmerged commits nor the commits
behind a merge commit enter the count. The second line takes the name of that branch from the pull
request; before the pull request exists, it takes the remote's default branch, the usual target and
the best guess at the merge setting, though a ruleset can allow other methods on another branch.

```bash
remote=origin
target=$(gh pr view --json baseRefName --jq .baseRefName 2>/dev/null) && target=$remote/$target || target=$(git rev-parse --abbrev-ref "$remote/HEAD")
git log -n 40 --first-parent --format='%P%x09%s' "$target" -- | awk -F'\t' '$1 ~ / / {m++; next} $2 ~ / \(#[0-9]+\)$/ {s++; next} {p++} END {if (NR == 0) {print "no commits read: the target branch is not on the remote"; exit 1} printf "merge %d squash %d plain %d\n", m, s, p}'
```

`remote` is the remote of the repository the pull request merges into: `origin` in a clone of that
repository, usually `upstream` where `origin` is a fork, whose copy of the branch may be stale. Set
it, and type nothing else into the lines; in particular, never a branch name. Whoever creates a
branch chooses its name, and git accepts names that contain `'`, `;`, or `$(`: typed into the
command, even between quotes, such a name can close the quote and run the rest as shell. Expanded
from the variable, the name reaches git as one argument and is never parsed as shell, and the `--`
after it makes git read it as a revision even where a file of the same name exists. Where
`$remote/HEAD` is missing, `git remote set-head "$remote" --auto` sets it; where the count reports
no commits, fetch the remote.

The squash settings, and the merge commit settings rule 5 depends on, differ only in the body. In
the same shell, `git log -n 10 --first-parent --format='%h %P%n%b%n' "$target" --` prints the bodies
of the latest ones.

A commit with two parents is a merge whatever its subject says; the parent count is what tells a
merge commit under GitHub's "pull request title" setting from a squash, since both end in `(#n)`.

| Shapes in the count | Model |
| --- | --- |
| `squash` only | Squash merge; a body of `* subject` bullets under one of them means the default setting or "title and commit details", no body at all means "pull request title", a body shaped like a description means "title and description", unless the pull request had one commit, whose message the first two settings copy as well |
| `plain` only | Rebase and merge, or a repository pushed to directly; the shape is the same and the consequences are too. On GitLab, also a squash under the default template, which appends no number, and only a house rule tells that apart; without one, the default at the end of this section |
| `squash` and `plain` both | Ambiguous: squash and rebase both allowed and chosen per pull request (below), or squash beside direct pushes; without a house rule, the default at the end of this section |
| `merge` present | Merge commits are enabled; a `squash` or `plain` line beside them is another method also enabled, or a direct push |

The shapes are evidence of what the maintainers did, not of what the repository setting allows: a
maintainer can type `(#n)` into a rebased subject or strip it from a squash, and a direct push
looks like a rebase. A `CONTRIBUTING.md` or `AGENTS.md` line that names the method wins over the
count; `references/merge-model.md` has the lines.

| Model | Subject of the permanent commit | Body of the permanent commit | Branch commits that survive |
| --- | --- | --- | --- |
| Squash, default message | For a single-commit pull request, that commit's subject, number appended; otherwise the title, number appended | That commit's body; otherwise the branch commit messages as a bulleted list | None, and every message lands as a bullet, `Fix lint` included |
| Squash, "pull request title" | The pull request title, number appended | Nothing | None, and no message reaches `git log` |
| Squash, "title and commit details" | The pull request title, number appended, for one commit or many | That commit's message for one commit; the branch commit messages as a bulleted list for several | None, and every message lands as a bullet, `Fix lint` included |
| Squash, "title and description" | The pull request title, number appended | The description | None |
| Merge commit | Each branch commit keeps its own; the merge commit's subject is `Merge pull request #n from …` under the default message, with the title as its body, and the title with the number appended under "pull request title" and "pull request title and description" | Each branch commit keeps its own; the merge commit's body is the description under "pull request title and description" and nothing under "pull request title" | Every one, behind a merge commit that a `--first-parent` reader sees instead |
| Rebase and merge | Each branch commit keeps its own; nothing is appended | Each branch commit keeps its own; the description is never copied | Every one with changes, as a separate commit that `git bisect` can stop on; GitHub rewrites the SHA and the committer, keeps the message, and drops a commit that was empty |

GitHub's default squash setting is the first row, and GitHub lets a repository allow several
methods at once, with the merging maintainer choosing one per pull request. GitLab's default squash
template is the title alone, and a project can compose the description, the first commit, all
commits, and the closing issues. The merging maintainer can edit the message before merging on both.

1. Every commit that will survive is a full commit message (§2). Under rebase and merge, and under
   a merge commit, that is every commit on the branch; under the default squash and under "title
   and commit details" it is the first, since the messages land as bullets; under "title and
   description" it is none, and the description takes the role; under "pull request title" it is
   none, and the title is all that lands.
2. Under rebase and merge, and under merge commits, tidy the branch before review. A `Fix lint` or
   `Apply suggestion` commit lands on the default branch as a commit of its own, so squash it into
   the commit it corrects before the merge. Under the default squash the same commit lands as a
   bullet in the body.
3. Under rebase and merge, the platform appends nothing. Where an issue exists, put its number in
   the commit body, as `Fixes #n` or in prose, or `git log` will never link the commit to its
   discussion. The issue number is known before the pull request exists; the pull request number
   reaches a commit only by amending after the pull request is opened, so the issue is the
   reference to rely on. Without an issue the body carries the problem itself, and no reference is
   invented for it.
4. Write the title as the commit subject it may become: under "pull request title", "title and
   commit details", and "title and description" it is the subject of every squash, under the
   default message it is the subject of a multi-commit squash, under a merge commit it is the
   subject or the first body line as the setting decides, and under rebase and merge it is the
   line the reviewer picks from a list. A prefix a release tool reads (rule 7) goes on the title
   for the same reason.
5. Under a squash or a merge commit with "title and description", the description is the body of
   the commit a `--first-parent` reader sees: shape it as §2's commit body, keep reviewer-only
   content out of it, and keep verification to at most one line of what the diff and CI do not
   show (§2), with transcripts and checklists moved to comments. Under every other setting the description stays
   on the platform, and a template's checklist may stay in it. Which merge commit setting a
   repository uses shows in the body of any merge commit in the count.
6. `Fixes #n` and `Closes #n` close the issue only when the change merges into the default branch;
   on any other target the keywords are ignored, so a backport carries the reference for humans.
7. A release tool reads either the commits on the default branch (release-please, semantic-release:
   the squash subject, or under rebase and merge every commit) or the pull request titles and labels
   (release-drafter, GitHub's generated release notes). Find out which tool the repository runs, and
   put the prefix or the label where that tool reads it.

**Where squash and rebase are both allowed**, the maintainer picks one per pull request, and the
author cannot tell in advance. Write for both: every commit self-standing with its number (rules 1
to 3) and the title as a subject (rule 4). Rule 5 applies only if the squash setting turns out to
be "title and description"; under the default it does not.

What rule 1 prevents, from a squash under "title and commit details" of a pull request whose
description ran to five paragraphs of mechanism and measurements:

```text
fix(cache): re-add cacache.verify() to garbage collect orphaned content (#44987)

* fix(cache): re-add cacache.verify() to garbage collect orphaned content

* Fix lint

* Apply suggestion from @reviewer

* Apply suggestion from @reviewer
```

That is all `git blame` will ever show. Under rebase and merge the same pull request lands as four
commits, three of them `Fix lint` and `Apply suggestion from @reviewer`, and under merge commits
the four sit behind a merge commit whose body, under GitHub's default message, is the title and
nothing more; in each case the description is never copied, so the commit messages carry problem,
impact, and approach whether or not the description repeats them, because the description is
reachable only while the platform is.

**Default when detection fails**: write every branch commit as a full commit message, with the
issue number in its body where an issue exists, and write the description so it can stand as a
commit body. This is what the strictest rows above demand at once; it costs one paragraph of
duplication when the repository turns out to merge or rebase, and loses nothing in every other
case.

**Verification does not belong in `git log`.** Email workflows strip it below `---`; pull request
templates ask for it in the description; a squash setting can copy it into the body. R1's need is
met in the pull request; R2's noise is kept out of the history. Where the description will become
the body, rule 5 applies.

Where every commit says `See #n` and none says `Fixes #n`, the description says in one sentence why
the issue stays open; the trailer choice was a decision and the reader should not have to infer it.

## 5. Trailers and the identifiers a reader greps

Trailers are a block of `Key: value` lines at the end of the message, after a blank line, with no
blank lines inside; keys are ASCII alphanumerics and hyphens. Each one has a consumer, and the
consumer decides whether it is worth writing.

| Trailer | Consumer | Reader | Write it when |
| --- | --- | --- | --- |
| `Fixes: <12+ hex sha> ("<subject>")` | Kernel stable scripts, to pick the branches that need the fix | R5, R3 | The project uses it; elsewhere it is prose only R5 reads, and still worth a line for a regression |
| `Fixes #n`, `Closes #n`, `Resolves #n` | GitHub and GitLab: link, and close on merge to the default branch | R2, R5 | An issue exists |
| `Closes: <url>` (kernel) | Humans and regression trackers; a public URL is required | R2, R3 | The project uses it |
| `Link:` | Humans | R2 | A discussion or archive exists |
| `Backpatch-through: <major>` | PostgreSQL's release-note tooling, which groups identical messages across branches | R5 | The project back-patches and uses it |
| `Cc: stable@vger.kernel.org # <ver>: <sha>: <subject>` | Kernel stable team; the sequence means `git cherry-pick <sha>` then this commit | R5 | Kernel only |
| `Reported-by:` | Credit | R2 | Someone reported it |
| `BREAKING CHANGE:`, or `!` after the type | release-please and semantic-release: major bump | R4, through the tool | The tool is present |
| `Co-authored-by:` | Platform attribution | none of the five | Provenance requires it |
| `Change-Id:`, `Signed-off-by:` | Gerrit; the DCO | none of the five | The workflow requires it |

**Identifiers.** Beyond the diagnostic and the versions of §3, these decide what a search finds.

- The public identifier the change touches: option, flag, class, method, configuration key, spelled
  as the code spells it. Future readers search the history by these strings. A private helper is
  named only where its name is what the reader will grep for.
- The issue identifier, beside the one-line why, never instead of it (§2).
- A section of a document in the repository, with its heading text at the first mention:
  `TESTING.md §4 Running the test suite` where the headings are numbered, or `the "Running the test
  suite" section of TESTING.md`; later mentions may say `§4` or `that section`. The number changes
  with the next inserted section and the description outlives it; the heading text is what the
  reader searches the file for. A published specification is cited by its own number, `RFC 9110
  §15.5.1`, `JLS §5.1.2`: the numbering is frozen with the document, and the number is what its
  readers search for.
- A link, in a pull request or issue description, to what the diff does not show. The diff shows
  changed lines as source, so a link is owed at the first mention of the rendered section a docs
  change edits, of code outside the diff, of a specification, of another project's documentation,
  and of a pull request or issue by number. Not of text inside the diff: the reviewer has it open.
  A specification links by its own anchor (`https://www.rfc-editor.org/rfc/rfc9110#section-15.5.1`,
  the JLS or PostgreSQL page with the release in its path). A file in the repository links by a
  permalink, `https://github.com/<owner>/<repo>/blob/<sha>/<path>`, with `#L<from>-L<to>` for code
  and the heading anchor for rendered Markdown (the heading lowercased, punctuation other than
  hyphens dropped, spaces turned into hyphens: `## 5 - Extending the test suite with new tests` is
  `#5---extending-the-test-suite-with-new-tests`). `<owner>/<repo>` is the repository the file lives
  in, and `<sha>` a tag or a full commit hash that repository has. For another repository, that is
  the tag or commit whose code the sentence is about. For the repository the pull request targets,
  the commit follows from whether the pull request changes what the link shows. Content the pull
  request leaves unchanged links at `git merge-base` with the target branch, which stays fixed while
  the branch is reworked. Content it adds or changes, such as the rendered section a docs change
  edits, is not there in that form at the merge base and links at the head commit of the pull
  request, still under the target repository's `<owner>/<repo>` when the branch lives in a fork,
  since GitHub serves a fork's commits there. A later push that changes the linked content leaves
  the link on a superseded version, which GitHub may also garbage-collect once a force-push leaves
  it unreachable, so rebuild those links from the new head after each such push; GitHub keeps the
  last head of a pull request under `refs/pull/<n>/head` after the merge. A branch name is never the
  `<sha>`: it moves with every push and is gone once the branch is deleted. Code in another
  repository is always a full permalink, never a bare path. The link text is the citation itself
  (`TESTING.md §5 Extending the test suite with new tests`,
  `V3ReplicationProtocol.configureSocketTimeout`), never `here`; one link per identifier, at its
  first mention. Code in a JDK or another project is named with its version and linked only where
  the URL was opened, and no link is written whose URL was neither built from one of these patterns
  nor opened, as `english-developer-style` §7 rules out an invented issue or pull request number.
- In a commit body, or in a description that a squash of "title and description" copies into one
  (§4 rule 5), code of this repository is named by path and identifier and carries no URL: the
  reader has `git show` and `git blame`. A specification, another project's documentation, or
  code in another repository keeps its full URL, moved out of the sentence into a `Link:` trailer,
  one per line, or into a `[1]` footnote above the trailers where the project writes them; the
  citation text stays in the sentence. Each footnote is referenced once in the body and each
  reference has its footnote.
- Identical messages across branches when back-patching, where tooling groups them; where the
  branches diverge in behavior, one branch-specific line beats a misdescription.

## 6. House style, gated on the workflow

These prescriptions serve a tool or a process, not one of the five readers. Apply each only where
the detected workflow consumes it; a repository's `CONTRIBUTING.md`, commitlint configuration, or
existing history shows which.

| Prescription | Serves | Apply when |
| --- | --- | --- |
| `type(scope):` prefix | release-please, semantic-release, commitlint | The history already carries prefixes or a config names the tool. Where it does, the prefix is mandatory and the imperative is the first word after it. The prefix gives authors the impression that the message is descriptive; the body still owes the why |
| 50- or 72-character subject | Terminal and email display | The project states a limit; it is a linter's check |
| `Signed-off-by:` | The DCO | The project enforces it |
| `Change-Id:` | Gerrit | The history shows it |
| `Discussion:` URL | PostgreSQL's mailing-list archive | PostgreSQL |
| `/kind`, `/release-note-none`, fenced `release-note` block | Prow | The pull request template has them |
| One news-fragment file per change | towncrier's merge-conflict avoidance | A `newsfragments/` or `changes/` directory exists |
| An `Unreleased` section | Entries written in the pull request | Keep it where entries are written in the pull request; drop it where they are curated at release. Default: keep |
| Content below `---` in the message | `git am` | Email patches only; in a pull request the separator is inert text and everything below it lands in the body |

The principle behind each transfers when the mechanism does not: mark fix versus feature where R5
reads it (a label, a category, or a prefix); name backport prerequisites where R5 looks (the scope
slot, a label); keep the user-facing sentence separate from the reviewer-facing description.

## 7. When to write nothing

- No changelog entry for maintenance noise: dotfiles, development-only dependencies, formatting,
  CI. Where the tooling demands a line, `NONE` is the line.
- No section for an absent concern. A description with no breaking change, no follow-up, and no
  rejected alternative has no such sections; an empty heading is not a gap to fill. A claim about
  the code that the diff does not show still names its check (§2).
- No tool-attribution line (`Generated with …`): it answers none of the five readers.
- No verification narrative in the commit body (§4).
- No paraphrase of the diff. A body whose sentences map one to one onto hunks adds no rationale;
  R2 has the diff. In a description, the same test applies sentence by sentence, in every slot
  (§2).

## 7a. Editing an existing description

The "which review decision becomes harder" test and the rule that each causal link is stated once
(§2), and the literal treatment of a quoted diagnostic (§3, and `english-developer-style` §5), apply
here unchanged. The growth budget is the authoring skills' shared rule: **restructuring is free, and growth
is paid for by a fact the old version did not carry** (a symptom, a condition, a version, a measured
value, a dependency between changes); name the fact, or keep the old wording. A description already
within §2's length for its change is presumed not to grow. Prefer cutting to rewording: where
the old text is right but carries noise, cut the noise and leave the rest as written, and never
trade a literal for a description of it. Two rules are this skill's own:

- **A released changelog entry is not yours to reword.** It has been read, quoted, and linked. Fix a
  wrong version or a wrong CVE and leave the wording.
- **A rewrite that moves a fact between artifacts says where it went.** A symptom cut from the
  description because the changelog entry now carries it is a move; the same cut with no entry is a
  loss.

## 7b. Comparing two versions

Read the old version first and reach the verdict last; the new version was written second and reads
better for it, and a fact that vanished leaves no trace in the text that replaced it.

1. List the old version's facts before you read the new one: a symptom, a condition, an identifier,
   a version, a measured value, a named test, a dependency between changes, a stated non-goal. A
   topic sentence is not a fact.
2. Mark each fact present, restated, or absent, and defend every absence in words. *The new wording
   covers it* is not a defense, and neither is *the diff implies it*, except for what §2 leaves to
   the diff and CI: a test's name, its construction, that it is new, that it fails without the
   change, and how many tests pass.
3. Only now count the delta, under §7a's budget.
4. Check what the new version asserts against the diff and the tests, not against the old text; the
   old text is provenance, not evidence.
5. Name the finding: lost fact, unpaid growth, unsupported claim, diff paraphrased, symptom dropped,
   diagnostic retyped, verification in the permanent body, reviewer content in a body the squash will
   copy, issue link standing in for the why, edited released entry, invented identifier.

## 8. Review checklist

- Reader: for every sentence, which of R1 to R5 asks the question it answers (§1)?
- Subject: does it name the change, and would it identify the commit in `git log --oneline` (§2)?
- Problem: does the body open with what was wrong, before the fix, or right after the breaks where
  §4 rule 5 copies a description that leads with them (§2)?
- Symptom: is the diagnostic quoted as a literal, with the trigger condition (§2, §3)? Is every
  symptom quoted from an observation, or traced in the code and marked as derived? For a defect
  nobody has observed, does the slot end at the condition, with no word on what found it? For a
  defect with no symptom by construction, is that stated?
- Why: is the slot present, and is there a sentence of reason beside the issue link, not only the
  link (§2)?
- Approach: is the alternative a reviewer would propose answered with a mechanism or a number (§2)?
- Verification: does the slot carry only what the diff and CI do not show (a test that passes
  without the change, a precondition CI lacks, a removed test, a test-to-site pairing, a manual check
  with its literal output), and is none of it in the commit body (§2, §4)? Is any test listed,
  marked new, said to fail without the change, counted, or given a command CI already runs? Does each
  claim about the code outside the diff name its check?
- Caller: where the change adds or alters an outcome a caller can observe, does the description
  state each distinct outcome once, as a line under "User-visible changes" where it has headings or
  in the What paragraph where it has none, breaks first, and does each
  commit that adds one carry it under `User-visible:` (§2)? Does a line carry the exact text and its
  error code or exception class only where the outcome emits them? Is a deliberate non-change a
  reader would expect stated under `Not changed:`?
- Breaks: where the change breaks code that works on the released version and the next release
  from the target branch is not a major, or is unknown, does the description open with the break
  lines, and does slot 3 keep only the other outcomes (§2)? Where nothing breaks, is there no lead
  and no empty heading?
- Headings: absent unless the description leads with breaks or describes a related or stacked
  change, and absent from a description that §4 rule 5 makes a commit body (§2)?
- Shown: where a few lines of code, a command and its output, or an error text show the problem, are
  they there in place of prose that retells them, and is no literal traded for a description (§2)?
- Route: is no finder, reviewer, tool, empty search, or aside left, and does every claim about code
  outside the diff answer a reviewer's question (§2)?
- Decision: for every paragraph, which review decision becomes harder without it (§2)?
- Translation: delete each sentence in turn, in the Why slot as in the What slot; where the diff, a
  code comment it adds, or its changelog line still says it, leave it deleted (§2).
- Length: is a fix of a few lines one to three short paragraphs, and was a description past about
  250 words of prose re-read under the decision question (§2)? Were the outcome lines and literals
  left out of the count, and left in the description?
- Alternatives: is an approach a reviewer would propose answered in one sentence, and a tried one in
  a collapsed block with a mechanism or a measurement (§2)? Is that mechanism a fact about the
  merged code, and not an obstacle the change itself removes?
- Discussion: where verified evidence settles a question from the issue or the review, does the
  description give the answer rather than repeat the question as open? Is a question that only a
  maintainer can settle kept in the Scope slot, with the decision it needs and the evidence for it?
  Is a question dropped only when it does not bear on this change (§2)?
- Title: does it name the component and the observable change, within about 100 characters (§2)?
- Scope: is every gap named as intentional, every follow-up by number, every stacked change by its
  overlap and order (§2)?
- Changelog: category, observable change, symptom, reference, compatibility, in that order; breaking
  marked in place and first; CVE leading a Security entry (§2, §3)?
- Merge model: read from the history; every commit that survives the merge written as a full body,
  with the issue number where an issue exists; no `Fix lint` commit left to land on its own under
  rebase and merge (§4)?
- Trailers: each one has a consumer in this repository, and the closing keyword targets the default
  branch (§5)?
- Open issue: where every commit says `See #n` and none says `Fixes #n`, does the description say in
  one sentence why the issue stays open (§4)?
- Identifiers: does every issue, pull request, commit, and version number exist, or stand as a visible
  placeholder (`english-developer-style` §7)? Does the first mention of a section of a repository
  document carry its heading text (§5)? Links: does each first mention of a rendered section, code
  outside the diff, a specification, or another project's documentation carry a link built from a
  known pattern, at the merge-base commit for content the pull request leaves unchanged and at its
  head for content it adds or changes, rebuilt after a push that changes it, never at a branch name,
  none to text inside the diff, and in a commit body or under §4 rule 5 none to this repository's
  code and the external ones only as a `Link:` trailer or a footnote (§5)?
- House style: prefix, limit, sign-off applied only where the workflow consumes them (§6)?
- Nothing: no entry for noise, no empty section, no diff paraphrase, no predicted merge difficulty
  (§7)?
- Rewrite: net delta defended, causal links stated once, released entries untouched (§7a)?
~~~~~

### The diff

~~~~~diff
diff --git a/agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md b/agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md
index f62bc383..52c6d812 100644
--- a/agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md
+++ b/agent-packages/test-authoring/.apm/skills/test-authoring/SKILL.md
@@ -101,10 +101,11 @@ name would fail it, do not write it.
 
 Two oracles turn that judgment into evidence, and a reviewer may ask for either:
 
-- **Red on the base commit.** A regression test is observed failing on the code before the fix and passing after it,
-  and the pull request carries the evidence: the test in its own commit ahead of the fix, or the pasted failing output
-  with its file and line. A test the reviewer has only been told exercises the bug is a claim. Check that the failure
-  on the base commit names the bug's symptom, not a missing symbol.
+- **Red on the base commit.** A regression test is observed failing on the code before the fix and passing after it.
+  Check that the failure on the base commit names the bug's symptom, not a missing symbol. A test nobody has seen red
+  is a claim. Whether the pull request description mentions the red run, and how, is `change-description-authoring`'s
+  to decide; where a reviewer asks for the evidence, it is the test in its own commit ahead of the fix, or the failing
+  output with its file and line.
 - **A surviving mutant on a changed line.** Where the repository runs a mutation tool, read its verdict as the tool
   defines it: *no coverage* is a missing test; a mutant that does not compile is no information; *survived* on a line
   the change touched is a candidate gap, and the writer settles it. A survivor that changes behavior the
@@ -289,7 +290,7 @@ them first; a mutation run confirms most of them.
 | A change detector | An in-order verification chain that mirrors the method body; a constant compared with its own literal; a snapshot of private structure | Test the behavior that depends on the decision: `retried five times and made no sixth attempt`, not `MAX_RETRIES == 5` |
 | An assertion weakened until it passes | Equality replaced by not-null, a type check, `contains`, `length > 0`; a widened range or delta | Assert the value. An existence check where the behavior defines a value is a sanity check, not a test |
 | A snapshot accepted unread | The snapshot file updated in the same commit as the behavior, with no note on what changed | Read it, name what changed and why, and narrow it to the output the behavior defines |
-| A regression test never seen red | No failing run, no test-first commit, no pasted output in the pull request | The red run on the base commit (§1) |
+| A regression test never seen red | No failing run on the base commit, by the author or by a test-first commit | The red run on the base commit (§1) |
 | An assertion that is never executed | The assert is not on the test's straight-line path: behind a condition that is false, in a loop over an empty collection, after an early return, inside a callback nothing invokes, or after a line in the same `try` block that throws first, with a `catch` that swallows it | Move the assertion to the top level of the test, or assert the condition that was supposed to hold before it (the collection is not empty, the callback ran); delete the swallowing `catch`, or assert on the exception |
 
 Each repair can be gamed in turn, and the reviewer checks the second step too: an assertion added to satisfy the row
@@ -556,7 +557,7 @@ The rules above fall into four buckets, and a review says which bucket each find
 Run this over a test you wrote or one you are reviewing.
 
 - Which production change would make this test fail, and is it a bug rather than a decision (§1)?
-- For a regression test: was it seen red on the base commit, and does the pull request show it (§1)?
+- For a regression test: was it seen red on the base commit (§1)?
 - Can the change alter behavior at all? If not, does the pull request say so; if it is a dependency bump, a
   regeneration, or a build change, does the pull request name the surface the green suite covers (§3)?
 - For a change made for speed or memory, is the behavior preserved asserted, is the improvement measured where the
~~~~~
