## Request 1

### File: docs/adr/0001-write-diagrams-in-d2.md

````markdown
# Write diagrams in D2 and render them to SVG in `make docs`

## Status

Proposed

## Context

The manuals are Markdown pages under `manual/`. `make docs` builds the website and one PDF file per manual, and the CI
job `docs` runs it on every pull request. `tools/pdf-export` turns the built pages into the PDF files, and it runs no
JavaScript.

Until now, a writer has drawn a wiring diagram in a desktop editor, exported a PNG, and committed the PNG. The drawing
stayed on the writer's laptop. In the last audit, 14 of 60 diagrams showed an older crane than the text beside them, and
nobody could edit those diagrams.

Crane operators read the PDF in the cab, where there is no network.

### Goals

- **G1**. Operators can see every diagram in the PDF, without a network.
- **G2**. A diagram can be edited, and it changes in the same pull request as the text it belongs to.

## Decision

We will write diagrams in D2, keep their source next to the pages that show them, and render them to SVG in `make docs`.

### Terms

- **diagram**: a drawing of parts and the connections between them, such as a wiring diagram. A photo or a screenshot is
  not a diagram.

### Rules

#### Sources

- **R1** (`manual`). The source of a diagram is a `.d2` file in the same directory as the page that shows the diagram.
- **R2** (`manual`). No picture exported or rendered from a diagram is committed, in any image format.

#### Build

- **R3** (`build`). `make docs` renders each `.d2` file under `manual/` to SVG.
- **R4** (`build`, `pdf-export`). The website and the PDF files show each diagram as the SVG that `make docs` renders
  from the diagram's `.d2` file.

### Implementation notes

Adds no requirement.

- `d2 in.d2 out.svg` renders one file. The [D2 manual](https://d2lang.com/tour/man) lists the options.
- To migrate an existing diagram, write its `.d2` file, point the page at the diagram, and delete the PNG. Compare the
  diagram with the text beside it, because the PNG may show an older crane.

### Justification

A `.d2` file in the repository lets a writer edit a diagram and change it together with the page (R1, G2). Without
committed pictures, there is no second copy that can fall behind the source (R2). An SVG rendered during the build is in
the PDF although `tools/pdf-export` runs no JavaScript (R3, R4, G1).

### Alternatives considered

- **A1. Write diagrams in Mermaid and draw them in the reader's browser.** In the PDF, the diagrams came out as source
  text, because `tools/pdf-export` runs no JavaScript (G1). Rejected by R4.
- **A2. Draw in a desktop editor and commit an exported PNG.** This was the practice until now. The drawing stays on one
  laptop, so the diagram falls behind the text (G2). Rejected by R1 and R2.

## Consequences

Negative:

- The CI job `docs` takes 49 s instead of 41 s on every pull request, measured with the 60 existing diagrams. We accept
  the extra 8 s because a diagram then changes in the same pull request as its text (G2).

## Open points

- **O1.** Which drawings count as a diagram? This record assumes drawings of parts and their connections. The other
  answer under consideration is every drawing that is not a photo or a screenshot, including dimension drawings and load
  charts. @manuals-lead decides. Affects R1, R2, and R4.
````

### Message to the user

I wrote the ADR as `Proposed`, since @manuals-lead has yet to decide.

**Question for @manuals-lead (ADR-0001 O1):** does "diagram" mean only drawings of parts and their connections, such as wiring diagrams? Or does it also cover drawings such as dimension drawings and load charts? Once that is settled and the record is accepted, set the status to `Accepted`, remove the open point, and add the date.

- **Mermaid:** your notes only cover Mermaid drawn in the browser. If Mermaid was also tried with rendering at build time, send me the result. Without it, the approver may ask why that wasn't an option.
- **Left out:** the draft history from PR #412, the list of `d2` options (the manual is linked instead), and "we now have a tool that renders diagrams", which only repeats the decision.
- **Checks:** there is no Confirmation section because no check for these rules exists yet.
- **Optional reading guide:** do you want one in `docs/adr/README.md`, so that changes are checked against these rules? It commits the team to ending every commit message and pull request description for changes to the mapped paths with `Implements` and `Defers` trailers.

## Request 2

### File: docs/adr/0001-weekly-writer-duty-in-manuals-help.md

````markdown
# Put one writer on duty in `#manuals-help` for a week at a time

## Status

Accepted

### Date

2026-12-01

## Context

Service engineers need answers to questions about the manuals. The chat channel `#manuals-help` opens on 2027-01-11,
and service engineers can ask there about any manual. There has been no such channel before.

A question about a crane often takes several days of back and forth, with photos from the site.

## Decision

We will have one writer on duty in `#manuals-help` for a whole week, Monday to Friday, after which the next writer in
alphabetical order takes over. The writer on duty plans half as many pages for that week, and the team's calendar, not
the repository, records who is on duty when.

### Justification

With a whole week on duty, one writer can usually see a question through from start to end. Planning half as many pages
leaves that writer time for the channel.

## Consequences

Negative:

- The team plans fewer pages, because each week one writer plans half as many.
````

### Message to the user

I set the record to `Accepted` with the date 2026-12-01, since the whole team signed it off and nothing is open.

- **No rules:** nothing about the duty rota goes into the repository, so there is nothing to check a change against.
- **No alternatives:** your notes don't name any, so the record has no "Alternatives considered" section. If the team discussed other options, such as a daily rotation, send them before the record merges.
- **Reasoning I added:** the notes don't say why the writer plans half as many pages. I wrote that it leaves time for the channel, so correct that if the reason was different.
