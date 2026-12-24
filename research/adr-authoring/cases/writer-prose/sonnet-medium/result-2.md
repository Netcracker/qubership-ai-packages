## Request 1

### File: docs/adr/0001-d2-for-diagrams.md

````markdown
# Keep each diagram as a D2 file beside its page and render it to SVG in `make docs`

## Status

Proposed

## Context

A writer draws a wiring diagram in a desktop editor, exports a PNG, and commits only the PNG. The drawing stays on the
writer's laptop. In the last audit, 14 of 60 diagrams showed an older crane than the text beside them, and nobody could
edit those 14.

Crane operators read the PDF manuals in the cab, where there is no network. `tools/pdf-export` turns the built pages into
those PDF files and runs no JavaScript.

### Goals

- **G1**. A diagram can be edited in the repository and changes in the same pull request as the text it belongs to.
- **G2**. Crane operators see every diagram in the PDF without a network.

### Premises

- **P1** (R4). The SVG that `d2` writes shows every shape and label in a PDF built by `tools/pdf-export`, without
  JavaScript. This is not yet verified (O1). If it does not hold, diagrams are missing or unreadable in the PDF.

## Decision

We will keep the source of each diagram as a [D2](https://d2lang.com/) file next to the page that shows it, and commit no
exported picture of it. `make docs` renders each file to SVG for both the website and the PDF files.

### Terms

- **diagram**: a drawing of parts and the connections between them, such as a wiring diagram. A photo or a screenshot is
  not a diagram.

### Rules

#### Sources

- **R1** (`manual`). The source of each diagram is a `.d2` file in the same directory as the page that shows the diagram.
- **R2** (`manual`). No picture of a diagram is committed, in any image format, SVG included.

#### Build

- **R3** (`build`). `make docs` renders each `.d2` file under `manual/` to SVG.
- **R4** (`build`, `pdf-export`). The website and the PDF files show each diagram as the SVG that `make docs` renders
  from the diagram's `.d2` file.
- **R5** (`build`). `make docs` fails when `d2` cannot render a `.d2` file, and the error names that file.

### Implementation notes

Adds no requirement. `d2 in.d2 out.svg` renders one file; see the [D2 manual](https://d2lang.com/tour/man) for the
options. To migrate an existing diagram, redraw it as a `.d2` file that matches the text beside it, point the page at the
rendered SVG, and delete the PNG.

### Justification

A `.d2` file is text in the repository, so a writer can change a diagram together with its page (G1, R1). `make docs`
draws the diagram before the PDF export, so the PDF does not depend on JavaScript (G2, R3, R4).

### Alternatives considered

- **A1. Draw in a desktop editor and commit an exported PNG.** The drawing stays on one laptop, so others cannot edit it,
  and the picture falls behind the text (G1). Rejected by R1 and R2.
- **A2. Mermaid, drawn in the reader's browser.** In the PDF, its diagrams came out as source text (G2). Rejected by R1
  and R4.

## Consequences

Negative:

- The CI job `docs` takes 49 s instead of 41 s on every pull request, measured with D2 on the 60 existing diagrams. The
  team accepts the extra 8 s so that a diagram can change in the same pull request as its text (G1).

## Open points

- **O1.** Does P1 hold? @manuals-lead names who verifies it. To resolve this point, build the PDF files with D2 diagrams
  and check that every shape and label shows. Affects R4.
- **O2.** Should a `.d2` file that cannot be rendered fail `make docs`? The record assumes so. The other answer is that
  the build reports the file and continues, which can publish a manual without that diagram. @manuals-lead decides.
  Affects R5.
- **O3.** Are drawings of parts and their connections the only diagrams this decision covers? The record assumes so. The
  other answer is that it also covers other drawings, such as load charts or dimension drawings. @manuals-lead decides.
  Affects R1 and R2.
````

### Message to the user

I wrote the ADR as `Proposed`. These questions are for @manuals-lead and block acceptance:

- **ADR-0001 O1:** Has anyone checked D2's SVG output in a PDF from `tools/pdf-export`? Your notes report the Mermaid failure and the D2 build time, but not how D2 diagrams look in the PDF.
- **ADR-0001 O2:** Should a broken `.d2` file fail `make docs`? I added this as ADR-0001 R5; it isn't in your notes.
- **ADR-0001 O3:** Does "diagram" cover only drawings of parts and their connections, or also load charts, dimension drawings, and the like?

I left these out:

- **D2 options:** the notes record no choice of layout, theme, padding, or style, so the ADR links to the D2 manual.
- **PR #412 history:** how the drafts numbered the rules doesn't help anyone understand the decision.
- **"We now have a tool that renders diagrams":** this follows from the decision itself.

Your notes only cover Mermaid drawn in the browser. If Mermaid rendered at build time was also considered, tell me why it lost and I'll add that.

**Do you want a reading guide in `docs/adr/README.md`, so changes are checked against these rules?** It would commit the team to ending every commit message and pull request description with `Implements` and `Defers` trailers, for any change to code under the paths the guide maps. It would also add a short paragraph to the repository's agent instructions.

## Request 2

### File: docs/adr/0001-weekly-duty-in-manuals-help.md

````markdown
# Put one writer on duty in `#manuals-help` for a week at a time, in alphabetical order

## Status

Accepted

### Date

2026-12-01

## Context

The chat channel `#manuals-help` opens on January 11, 2027. Service engineers can ask there about any manual. There has
been no such channel before.

A question about a crane often takes several days of back and forth, with photos from the site.

The team's calendar shows who is on duty when. The schedule is not kept in this repository.

## Decision

We will have one writer on duty in `#manuals-help` for a whole week, Monday to Friday, after which the next writer in
alphabetical order takes over. The writer on duty plans half as many pages for that week.

### Justification

With a whole week on duty, one writer can usually see a question through from start to end.

## Consequences

Negative:

- The team plans fewer pages each week, by half of one writer's usual number. This gives the writer on duty time for the
  channel.
````

### Message to the user

I wrote the ADR as `Accepted`, dated 2026-12-01. I took "January 11" to mean January 11, 2027.

The record has no numbered rules because the decision leaves nothing in the repository to check a change against. A check of a change would list it as unchecked.
