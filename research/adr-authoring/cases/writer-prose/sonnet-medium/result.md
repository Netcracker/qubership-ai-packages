## Request 1

### File: docs/adr/0001-write-diagrams-in-d2.md

````markdown
# Write diagrams in D2 and render them to SVG in `make docs`

## Status

Proposed

## Context

The pages of the manuals are Markdown files under `manual/`. `make docs` builds the website and one PDF file per manual,
and the CI job `docs` runs it on every pull request. `tools/pdf-export` turns the built pages into the PDF files and runs
no JavaScript. Crane operators read the PDF in the cab, where there is no network.

A writer draws a wiring diagram in a desktop editor, exports a PNG, and commits the PNG. The drawing stays on the
writer's laptop. In the last audit, 14 of 60 diagrams showed an older crane than the text beside them, and nobody could
edit them.

### Goals

- **G1**. Every diagram is in the PDF, readable without a network.
- **G2**. A diagram changes in the same pull request as the text it belongs to.

### Premises

- **P1** (R3). `tools/pdf-export` draws the whole of an SVG file that D2 produces, labels included, without running
  JavaScript. No source confirms this yet (O1). If it does not hold, or a D2 version changes its SVG output so that it
  no longer holds, a PDF file can lack a diagram or parts of it while the `docs` job passes.

## Decision

We will write diagrams in D2, keep their source next to the pages that show them, and render them to SVG in `make docs`
for both the website and the PDF files.

### Terms

- **diagram**: a drawing of shapes, lines, and labels on a page under `manual/`, such as a wiring diagram. A photo or a
  screenshot is not a diagram.

### Rules

#### Sources

- **R1** (`manual`). The source of each diagram is a `.d2` file in the same directory as the page that shows the diagram.
- **R2** (`manual`). No picture exported or rendered from a diagram, such as a PNG or SVG file, is committed to the
  repository.

#### Build

- **R3** (`docs build`). `make docs` renders each `.d2` file under `manual/` to SVG, and both the website and the PDF
  file show that SVG as the diagram.

### Implementation notes

Adds no requirement. `d2 in.d2 out.svg` renders one file; the [D2 manual](https://d2lang.com/tour/man) lists the options.
To migrate an existing diagram, write its `.d2` file next to the page, check it against the crane that the text
describes, point the page at the diagram, and remove the PNG.

### Justification

The source is in the repository, so any writer can edit a diagram in the pull request that changes its text (R1, G2).
The SVG is rendered during the build, so the PDF does not depend on JavaScript in `tools/pdf-export` or on a network in
the cab (R3, G1).

### Alternatives considered

- **A1. Mermaid, drawn in the reader's browser.** In the PDF, its diagrams came out as source text (G1).
- **A2. Draw in a desktop editor and commit an exported PNG.** This is the practice that this record reverses. The
  drawing stays on one laptop, so others cannot edit it, and diagrams fall behind the text (G2). Rejected by R1 and R2.

## Consequences

Positive:

- A writer can update a diagram that another writer drew.

Negative:

- The `docs` job takes 49 s instead of 41 s, measured on the 60 existing diagrams. We accept 8 s more on every pull
  request so that a diagram changes together with its text (G2).

## Open points

- **O1.** Does `tools/pdf-export` draw D2's SVG output completely (P1, R3)? @manuals-lead decides who verifies it. The
  evidence is a PDF built from the existing diagrams with a named D2 version, with every shape and label compared against
  the SVG.
````

### Message to the user

I drafted the ADR as `Proposed`. It needs @manuals-lead's approval, and `ADR-0001 O1` has to be closed before it can be `Accepted`.

**Please check:**

- **D2 in the PDF:** your notes show that Mermaid failed in the PDF, but not that D2 works there. Has anyone opened a PDF built with D2 and checked the diagrams? If so, send me the D2 version and the result, and I can close `ADR-0001 O1`.
- **Mermaid at build time:** Mermaid can also be rendered to SVG during the build, for example with `mermaid-cli`. The record rejects only browser rendering, which is what your notes describe. Did you also try or weigh build-time rendering? If so, what counted against it?
- **What counts as a diagram:** I excluded photos and screenshots. Correct the definition if screenshots should be covered too.
- **Existing PNG diagrams:** any that are still committed will not meet `ADR-0001 R2` until they are replaced.

**Left out:**

- The list of D2 options. The record links the D2 manual instead.
- The draft history from PR #412, which a reader doesn't need to understand the decision.
- "We now have a tool that renders diagrams", because it repeats the decision. The record states the gain for writers instead.

## Request 2

### File: docs/adr/0001-weekly-writer-duty-in-manuals-help.md

````markdown
# Answer questions in `#manuals-help` with one writer on duty for a week

## Status

Accepted

### Date

2026-12-01

## Context

Service engineers have had no chat channel for asking about the manuals. A question about a crane often takes several
days of back and forth, with photos from the site.

## Decision

From January 11, 2027, we will offer the chat channel `#manuals-help` to service engineers for questions about any
manual, with one writer on duty from Monday to Friday and the next writer in alphabetical order taking over the
following week. The writer on duty plans half as many pages for that week, and the team's calendar shows who is on duty.

### Justification

With a whole week on duty, one writer can usually see a question through from start to end.

## Consequences

Negative:

- The writer on duty plans half as many pages for that week, which leaves time for the questions.
````

### Message to the user

I recorded this as `Accepted`, dated 2026-12-01, since the whole team signed it off and nothing is open.

- **Year:** I read "January 11" as January 11, 2027.
- **No rules:** this is a team process that leaves nothing in the repository to check, so the record has no **Rules** section. A check against decision records would report it as unchecked.
- **No alternatives:** your notes don't mention other options that were weighed, so the record lists none.
