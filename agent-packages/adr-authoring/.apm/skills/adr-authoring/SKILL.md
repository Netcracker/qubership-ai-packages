---
name: adr-authoring
description: >-
  Author an Architecture Decision Record. Use whenever the user wants to capture, write, or draft an architecture or
  system-design decision — "write an ADR", "document this decision", "add a decision record", "we decided to use X,
  record it" — even when they don't say "ADR" but describe a choice worth tracking (a pattern, a non-functional
  requirement, a dependency, an interface, or a tool selection). Also use to supersede or amend an existing ADR, to
  rewrite a record so that code can be checked against it, to add or update a repository's ADR reading guide, to name
  the rules a change implements or defers, and to check a change against them.
---

# Authoring an ADR

An ADR has four readers. An approver decides whether the decision is right. A maintainer asks later why the code is
this way. An agent that writes code under the record needs to know what the code must do and how to tell that it does.
A checker, a person or an agent, holds a diff and has to reach a verdict on every requirement of the record.

The format serves the agent that writes code and the checker without costing the other two much: requirements are
numbered rules with a defined vocabulary, each rule names the check that confirms it where one exists, and the reasons
stay in the record. The agent that writes code reads **Related ADRs**, **Terms**, **Rules**, **Confirmation**, and
**Implementation notes**, and anything no rule states is its choice. It works on code, not on a record, so you cannot
rely on this skill loading for it; the repository's guide and the instruction that points at the guide carry what it
needs (**The reading guide**).

## What belongs in an ADR

One decision per record, with one deciding authority and one reason to change. Two decisions that different people
settle, or that change for different reasons, mean two records. Several people may approve one decision. Split no
further: choices that one authority settles for one reason, and that a change would edit together, are one decision and
stay one record. A part that changes what an earlier record decided is handled as **Precedence** says.

Every rule follows from the title and the Decision sentence. A rule that does not, such as the removal of an unrelated
feature or a liveness probe in a record about tokens, belongs in a record of its own, where a reader looking for it will
find it by its title. Where a request covers two decisions, propose the split to the user rather than writing the second
record unasked.

A rule records a decision: the answer to a question that has more than one reasonable answer, which an authority
settles for this system. Sort each requirement before you write it as a rule:

- **Decision**: it becomes a rule, also where the code does not meet it yet and where a dependency already provides it.
- **Defect**: a contract, a convention, or an accepted record already settles the requirement for this system, and the
  code departs from it with no recorded reason. An example is a migration script that drops audit columns that the
  platform's schema convention requires. Restoring the code is a fix, not a decision: it gets no rule, also where the
  input restates the contract as a decision, unless this record replaces the accepted record that settles it, as a
  rewrite or a superseding record does. Propose an issue to the user instead, with its type (such as Bug), a title, and
  the contract the code departs from, or name the issue that already reports the departure. A requirement that only
  makes the fix work, such as a backfill of the restored columns, goes into the same issue. The proposal goes into your
  message to the user, and the record names neither the issue nor the fix.
- **Guarantee of a dependency**: a library, a base image, or a platform promises it to code that follows its contract,
  and no authority chose it for this system. An example is a message broker whose client library deduplicates
  redeliveries within its configured window. The guarantee gets no rule, and code that does not follow the contract
  falls under **Defect**. Where its source is a decision record, cite its rule by what it is about instead (**One
  home**). Where a rule depends on a behavior or limit controlled outside the repository, and a change to it would make
  the rule give a wrong result while the build and existing checks still pass, number it under **Premises** in
  **Context** (`P1`, `P2`, and so on): the dependent rules, the behavior or limit, its source where known, and what
  those rules produce if it does not hold or changes. A source is a specification, vendor documentation, or a recorded
  observation naming the version or environment it was made on. A premise with no such source gets an entry in **Open
  points**, blocking `Accepted` until verified. Any other guarantee that a rule or a reason depends on is a fact in
  **Context**, with its source.
- **Retelling of the code**: it states what the code happens to do, so a change to the code that leaves the decision
  alone would make the record wrong. Examples are the size of the buffer that a file copy happens to use and the order
  in which a seat allocator examines free seats. It gets no rule. The rule behind it states the decision at the level it
  was made, such as "the allocator assigns the lowest-numbered free seat". A bound that comes with a data type or a
  storage format of this system, which no record decides and no contract promises, belongs in the schema that defines
  the type, such as OpenAPI, JSON Schema, or protobuf, or on the system's page of limits, like the one PostgreSQL keeps
  for its own limits. A rule that needs such a bound names the value it limits and cites that schema or page instead of
  copying the number; where neither states the bound, the rule names the value it limits and cites nothing, and you
  propose adding the bound, with the type or format that sets it, to a page of limits in your message to the user. A
  limit of a dependency falls under **Guarantee of a dependency**, and a bound that a published interface, or a
  persisted format that a decision record decides, promises falls under **Contract, not mechanism**. A requirement that
  someone chose, such as 50 items per page of a listing, or that **Contract, not mechanism** makes part of the contract,
  is a **Decision**, also where the code already behaves that way. **Contract, not mechanism** sorts the text of a
  diagnostic instead. Where you cannot tell whether what the code does is a **Decision** or a retelling, ask the user;
  without an answer, write the rule and an open point that asks.

A requirement excluded by **Defect**, **Contract, not mechanism**, or **A rule pays for itself** stays out even where
the input asks for it: tell the user what you left out and why, and include it only if the user asks to keep it after
that explanation. For **Contract, not mechanism** and **A rule pays for itself**, it also stays a **Decision** in a
rewrite of an existing record that already requires it (note its cost to the user instead).

When an input or code departs from an existing contract, convention, or accepted record, sort the departure once:

- where the user, the input, or a recorded reason shows that the departure was chosen, by confirming that it is
  deliberate, by asking to exempt a case from an earlier rule or to override it, or by saying why the new behavior is
  wanted (even without naming the earlier rule), the departure is a **Decision**: apply **Precedence** where a record
  states the contract, or tell the user which agent rule, test, or external contract the departure conflicts with;
- otherwise, where existing code departs and its history, such as a commit message or a review comment, hints that the
  departure was deliberate without settling it, ask the author or user; without an answer, treat it as a **Defect** and
  name the hint in the proposed issue;
- otherwise, where existing code departs, it falls under **Defect** (no rule and no open point; propose the issue
  instead of asking the user to choose between the contract and the departure);
- otherwise, where the input proposes an unexplained departure with no departing code, ask the user whether it is
  deliberate and write the proposed rule with an open point until they answer.

Reach for an ADR when a choice affects structure (for example a pattern such as microservices), a non-functional
requirement (security, availability, fault tolerance), a dependency, a published interface or API, or a construction
technique (a library, framework, or tool). A rough test: if the decision needed a meeting to settle, it is worth
recording.

## Local conventions

- **Location and metadata**: from the repository's records, take the directory, the filename pattern, the numbering, and
  the language, and copy their metadata block as they write it: its fields, its heading levels, and any markdownlint
  comments around them. Take every other section from the template below, even where the existing records lack it. In a
  repository with no records, use `docs/adr/`, `0001-tool-for-password-management.md`, and the template. The
  template's **Owner** and **Participants and approvers** are metadata too: write them only where the existing records
  have such fields, or where the repository's `AGENTS.md`, `CLAUDE.md`, or guide to its records asks for them, and
  leave them out otherwise, also in a repository with no records. Pick the next free number by scanning the existing
  files. ADRs are public unless an exception is approved.
- **Record numbers**: a retired record number is never reused. Where documents outside the repository cite a retired
  number, the record that takes over maps it to the new number in its Context, because a merge can drop the pull request
  description.
- **Status**: four lifecycle roles — `Proposed` (draft), `Accepted` (active and binding), `Rejected` (declined), and
  `Superseded` (retired) — or the repository's existing status vocabulary mapped to those roles (such as `Draft`,
  `Approved`, or `Deprecated` for a retired record). Every rule in this skill that names a status applies by role. A
  new record starts as `Proposed`. Set `Accepted` only once the team has signed off and **Open points** is empty. A
  proposal the team declines merges as `Rejected`: it binds nothing and records why, so that the question is not
  reopened without new facts. Where an accepted record chose another option, the declined one goes under that record's
  **Alternatives considered** instead. Where the team wants to forbid an option, write an `Accepted` record, such as
  "We will not use X", with a rule a checker can apply.
- **Date**: ISO 8601 (`2025-02-16`), and only the date the decision was accepted. On acceptance, record that date in
  the repository's metadata style (such as a Date heading after the status line at the level of the other metadata
  headings, a YAML front-matter field, or a metadata list item).
- **Related ADRs**: a record's **Related ADRs** lists every record the text cites (except a retired number that
  **Context** maps to its replacement, which has no file to link), every background ADR the user supplied in the input
  (**Drafting from the user's input**), every record whose rule this one replaces or adds to, and every accepted record
  that replaces or adds to this one. Leave out any other record that merely exists in the repository (**Cite only what
  the reader needs**). Where a relation is a replacement or addition, the entry states it as **Superseding a whole
  record** or **Superseding part of a record** says; any other entry carries the link alone.
- **Immutability**: an accepted ADR is final once it merges. To change a decision, write a new ADR rather than editing
  the old one. The new record links the old one under **Related ADRs** at once, and the old record links back when the
  new one is accepted. A requirement added to an accepted record goes into a new record the same way; tell the user that
  the accepted record stays as it is. An accepted record takes these edits and no other: the acceptance date
  (**Date**), a retired status (such as `Superseded` or `Deprecated`) when a later record replaces it whole
  (**Superseding a whole record**), a **Related ADRs** backlink added when a later record is accepted (**Related
  ADRs**), an addition to or a correction of **Confirmation** or **Implementation notes**, and an editorial fix that
  changes no rule or premise, such as a broken link.
- **Superseding a whole record**: under **Related ADRs**, the new record writes `"replaces it whole"`, and it names
  the reason in its **Justification** or **Alternatives considered**. When the new record is accepted, set the old
  record's status to retired (`Superseded`) and add `"replaced whole by it"` under the old record's **Related ADRs**.
- **Superseding part of a record**: the old record stays `Accepted`. Under **Related ADRs**, the new record names each
  statement of the old record that it replaces, by rule number, or by section and a short quote where the old record has
  no numbers, and each requirement it adds, by its own rule number. Each rule there takes its whole address, the rules
  of the new record included (**Searchable citations**). When the new record is accepted, the old record gains a line
  under **Related ADRs** that names the same. A `Proposed` record on this branch is not superseded in part: a rule of it
  that loses or is clarified is updated in place as **Precedence** says, and the new record names nothing of it as
  replaced or added.

## Template

Fill this structure. `references/structural-invariant.md` is a whole record written in it, with structural rules.

```markdown
# <The decision, stated as a sentence a reader can act on>

## Status

<Proposed | Accepted | Rejected | Superseded>

### Date

<The date the decision was accepted. Leave this heading out until then.>

### Owner

<GitHub account of the person responsible for this ADR. Leave this heading out unless the repository asks for it
(**Location and metadata**).>

### Participants and approvers

<One line per person or team: the role, the account, and what they approve. Leave this heading out unless the
repository asks for it (**Location and metadata**).>

### Related ADRs

- [ADR-NNNN: <title>](<link>): <"replaces it whole" or "replaced whole by it", or what is replaced or added by whole
  rule addresses (**Superseding part of a record**); leave the description out for a record that is only cited or
  supplied as background (**Related ADRs**).>

## Context

<Facts a reader needs to understand the problem, the constraints on the choice, or the evidence behind it. No
requirement belongs here, and no rule of this record or another is restated (**One home**).>

### Goals

<Include this section only when the sources give outcomes or criteria that guided the choice. A goal still matters
if the team chooses another design; the behavior or structure the team chose is a requirement and goes into **Rules**.
Number goals G1, G2, and so on. Give a priority only where the sources establish it.>

- **G1**. <What matters when comparing the options.>

### Premises

<Include this section only where **Guarantee of a dependency** calls for a premise. Number premises P1, P2, and so
on.>

- **P1** (R1). <The external behavior or limit, its source where known, and what R1 produces if it does not hold or
  changes.>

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
- **P1**: <The check against the real external system, dependency, or runtime that shows the premise holds.>

### Implementation notes

Adds no requirement. <The recommended way to meet the rules, an example, the migration of existing code.>

### Justification

<Why the chosen option won where the reason is not already clear from the rules or alternatives. Cite rules ("(R3, R4)")
or goals ("(G1)") where they explain a choice; a record with no rules explains the Decision.>

### Alternatives considered

- **A1. <A competing option the sources show was weighed, or an earlier answer this record reverses, named so a reader
  recognizes it in the work or system>.** <Why it lost. Cite the rule that forbids it, if any.>

## Consequences

Positive:

- <A gain this decision brings.>

Negative:

- <A cost that counts against the decision, and what it buys.>

Follow-ups:

- <Work left outside the code the record governs that this change cannot do, with its target.>

## Open points

- **O1.** <The question, the answers under consideration, who decides it, and the rules it affects.>
```

A record with nothing to say under **Related ADRs**, **Goals**, **Premises**, **Terms**, **Confirmation**,
**Implementation notes**, **Justification**, **Alternatives considered**, **Positive**, **Negative**, **Follow-ups**,
**Consequences** (when none of its subsections has an entry), or **Open points** leaves that heading out. A record
leaves **Rules** out only where **Form** says so.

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
- **Contract, not mechanism**: a rule states what a component guarantees to its callers, not how a caller uses it today.
  Name the role, such as "policy evaluation", rather than the engine that fills it, such as OPA, unless the record is
  the one that chose the engine. An internal field layout or function name belongs in the code; fields of a published
  interface or persisted format that the record decides are part of the contract. Where the project owns or creates a
  machine-readable definition of that contract, such as a JSON Schema, an OpenAPI document, or a `.proto` file, those
  fields live in that file in the repository, where code or tests load it, and the rules cite its path (unlinked until
  the file exists, with no future issue or pull request named, per **Delivery stays out of the record**) and state only
  the decisions behind it, such as required semantics, unknown-member handling, or versioning, so compatible updates to
  the file need no new record; a short illustrative example may stay in the record. Without such a machine-readable
  definition, a rule states the fields directly. For a diagnostic, such as an error or a log record, the contract is
  what it lets its reader find: the file, the setting, or the member at fault, and, where the accepted values form a
  set, those values. How the text is worded, formatted, escaped, or truncated, including any advice it gives, belongs
  in the code, also where someone chose it: "a circular-reference error names the spreadsheet cells in the cycle" is a
  rule, and "the message puts each cell address in parentheses" is not (**What belongs in an ADR**). Where a program
  matches the text, such as a print queue that pauses when a printer message starts with `Out of paper`, the text is a
  published interface. Where you cannot tell whether a program matches the text, and no one can answer now, keep the
  text in a rule with an open point that asks, as **Retelling of the code** does.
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
- **Result**: a behavior rule (**Form**) about a file or a setting that the governed code reads names what happens when
  the constraint is broken. A structural rule over repository or configuration files names no runtime failure and leaves
  enforcement to **Confirmation**.
- **Exceptions**: an exception sits inside the rule it limits, or the rule points at it by number. A rule that reads as
  unconditional gets checked as unconditional.
- **Precedence**: where a new rule exempts a case from an earlier rule, settles a case an earlier rule leaves unclear,
  or applies to a case another rule decides differently, the two rules do not stand side by side without a stated
  relation. Before numbering a rule, search the records of this repository, and of any other repository that the user
  or a **Related ADRs** line names, for rules on the same case, by the result, the setting, or the subject they decide.
  First decide which rule wins — or, for an unclear case, which record owns the case (the one whose title and Decision
  sentence cover it; where both do, the earlier record). Any exception pointing at another rule states in its own
  sentence that the exception, not the rule carrying it, holds only while the winning rule binds the change. Where the
  new rule yields to an earlier rule, write that exception inside the new rule, citing the winning rule by number, and
  leave the earlier record untouched. Where an earlier rule in another record yields to the new rule (or is the rule
  the input settles an unclear case in), update or replace that rule (the affected rule) only where it would otherwise
  require a different result, forbid the new one, or leave that settled case with two readings (so a checker reading
  that record alone would enforce it or give `Cannot tell`). To decide whether an earlier rule conflicts with the new
  one in that case, disregard every rule this change replaces in any record. An exception that points at a rule no
  longer applies once that rule stops binding. What this change does to the affected earlier rule depends on where it
  is; take the first item that fits:
  - a rule outside this branch, such as one in another repository or in a record that only another open change adds:
    tell the user which rule needs which exception or clarification, or which replacement where its record is accepted,
    and that the two rules conflict until it gets one; add a follow-up for a rule in another repository;
  - a rule of a `Proposed` record on this branch: where the new rule exempts a case from it or overrides it, add that
    exception to the affected rule in this change, pointing at the winning rule by number, rather than folding the new
    rule's result into the earlier rule unconditionally; where the input settles an unclear case in the earlier rule,
    clarify that rule in place and add no second rule for the case if the earlier record owns it, or add an exception
    pointing at the new rule if the new record owns it; correct any title or Decision sentence of that record that the
    edit makes false, and tell the user which records and rules you edited;
  - a rule of an accepted record: replace it whole (**Superseding part of a record**), whether the new rule exempts a
    case from it, settles an unclear case in it, or overrides it, because an accepted record cannot take an inline
    exception or clarification and both checkers and coding agents skip a rule named as replaced under **Related ADRs**.
    Where the new rule decides every case the old one decided, the new rule is the replacement. Otherwise a replacement
    rule states the remaining cases (with an exception pointing at the new rule, or with the settled case stated) and
    goes into the new record where every case it decides follows from that record's title and Decision sentence, or else
    into a record of its own that you propose to the user (**What belongs in an ADR**). Where the replacement goes into
    a record of its own, the new record and that record are accepted together, because until the replacement binds, the
    old rule binds beside the new rule; tell the user so.
- **Layer**: `(<layer>)` names the code the rule constrains, and the checker looks there first, so read the code before
  you tag a rule. For a behavior rule, that is the component whose code produces the result; for a structural rule, it
  is the code the invariant ranges over, build files included. A rule over the whole repository carries the tag of every
  layer. Where the check runs belongs under **Confirmation**. Use the names of the repository's reading guide. Where the
  code does not exist yet, name the component that will hold it.
- **Numbers freeze**: number rules in reading order, and renumber them freely on the draft's own branch until the
  record merges or one of its rule numbers is cited where this branch cannot update it: in an issue, another pull
  request, a commit other than one editing the draft itself, or code, documentation, or a record outside the branch.
  After either, never renumber or reuse a number. A rule added before the record is accepted and merged takes the next
  free number, under whichever topic it belongs to, and a removed rule leaves a gap.
- **Searchable citations**: an agent that changes or checks a rule finds what depends on it by searching for the rule's
  address, so a citation of a numbered element of a record, such as a rule, a premise, a goal, an alternative, or an
  open point, holds its whole address on one line:
  - The address is the record and the number, `ADR-0091 R7`, or `owner/repo ADR-NNNN Rn` for a record in another
    repository. Spell the record as the reading guide of its repository does or, without one, as most citations among
    that repository's records do; where there are none, as `ADR-` and the number in its filename: a search for
    `ADR-0091 R7` does not find `ADR-91 R7`. The number alone, `R7`, is enough only inside the record that defines it,
    and not under its **Related ADRs**, where an entry is about two records: "ADR-0104 R3 replaces ADR-0091 R7".
  - Each element of a series gets its own address: `ADR-0091 R7, ADR-0091 R8, and ADR-0091 R9`, and `R7, R8, and R9`
    inside the record. Neither a range, `R7 to R9`, nor a record named once for several numbers, `ADR-0091 R7, R8`,
    contains the addresses that a search looks for. In a series that mixes records, a rule of the record itself gets its
    address too. Where the text is about a whole record, cite the record alone.
  - Only a space stands between the record and the number: where the citation is a link, its text is the whole address,
    `[ADR-0091 R7](<path>)`, and a line of wrapped text breaks before the address, not inside it.

  The same form holds for a citation in any other text you write: a code comment, a description, a report, and your
  message to the user, even about the record you have just written. A range of anything but the elements of a record,
  such as ports 8000 to 8100, stays a range.
- **One home**: a requirement is stated once, in one rule. Everywhere else, cite it by number (by section and a short
  quote where the record has no numbers). In any section, do not state what a rule of another record decides, cited or
  not, whether the sentence cites one rule, combines several, or cites none, except to describe an earlier decision that
  this record replaces or reverses. Name what a cited rule is about instead: "the rounding mode of ADR-0031 R4", not
  "ADR-0031 R4 rounds half to even". A restatement drifts. **One home** limits copying another record's answer, not the
  reach of a rule of this record: a general rule of this record may still cover a case that another record settles the
  same way. In the rule's own record, the title and **Decision** summarize the decision without rule numbers, and any
  other section outside **Rules** and **Context** may say what a rule decides, with its number, as **Negative**, **Open
  points**, and **Confirmation** do. A table that summarizes rules holds rule numbers. A
  property that holds for every component of its kind, such as the license header of every source file or the prefix of
  every metric name, is not a decision about one feature. Its home is a record about that property, the repository's
  agent rules, or code with a test, and a record about a feature neither restates it nor prescribes how its own case
  meets it. Sort a departure from such a property as **What belongs in an ADR** says. Where the property has no home
  yet, tell the user instead of giving it one in the feature's record.
- **Cite only what the reader needs**: in any section, a citation earns its place where the reader needs to open the
  source to check a case, weigh a reason, goal, or cost, or act on a follow-up. Leave out a citation that only shows the
  writer knows the neighboring records: a "see also", a rule that shares a word or a subject with this one, a rule the
  change must merely not break, or a reminder that a rule still applies. A rule in force applies to every change whether
  or not it is cited. Where a rule reads unclearly without a citation, rewrite the citing rule rather than adding a
  citation. For links and background ADRs the user supplied, follow **Drafting from the user's input**.
- **Every requirement is a rule**: nothing outside **Rules** may add a requirement that a change can fail,
  **Confirmation** and **Implementation notes** included. Where such a section refers to a requirement, it cites the
  rule that states it (**One home**), not the record.
- **A rule pays for itself**: every rule costs code, a test, and a check of every change against it. For an improbable
  input or misconfiguration, write a rule, including one that asks for a diagnostic, only where the failure would
  otherwise go unnoticed or open a security hole: "an import that meets two rows with one key stops and names the key"
  stays, and a warning for a chessboard theme that gives both colors of the squares one value is one to leave out.
  Apply **What belongs in an ADR** where the input asks for such a rule or a rewritten record already states it. Where
  you cannot tell how likely the case is, write the rule and an open point that asks whether it is worth its cost.
- **No position words**: "the addresses above" and "the check below" stop working when the text moves. Cite the rule.
- **No pointer rules**: a rule that only repeats a requirement of another rule, only says that another rule applies, or
  only asks for a test of another rule of the record adds a number and no requirement. Leave it out: a check of that
  rule joins **Confirmation** when it lands, and where an approver needs a link to another rule, give it in the
  Justification. How the system is tested, such as with no network access from any test or which kind of test every
  endpoint has, is a decision.

Reasons belong in the Justification. Keep a reason inside a rule only where it limits how the rule reads.

## Confirmation and implementation notes

**Confirmation** names, for each rule, the test, lint rule, or build check that shows the rule holds. Prefer a check a
machine runs, and name it so that a reader can find it: the test, the linter rule, or the build task. The cases that a
passing machine check covers need no judgment from the checker (**Checking a change**, step 3). A record usually comes
before its code, so the section starts with the checks that exist and gains entries as checks land; an accepted record
takes those additions (**Immutability**). A rule with no check yet has no entry. A machine-readable artifact that the
record governs, such as a JSON Schema, need not encode every rule: its validation confirms the rules it encodes, and for
a rule it leaves out, name the separate check where one exists. For a premise under **Premises**, **Confirmation** names
a check against the real external system, dependency, or target runtime for the version, configuration, or environment
the decision relies on, and says which external behavior it checks so that an agent reading **Confirmation** without
**Context** knows what the check covers. A test against a fake or mock confirms how code handles a simulated input under
a rule, never the premise itself; as with rules, leave a premise out of **Confirmation** until a real check exists.

**Implementation notes** gives the agent that writes the code the recommended way to meet the rules, an example, and
the migration of existing code. It opens with "Adds no requirement.", and a checker ignores it. A sentence there that a
change could fail belongs in **Rules**. A note stays true after the first change under the record lands: it recommends
an approach, such as expand, backfill, then contract for a renamed column, and describes a migration by what changes,
not by the functions, files, or lines that one change edits. Those belong in that change's description.

## Prose outside Rules

Unless another rule of this skill asks for it, keep a sentence in **Context**, **Justification**, **Alternatives
considered**, **Positive**, or **Negative** only where removing it would leave an approver unable to weigh the decision,
a maintainer likely to reopen a settled question or undo a choice for lack of its reason, or a checker likely to report
an accepted cost as a defect. State each fact, reason, or cost once, in the section that owns it: forces, constraints,
and evidence in **Context**; guiding outcomes in **Goals**; external behaviors that rules depend on under **Premises**;
why the chosen option won in **Justification**; the objection to a competing option in **Alternatives considered**; and
accepted effects in **Consequences**. Link to external documentation instead of summarizing it, and leave out draft or
commit history that no reader needs to understand the decision. A rule whose reason already follows from the rules,
**Context**, or **Alternatives considered** needs no sentence of its own.

## Justification and alternatives

In **Justification** and **Alternatives considered**, cite a goal by number where it helps explain why one option serves
it better or what the choice trades away, and cite rules by number where a reason explains them. A shared reason covers
several rules at once, and a record with no rules explains the Decision. Keep requirements in **Rules** (**Every
requirement is a rule**).

Include under **Alternatives considered** only competing options the sources show were weighed, or earlier answers this
record reverses; if no alternative appears in the sources and one looks important, ask the user in the conversation
instead of inventing one. Write each rejected alternative so that a reader recognizes it in the work or system the
decision governs: "Find a key by `kid` alone", not "a simpler lookup". Where the record forbids the alternative, name
the rule that rejects it, and make sure the text of that rule excludes it. The verdict on code that implements the
alternative then lands on that rule, and a change that defers the rule defers the alternative too. An alternative with
no such rule only explains the choice, so write it without a rule number. Where the record reverses an earlier answer,
say so in that alternative.

Where the code and tests leave the reason for a choice unclear, look for it in the supplied notes, earlier records,
and change history. If the implementation changed but the requirement stayed the same, explain what prompted the
change where those sources establish it.

Where an implementation error could explain why a rejected alternative failed, determine from the evidence whether
correcting it would have made the approach acceptable. State in the record any objection that survives the
correction and the evidence for it, such as a trial with the error corrected. The error is evidence about the
alternative, not a **Defect**, which concerns code that departs from a requirement today. A replacement alone
establishes no prohibition.

Where a concrete case explains a rejection, give the smallest setup a reader can reproduce, the result, and why it
matters. Distinguish observed results from predictions and documented reasons from your own inferences.

## Consequences

**Positive** and **Negative** list only consequences a reader would not infer from the decision itself: "we chose
PostgreSQL, so we have somewhere to store data" belongs in neither. Within that limit, Negative carries each cost that
counts against the decision (breaking or upgrade impacts, costs a checker could report as defects, and trade-offs or
risks that matter to accepting or revisiting it), stated once rather than once per case that triggers it. Explain what
the cost buys and, where the evidence shows it, why the team accepted it.
Distinguish a measured cost from an agreed limit. Where the evidence supports revisiting the choice under different
assumptions, say what would prompt review. Where the sources record a review condition, state it. Otherwise label
the condition as your proposal, and say nothing about agreement the sources do not record.

- **Negative** keeps a checker from reporting an accepted cost as a defect. Where the decision changes an answer that
  existing callers get, name the case and cite the rule that changes it (or name the **Decision** where the record has
  no rules); any test that confirms the behavior belongs in **Confirmation** once it exists. Where it changes a
  default, a required setting, or what the system trusts, a rule states what an existing installation gets on upgrade,
  and Negative cites it.

- **Follow-ups** carries work outside the code the record governs that this change cannot do, such as the line an
  accepted record gains under **Related ADRs** once this one is accepted, or the exception or replacement that a rule in
  another repository needs (**Precedence**). Name the work and its target. A follow-up never holds a requirement or
  delivery state (**Delivery stays out of the record**).

## Open points

An open point is a question the record does not settle yet. It names who decides, the answers under consideration, and
which rules it affects. An open point for an unverified premise (**Guarantee of a dependency**) names the premise, who
verifies it, and what evidence resolves it; it changes no verdict. A checker gives `Cannot tell` to a case whose outcome
depends on which answer is chosen, and any other open point that lists no answers gives `Cannot tell` to every case of
the rules it affects. A non-empty list blocks `Accepted`; a declined proposal may merge as `Rejected` with its
unresolved points left as they are.

Where the user's input leaves a value open that a rule needs, such as a count, a timeout, an error name, or a setting,
write a visible placeholder in the rule, such as `<batch size>`, and an open point that asks for it; never invent the
value. Where the record has an **Owner** or a **Participants and approvers** heading (**Location and metadata**) and
the input names no one for it, ask for that person in the conversation rather than in an open point. Where the input
leaves a question thin otherwise, make a reasonable assumption, write the rule as if it held, and add an open point
that names the assumption. Do not write `Assumption:` inside a rule. A question about a defect gets neither the rule
nor the open point: propose its issue (**What belongs in an ADR**).

## Delivery stays out of the record

A record states what the code must do, not when it arrives. No section of it tracks delivery, such as which open change
brings, moves, or removes a rule. Delivery state goes stale, and an accepted record takes only the edits that
**Immutability** lists. So in a repository whose guide asks for the trailers (**The reading guide**), a change to code
that a binding record governs declares delivery itself. Two trailers at the end of its commit message and of its pull
request description name the rules it brings and, under `Defers`, the change that will bring each rule it leaves out:

```text
Implements: ADR-0092 R6; ADR-0092 R8; ADR-0091 R54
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
or in a section of the `README.md` already there. Unless the team opts out of the trailers, the guide commits the team
to a process: every change to code under the paths it maps ends its commit message and its pull request description
with the trailers. Before you add a guide, ask the user, and name that commitment in the question, unless the user's
request already agrees to it. A team may adopt the guide without the trailers: the guide then says so and leaves out
the trailer item, and the paragraph in the agent instructions does not mention them. Without a guide, records still
carry numbered rules, and no change owes the trailers (**Checking a change** says how such a repository is checked).

The guide holds the following, and no copy of this skill's procedure:

- the layers, each named by its role and mapped to the paths of its code, and the paths that belong to no layer, such
  as `docs/adr/`. A path belongs to no layer only while no rule constrains it: a file that a rule constrains, such as
  `go.mod` under a rule about dependencies or a workflow under a rule about releases, belongs to a layer. A test
  beside its code belongs to the layer of that code, and a separate test directory belongs to the layer it tests or to
  no layer. A change that adds a file that neither the layers nor that list cover extends one of them;
- which statuses bind a change, following **Which rules bind** in **Checking a change**: by default `Accepted` records
  bind and `Proposed`, `Rejected`, and retired records do not; where the repository chooses to make `Proposed` records
  bind as well, write out in the guide that a `Proposed` rule replacing or altering a binding accepted rule (as **Which
  rules bind** states) does not bind until accepted, because the agent that writes code reads the guide and not this
  skill;
- what the agent that writes code reads in the records that govern it (**Related ADRs**, **Terms**, **Rules**,
  **Confirmation**, and **Implementation notes**), that a rule whose own record names it as replaced under **Related
  ADRs** does not apply and the replacing rule governs instead, and that anything no rule states is its choice;
- the citation form of **Searchable citations** for a rule or another numbered element, in code comments, documentation,
  and descriptions. Write it out, because the agent that writes code reads the guide and not this skill: an example
  address that spells the record as this repository does, an example of several rules, each with its own address and no
  range, and that an address stays on one line. The form for a record of another repository goes in only where such a
  record governs the code;
- the two trailers (**Delivery stays out of the record**), written out with an example
  (`Implements: ADR-0092 R6; ADR-0091 R54` and `Defers: ADR-0091 R38 to #208`) and all of their conditions from
  **Delivery stays out of the record**, because the agent that writes code may not load this skill or
  `change-description-authoring`;
- a link to **Checking a change** in this skill: to a copy that `apm install` deploys into the repository, such as
  `.agents/skills/adr-authoring/SKILL.md`, or, where the repository does not commit deployed files, to the skill on
  GitHub at the version the repository pins.

The guide reaches the agent that writes code only through a file it reads. When you add the guide, add a short
paragraph to the repository's agent instructions: to `AGENTS.md` where it is written by hand, or, where `apm compile`
renders `AGENTS.md`, to an instructions file in the repository's own `.apm/instructions/`; then run `apm compile` and
commit the files it renders. The paragraph says that the records govern code under the paths the guide maps, that the
guide is read before that code changes, and that the commit message and the pull request description end with the
trailers. It names the guide and does not copy its map. When writing or updating a record or guide, if an existing
guide lacks anything this section requires (such as **Related ADRs** in the coding agent's reading list, the citation
form, the trailer examples and conditions, or the accepted-rule exception when `Proposed` records bind), propose
updating the guide in the same change; where the guide neither asks for the trailers nor says that the team goes
without them, ask before adding them, and name that commitment in the question.

## Checking a change

**Which rules bind**:

- A rule of an `Accepted` record binds a change unless its own record names it as replaced under **Related ADRs**.
- `Rejected` and retired records bind nothing.
- By default, `Proposed` records bind nothing. Where the repository's reading guide makes `Proposed` records bind, a
  rule of a `Proposed` record binds unless it replaces an accepted rule (in whole or in part) or exempts a case from,
  settles an unclear case in, or conflicts with a binding accepted rule (**Precedence**) that does not already carry an
  exception pointing at the `Proposed` rule. Until the replacement record is accepted, the accepted rule governs in
  full.
- An exception pointing at another rule holds only while that target rule binds (**Precedence**).

1. Read the two trailers in the pull request description. They are claims: `Implements` makes a rule touched, and
   `Defers` can make an untouched rule `Deferred`, but neither shows that the code meets a rule. An entry that names a
   `Proposed` rule that binds nothing (**Which rules bind**) counts for no verdict and is not an error, because code
   often lands before its record is accepted; an entry that names a binding rule counts like any other. Any other entry
   that names no binding rule counts for nothing in the steps that follow, and so does a `Defers` target that is not an
   existing issue or pull request; the report lists each as a trailer error.
2. Walk every binding rule (**Which rules bind**) that sits in a layer the change touches, every other binding rule
   that the change touches, named or not, and every binding rule that the change names under `Defers`. A change touches
   a layer when it adds, changes, or removes a file that the guide maps to that layer. A changed file that the guide
   neither maps to a layer nor lists as belonging to none is a guide error, and the report lists it. A binding record
   without numbered rules is not walked, and the report lists it as unchecked. A missing line of code shows in no diff,
   so this walk finds the rule a change forgot.
3. Give each rule one verdict, and group the rows by root cause, because one defect can break several rules. Report
   `Not touched` rules as a count. Where the machine check that a rule's **Confirmation** names ran on the change and
   passed, and the change leaves that check and its configuration as they were, the cases the check covers meet the
   rule without further judgment, and the report names the check. The other cases of the rule are judged as usual, and
   so is every case where the checker cannot see the result. Where two binding rules conflict on a judged case so that
   no outcome can satisfy both, a change that fails both rules gets `Violates` on both; a change that meets one of them
   gets `Cannot tell` on both rules for that case, and the report names the contradiction.
4. Read each `Proposed` rule that binds nothing (**Which rules bind**), where the rule sits in a layer the change
   touches or the trailers name it, as if it bound the change, and read each `Proposed` rule that an exception in it
   points at as if it bound too, to decide that exception alone. For each such rule that the change would fail under
   every reading and every answer an open point lists, the report adds the line `would violate ADR-NNNN Rn`, and gives
   the rule no verdict.

| Verdict | Meaning |
| --- | --- |
| Conforms | The change touches the rule, and in the case it meets the rule under every reading and every answer an open point lists (unless a conflict with another binding rule gives `Cannot tell` in step 3). |
| Violates | The change touches the rule, and in the case it fails the rule under every reading and every answer an open point lists (unless a conflict with another binding rule gives `Cannot tell` in step 3). |
| Deferred | The change names the rule under `Defers` and does not touch it, and the rule is unmet under at least one reading or its outcome depends on an open point. |
| Not touched | The change does not touch the rule, and the rule is not `Deferred`. |
| Cannot tell | The change touches the rule, and in the case it meets the rule under one reading or answer and fails it under another, the repository does not show the outcome, or the change meets one of two conflicting binding rules as step 3 describes. |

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

In a repository without a guide, **Which rules bind** still applies with its default (only `Accepted` records bind,
skipping rules named as replaced under **Related ADRs**), the trailers count for nothing, and no file is a guide error:
step 2 walks only the binding rules the change touches, step 4 walks only the non-binding `Proposed` rules the change
touches, and no rule is `Deferred`.

## Rewriting an existing record

A `Proposed` record is rewritten in place. An accepted record is final once it merges, so its rewrite is a new
`Proposed` record that supersedes the old one on acceptance, and the old record governs every change until then
(**Which rules bind**). Before rewriting accepted records, tell the user how many new records that makes, and ask
whether to proceed.

Whenever a change edits, drops, replaces, or (where **Numbers freeze** allows) renumbers a rule or a premise, search
the repository's records that are neither retired nor `Rejected` by both the element's address and its subject or
outcome to find records that cite or restate it, and search code comments and documentation for the element's address.
Update affected `Proposed` records on the branch in the same change; update a citation in code or documentation in the
change that makes it wrong (for a rule of an accepted record, that is the change that accepts its replacement). For
accepted records or records outside the branch, tell the user which records need an editorial repair or a superseding
record, and apply **Precedence** where a binding conflict remains.

A rewrite must keep every decision, and a lost fact leaves no trace in the new text. List the facts of the old record
first, then mark each as present, restated, moved, or absent, and read the new text for what it adds. Ask the user once
who does this check: a reader who did not write the new text, such as a fresh subagent or a colleague. Without an
answer, do it yourself and say so. Keep the fact list in the conversation, not in the repository. Number the rules only
after the old text is settled. A sentence with two readings becomes an open point, not a choice, and the reading is
settled against the source of the decision, not against the code that happens to exist.

## Drafting from the user's input

Turn the user's notes, meeting summary, or free-text description into the template above. Write plain, simple technical
prose in the language of the repository's records, or in English where there are none. Preserve each link and
background ADR the user supplied: a background ADR, supplied by link or by number, goes under **Related ADRs** as the
link alone, a link that supports a fact or comparison attaches to it, and any link that the record does not use (or
that **Defect** or **Delivery stays out of the record** excludes) goes into your message to the user. Write a link to
a file of the repository, the user's or yours, as a relative link, so that it shows the file as merged: a link to the
branch stops resolving once the branch is deleted, and a link to a commit of the branch shows the file as it was before
review. A file the change deletes is linked by a commit of the default branch. Default the status to `Proposed`. Where
the user states that the decision is accepted and the record has no open point, set `Accepted`; where it has one, keep
`Proposed` and tell the user which open points block acceptance.

Where the input asks a question about a defect, or you would ask one, follow **What belongs in an ADR**.

Before you publish a record, read each rule as a checker would, against **What belongs in an ADR**, **Form**, **One
number, one check**, **Precedence**, **One home**, **No pointer rules**, **Cite only what the reader needs**, **Every
requirement is a rule**, and **A rule pays for itself**, across the whole set of related records. Then read each goal
and every sentence outside **Rules** against **One home** and **Cite only what the reader needs**, and every sentence in
**Context**, **Justification**, **Alternatives considered**, **Positive**, and **Negative** against **Prose outside
Rules**. Read every citation in the record and in your message to the user against **Searchable citations**. Two checks
have no rule of their own:

1. Test each defined word on its least convenient member.
2. Read each cited rule and premise, and confirm that it says what the citation claims.
