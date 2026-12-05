## Change 1

- **"Where a rule or a reason depends on the guarantee and its source is not a decision record … state the guarantee in **Context** as a fact, with its source. Where its source is a decision record, cite its rule by what it is about instead (**One home**)."**
  - Class: where a dependency guarantee is recorded, by kind of source.
  - Inputs: a base image's README promising a trust-store behavior (Context fact with source). A guarantee that another accepted record's rule already settles (cite by topic).
- **Template Context: "no rule of this record or another is restated (**One home**)."**
  - Class: what Context may hold.
  - Inputs: Context of a record about token verification. Context of a record about image builds.
  - It cites the rule and states no new condition.
- **Numbers freeze: "and a rule of a record in another repository as `owner/repo ADR-NNNN Rn`."**
  - Class: citing a rule across repositories.
  - Inputs: a service repository's rule citing a platform repository's record. An issue citing such a rule.
- **"Every record the text cites appears under **Related ADRs**, except a retired number that Context maps to its replacement …"**
  - Class: completeness of links to cited records.
  - Inputs: a Justification that cites ADR-0091. A Rule that cites another record.
  - The exception comes from **Record numbers** and is the only one.
- **One home, rewritten: stated once, "Everywhere else, cite it by number"; cite another record's rule by what it is about, with the "retry limit" example; the own-record sentence; "holds rule numbers".**
  - Class: how a requirement is cited.
  - Inputs: a Consequence citing a rule of its own record. A Justification citing a rule of another record.
- **Cite only what the reader needs, including "A rule in force applies to every change whether or not it is cited" and "rewrite the citing rule rather than adding a citation".**
  - Class: when a citation earns its place.
  - Inputs: a "see also" line in a Justification. A rule that cites a neighbor only because they share a subject.
  - The four listed kinds are one enumeration, not a chain of exceptions.
- **Every requirement is a rule: "Where such a section refers to a requirement, it cites the rule that states it … not the record."**
  - Class: references from Confirmation or Implementation notes.
  - Inputs: a Confirmation entry. An Implementation note that points at a limit.
- **No pointer rules: "or only repeats a requirement of another rule … Leave it out; where an approver needs the link, give it in the Justification."**
  - Class: rules that add a number and no requirement.
  - Inputs: an R5 that repeats R2's timeout. An R6 that says R3 applies.
  - It gives an existing rule a missing boundary.
- **Pre-publication check: the added names, and "Then read every sentence outside **Rules** that cites a rule …"**
  - Class: the reviewer's pass before publishing.
  - Inputs: a record with a Context that cites rules. A record with a Consequences section that cites rules.
  - It names rules and does not restate them.

Verdict: general change

## Change 2

- **"On that fault, count each attempt at its call's own timeout, the default where nothing sets one, and a call with no timeout as never returning."**
  - Class: worst-case wait of a retry or polling mechanism.
  - Inputs: a deployment script that loops on a status command. A test setup that polls an HTTP endpoint.
- **"Count a deadline checked before each attempt as overrun by up to one attempt and one sleep."**
  - Class: bound of a loop whose deadline is tested before the attempt.
  - Inputs: a shell `until` loop that compares the clock. A client retry helper with a monotonic deadline.
- **"The request is a run of that fault on the new mechanism, with its duration and its output."**
  - Class: the evidence a reviewer asks for.
  - Inputs: a replaced build target. A replaced client library.
- **"For a later failure, the request adds a deadline that bounds the whole wait, last attempt included, at the old mechanism's time to fail; for a quieter one, the old output."**
  - Class: the request, by kind of regression.
  - Inputs: a wait that now hangs where the old step failed fast. A replacement that prints less than the old step.
- **Deleted text (the fault examples and the loop formula).** Deletions need no class.

Verdict: general change

## Change 3

Every other added or changed sentence has a class and two inputs, so it is a fix and not a patch. These are the ones I checked:
- the Goal, Ownership, Count, nearest-hit, null-result, grounding, attribution, redaction and version boundaries
- the checklist intro and its items
- the request slots
- case 7
- the §8 ordering

The sentences below do not pass.

- **`references/request-genre.md`, slots intro: "a request that fits in a few paragraphs carries no headings, and each fact appears once, so a setting that does not serve you is stated beside the problem and not again under alternatives."**
  - Rule 7 makes it a patch. It states three rules a second time:
    - The no-headings condition is already in §8 of the skill ("one that fits in a few paragraphs carries no headings").
    - The placement of a setting that fails is already in §3, the negative-result rule.
    - The same placement is already in the Alternatives bullet of the same file.
  - The "each fact appears once" part also repeats §9's "Each section must contain a fact absent from every earlier section".
  - It adds a third copy of each condition, so the next edit will change one copy and leave the others.
- **`references/colleague-message.md`, Goal row: "Holds where you ask how to do something and the step may not be the only way; a red build, a failing test, or a broken service needs none".**
  - Rule 7 makes it a patch. The row used to say "Holds", which pointed at §3. The new boundary in §3 ("A crash, a red build, a typo, or a broken page is its own goal") already applies to colleague messages through that pointer.
  - The row restates the condition instead of citing it.
- **`references/colleague-message.md`, Reproducer row: "The versions of your tools only where the failure could depend on them".**
  - Rule 7 makes it a patch. It restates the boundary that §6 now gives the version rule ("whose behavior the symptom could depend on"), where the row could cite §6.

Verdict: contains patches
