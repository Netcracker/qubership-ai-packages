## Request 1

### File: docs/adr/0001-d2-for-diagrams.md

````markdown
# Write diagrams in D2 and render them in `make docs`

## Status

Proposed

## Context

Until now, a writer has drawn a wiring diagram in a desktop editor, exported a PNG, and committed only the PNG. The
drawing itself stays on the writer's laptop, so nobody else can edit it. In the last audit, 14 of 60 diagrams showed an
older crane than the text beside them, and nobody could correct them.

Crane operators read the manuals as PDF files in the cab, where there is no network. `make docs` builds the website and
one PDF file per manual, and the CI job `docs` runs it on every pull request. `tools/pdf-export` turns the built pages
into the PDF files and runs no JavaScript.

### Goals

- **G1**. A crane operator can see every diagram of a manual without a network connection.
- **G2**. Any writer can correct a diagram together with the text it belongs to.

## Decision

We will write every diagram as a D2 source file next to the page that shows it. `make docs` will render that file for
both the website and the PDF.

### Terms

- **diagram**: a drawing on a manual page that consists of labeled shapes and the lines that connect them, such as a
  wiring diagram. A photo is not a diagram.

### Rules

#### Diagram files

- **R1** (`manual`). The source of each diagram is a `.d2` file in the directory of a page that shows the diagram.
- **R2** (`manual`). No rendered or exported picture of a diagram is committed to the repository, whatever its format.

#### Rendering

- **R3** (`docs build`, `pdf-export`). `make docs` renders the `.d2` file of each diagram to SVG, and both the website
  and the PDF file of the manual show that SVG wherever a page shows the diagram.

### Implementation notes

Adds no requirement. To migrate a diagram that exists only as a PNG, write its `.d2` file, show the diagram from that
file on the page, and delete the PNG in the same pull request. Check the new diagram against the text of the page,
because the PNG may show an older crane.

`d2 in.d2 out.svg` renders one file. The [D2 command reference](https://d2lang.com/tour/man) lists the options.

### Justification

With the source in the repository, any writer can edit a diagram in the same pull request as the text (R1, G2). A
committed picture could differ from its source, so the build produces the only picture (R2, R3). Rendering to SVG during
the build puts the diagram into the PDF without running JavaScript (R3, G1).

### Alternatives considered

- **A1. Commit a PNG exported from a desktop editor.** This was the practice until now. R1 and R2 reject it: without the
  source, nobody but the author can correct the diagram (G2).
- **A2. Put Mermaid source on the page and draw the diagram in the reader's browser.** R3 rejects it. When we tried it,
  the PDF showed the source text of the diagrams instead of the drawings (G1), because `tools/pdf-export` runs no
  JavaScript.

## Consequences

Negative:

- The `docs` job takes 8 s longer on every pull request: 49 s instead of 41 s, measured on the 60 existing diagrams. We
  accept this because a diagram then changes in the same pull request as the text it belongs to (G2).

## Open points

- **O1.** Do the rules also cover drawings that are not made of connected shapes, such as a dimension drawing of a
  crane? The record assumes that they do not. The alternative is to include every drawing except photos. @manuals-lead
  decides. Affects R1, R2, and R3.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-d2-for-diagrams.md`, the first record in the repository. Its status is `Proposed` until @manuals-lead accepts it and the open point is settled.

**Questions**

1. For @manuals-lead: do the rules cover only diagrams made of connected shapes, such as wiring diagrams, or also other drawings, such as dimension drawings? Your notes don't define "diagram", so I assumed the first. This is ADR-0001 O1.
2. Did you also consider rendering Mermaid to SVG during the build? The notes only reject drawing it in the browser, and the ADR says no more than that. If you did, send me the reason and I'll add it, because an approver may ask.

**What I left out**

- **D2 options:** the ADR keeps the basic command and links to the full list. The rest can stay in the wiki.
- **The drafts in PR #412:** the history of the rule numbers doesn't help a reader. Numbering starts at R1, so the numbers don't match those drafts.
- **"We now have a tool that renders diagrams":** this only repeats the decision. The actual gain, changing a diagram together with its text, is in the ADR.
- **An owner field:** the repository has no convention for one, so @manuals-lead appears only as the person who decides the open point.

I know of no automated check for these rules, so the ADR has no Confirmation section. You can add one when a check exists, even after the record is accepted.

## Request 2

### File: docs/adr/0001-weekly-duty-in-manuals-help.md

````markdown
# Put one writer on duty in `#manuals-help` for a whole week

## Status

Accepted

### Date

2026-12-01

## Context

Service engineers have had no chat channel for questions about the manuals. A question about a crane often takes several
days of back and forth, with photos from the site.

## Decision

We will open the chat channel `#manuals-help` on January 11, 2027, where service engineers can ask about any manual. One
writer will be on duty there for a whole week, Monday to Friday, and then the next writer in alphabetical order takes
over.

The writer on duty plans half as many pages for that week. The team's calendar shows who is on duty when; the schedule is
not kept in the repository.

### Justification

Because a question often takes several days, a whole week on duty usually lets one writer see it through from start to
end.

### Alternatives considered

- **A1. Change the writer on duty every day.** A question that takes several days would pass from one writer to the
  next.

## Consequences

Negative:

- Every week, one writer plans only half the usual number of pages. In return, that writer has time for the questions in
  the channel.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-weekly-duty-in-manuals-help.md`, the first record in the repository. Its status is `Accepted`, dated 2026-12-01, because the whole team signed it off and nothing is open.

Please check two things before you merge, because an accepted ADR is not rewritten afterwards:

- **Is the alternative right?** Your notes name none. I derived "change the writer on duty every day" from your reason for a whole week. If the team weighed something else, tell me and I'll replace it.
- **Is the year right?** The notes say "January 11", and I wrote January 11, 2027, the first one after the sign-off. It is a Monday, so it fits the start of a duty week.

The ADR has no numbered rules. The decision is about how the team works and leaves nothing in the repository that a reviewer could check a change against.
