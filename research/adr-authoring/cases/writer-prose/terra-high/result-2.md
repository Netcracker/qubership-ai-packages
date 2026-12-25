## Request 1

### File: docs/adr/0001-render-diagrams-with-d2.md

````markdown
# Render manual diagrams with D2

## Status

Proposed

## Context

Writers drew wiring diagrams in desktop editors, committed exported PNGs, and kept the drawings on their laptops. In the last audit, 14 of 60 diagrams showed an older crane than the adjacent text, and nobody could edit them.

Crane operators read the PDF in the cab without a network connection. `tools/pdf-export` runs no JavaScript.

### Goals

- **G1**. Keep diagrams editable and let writers change them in the same pull request as the text.
- **G2**. Make every diagram available in the PDF without a network connection.

## Decision

We will use D2 source files for manual diagrams and render them to SVG as part of the documentation build.

### Rules

#### Diagram sources

- **R1** (`manual`). Each diagram shown on a manual page has a `.d2` source file next to that page.
- **R2** (`manual`). No exported picture of a manual diagram is committed to the repository.

#### Documentation build

- **R3** (`build`). `make docs` renders each manual diagram's `.d2` source to SVG.
- **R4** (`build`, `tools/pdf-export`). The website and PDF use the rendered SVG for each manual diagram.

### Implementation notes

Adds no requirement. The [D2 command reference](https://d2lang.com/tour/man) describes rendering and its options.

### Justification

Keeping editable sources beside their pages lets a writer update a diagram in the same pull request as its text (R1, G1). Rendering before export makes the diagrams available to the PDF exporter without browser JavaScript (R3, R4, G2).

### Alternatives considered

- **A1. Render Mermaid diagrams in the reader's browser.** In the PDF, the diagrams came out as source text. That does not serve operators reading offline (G2).

## Consequences

Negative:

- With 60 diagrams, the `docs` job took 49 seconds with D2, compared with 41 seconds before. The measured cost is 8 seconds on every pull request; it buys a way to change diagrams alongside their text (G1).
````

### Message to the user

@manuals-lead, the ADR is proposed because the notes do not record sign-off. Do you approve the decision?

Would you also like a reading guide for the ADRs? Adding one would commit changes under its mapped paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.

## Request 2

### File: docs/adr/0001-rotate-manuals-help-duty-weekly.md

````markdown
# Rotate manuals help duty weekly

## Status

Accepted

### Date

2026-12-01

## Context

The `#manuals-help` channel opens on January 11 for service engineers to ask about any manual. There was no such channel before. A question about a crane often takes several days of back and forth, with photos from the site.

## Decision

We will assign one writer to `#manuals-help` for each Monday-to-Friday week, then hand duty to the next writer in alphabetical order. The writer on duty will plan half as many pages for that week, and the team's calendar will hold the duty schedule.

### Justification

A full week lets one writer usually see a question through from start to finish.

## Consequences

Negative:

- The writer on duty plans half as many pages for the week, leaving time to answer service engineers.
````

### Message to the user

The ADR records the team’s sign-off on 2026-12-01. The duty schedule remains in the team calendar.
