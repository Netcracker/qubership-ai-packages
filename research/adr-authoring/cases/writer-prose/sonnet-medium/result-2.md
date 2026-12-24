## Request 1

### File: docs/adr/0001-draw-diagrams-in-d2.md

````markdown
# Draw diagrams in D2 and render them to SVG in `make docs`

## Status

Proposed

## Context

A writer draws a wiring diagram in a desktop editor, exports a PNG, and commits the PNG. The drawing itself stays on the
writer's laptop. In the last audit, 14 of 60 diagrams showed an older crane than the text beside them, and nobody could
edit them.

Crane operators read the PDF files in the cab, where there is no network. `make docs` builds the website and one PDF
file per manual, and the CI job `docs` runs it on every pull request. `tools/pdf-export`, which turns the built pages
into the PDF files, runs no JavaScript.

### Goals

- **G1**. An operator sees every diagram in the PDF file, without a network.
- **G2**. A diagram changes in the same pull request as the text it belongs to.

## Decision

We will write the source of each diagram in D2 and have `make docs` render it to SVG for both the website and the PDF
files.

### Rules

#### Sources

- **R1** (`manual`). The source of each diagram is a `.d2` file next to the page that shows the diagram.
- **R2** (`manual`). No exported picture of a diagram is committed.

#### Build

- **R3** (`docs build`). `make docs` renders each `.d2` file to SVG, and both the website and the PDF files show the
  diagram as that SVG.

### Implementation notes

Adds no requirement. `d2 in.d2 out.svg` renders one file. The [D2 manual](https://d2lang.com/tour/man) lists the
options.

To migrate an existing diagram, redraw it as a `.d2` file that matches the crane the text describes, and delete the PNG.

### Justification

An SVG rendered during the build needs no JavaScript in `tools/pdf-export` (G1, R3). A committed source next to the page
lets whoever changes the text change the diagram too (G2, R1).

### Alternatives considered

- **A1. Commit a PNG exported from a desktop editor.** This is the practice that this record reverses. The source stays
  on one laptop, so others cannot update the diagram with the text (G2). Rejected by R1 and R2.
- **A2. Mermaid diagrams drawn in the reader's browser.** In the PDF files, the diagrams came out as source text (G1).
  Rejected by R1.

## Consequences

Negative:

- The `docs` job takes 49 s instead of 41 s, measured with the 60 existing diagrams. We accept 8 s more on every pull
  request so that a diagram can change together with its text (G2).
````

### Message to the user

The record is `Proposed`. When @manuals-lead accepts it, set the status to `Accepted` and add a `### Date` heading with that date under the status.

**One question:** did you also weigh rendering Mermaid to SVG during `make docs`, for example with `mermaid-cli`? Your notes only cover Mermaid drawn in the browser, so the record rejects it on that evidence alone. A reader could reopen the choice on this point. If you did weigh it, send me the reason it lost.

**Left out of the record:**
- the D2 command options (the record links the manual instead)
- the draft history from PR #412
- "we now have a tool that renders diagrams", which already follows from the decision

**Worth knowing:**
- Any PNG diagram still committed fails ADR-0001 R1 and ADR-0001 R2 until it is redrawn.
- Your notes name no check for ADR-0001 R1, ADR-0001 R2, or ADR-0001 R3, so the record has no Confirmation section.

## Request 2

### File: docs/adr/0001-put-one-writer-on-weekly-duty-in-manuals-help.md

````markdown
# Put one writer on duty in `#manuals-help` for a week at a time

## Status

Accepted

### Date

2026-12-01

## Context

Service engineers have had no chat channel for questions about the manuals. A question about a crane often takes several
days of back and forth, with photos from the site.

## Decision

We will open the chat channel `#manuals-help` on 2027-01-11 for service engineers' questions about any manual. One writer
at a time is on duty there from Monday to Friday, plans half as many pages for that week, and hands over to the next
writer in alphabetical order, as scheduled in the team's calendar.

### Justification

With a whole week on duty, one writer can usually see a question through from start to end.

## Consequences

Negative:

- The team plans fewer pages every week, in exchange for a writer who has time to answer questions.
````

### Message to the user

I marked the record `Accepted`, dated 2026-12-01, the day the team signed it off.

It has no Rules section because the decision leaves nothing in the repository to check a change against. The duty schedule stays in the team's calendar, as your notes say.
