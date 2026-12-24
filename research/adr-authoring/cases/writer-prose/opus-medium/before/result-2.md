## Request 1

### File: docs/adr/0001-d2-for-diagrams.md

````markdown
# Keep each diagram as a D2 file next to its page and render it in `make docs`

## Status

Proposed

## Context

A writer draws a wiring diagram in a desktop editor, exports a PNG, and commits the PNG. The drawing itself stays on the
writer's laptop. In the last audit, 14 of 60 diagrams showed an older crane than the text beside them, and nobody could
edit them.

Crane operators read the PDF in the cab, where there is no network. `make docs` builds the website and one PDF file per
manual, and `tools/pdf-export` turns the built pages into the PDF files. It runs no JavaScript.

### Goals

- **G1**. A crane operator sees every diagram in the PDF, without a network.
- **G2**. A writer can edit any diagram in the pull request that changes the text it belongs to.

## Decision

We will keep the source of each diagram in the repository as a D2 file next to the page that shows it. `make docs` will
render that file for both the website and the PDF.

### Terms

- **diagram**: a drawing in a manual that shows parts and the connections between them, such as a wiring diagram. A photo
  or a screenshot is not a diagram.

### Rules

#### Files in the repository

- **R1** (`manual`). The source of each diagram is a `.d2` file in the same directory as a page that shows the diagram.
- **R2** (`manual`, `docs-build`, `pdf-export`). The repository contains no exported picture of a diagram, whether PNG,
  SVG, or another format.

#### Rendering

- **R3** (`docs-build`, `pdf-export`). `make docs` renders each `.d2` file to an SVG, and both the website and the PDF
  show the diagram from that SVG.

### Implementation notes

Adds no requirement. To move an existing diagram to D2, add its `.d2` file, show the rendered SVG on the page, and delete
the PNG in the same pull request. Compare the diagram with the text beside it at that point, because the audit found
diagrams of older cranes. The [D2 manual](https://d2lang.com/tour/man) lists the command-line options.

### Justification

With the source next to the page, any writer can change a diagram together with its text (R1, G2). A committed export
could fall behind its source, as the PNG files fell behind the text (R2). Rendering during the build puts a finished
picture into the PDF, so the PDF needs neither JavaScript nor a network to show it (R3, G1).

### Alternatives considered

- **A1. Write diagrams in Mermaid and let the reader's browser draw them.** Rejected by R1 and R3. When we tried it, the
  diagrams came out as source text in the PDF, so an operator in the cab would not see them (G1).
- **A2. Keep drawing in a desktop editor and committing the exported PNG.** Rejected by R1 and R2. The drawing stays on
  one writer's laptop, so other writers cannot correct a diagram when the text changes (G2).

## Consequences

Negative:

- The CI job `docs` takes 49 s instead of 41 s, measured on the 60 existing diagrams. We accept 8 s more on every pull
  request because a diagram then changes in the same pull request as the text it belongs to (G2).

## Open points

- **O1.** Which drawings does this record cover? The definition of "diagram" assumes every drawing of parts and their
  connections. The other answer is wiring diagrams alone. @manuals-lead decides. Affects R1 and R2.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-d2-for-diagrams.md`, the first record in the repository. Its status is `Proposed` until @manuals-lead accepts it and the open point is settled.

**Question for @manuals-lead (ADR-0001 O1):** does the decision cover every drawing of parts and their connections, or only wiring diagrams? Your notes describe only wiring diagrams. I assumed the wider reading and excluded photos and screenshots.

I left these notes out of the record:

- **How to use D2:** the options describe the tool, not your decision. The record links to the D2 manual, and the wiki can keep the instructions.
- **The drafts in PR #412:** a later reader needs the rules, not their old numbers. The rules are now numbered from R1, and the one about the `.d2` files is ADR-0001 R1.
- **"We now have a tool that renders diagrams":** this follows from the decision itself.

The record names no automated check for its rules, because your notes mention none. For now, a reviewer has to catch a committed PNG of a diagram.

## Request 2

### File: docs/adr/0001-manuals-help-channel.md

````markdown
# Answer questions about the manuals in `#manuals-help`, with one writer on duty for a whole week

## Status

Accepted

### Date

2026-12-01

## Context

Service engineers have had no chat channel for questions about the manuals. A question about a crane often takes several
days of back and forth, with photos from the site.

## Decision

On 2027-01-11 we will open the chat channel `#manuals-help`, where service engineers can ask about any manual. One writer
will be on duty in the channel for a whole week, Monday to Friday, and then the next writer in the alphabet takes over.

The writer on duty plans half as many pages for that week. The team's calendar shows who is on duty when, and nothing
about it goes into the repository.

### Justification

With a whole week on duty, one writer can usually see a question through from start to end, even when it takes several
days.

### Alternatives considered

None is recorded.

## Consequences

Negative:

- The team plans fewer pages every week, because the writer on duty plans only half the usual number. In return, that
  writer has time for the questions in the channel.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-manuals-help-channel.md`, the first record in the repository. Its status is `Accepted`, dated 2026-12-01, because the whole team signed it off and nothing is open.

Please check two things before you merge, because an accepted record is final after that:

- **Is the opening date 2027-01-11?** Your notes say January 11 without a year. I took the first one after the sign-off, which is a Monday.
- **Did the team reject any other option, such as a shorter duty?** Your notes name none, so the record says that none is recorded. If there was one, send me the option and the reason, and I'll add it.

The record has no numbered rules. The decision is about how the team works and leaves nothing in the repository that a pull request could be checked against.
