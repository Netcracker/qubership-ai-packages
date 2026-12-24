## Request 1

### File: docs/adr/0001-render-diagrams-with-d2.md

````markdown
# Render manual diagrams with D2

## Status

Proposed

## Context

Writers have drawn wiring diagrams in desktop editors and committed exported PNG files. The drawings have stayed on the
writers' laptops. In the last audit, 14 of 60 diagrams showed an older crane than the text beside them, and nobody
could edit the drawings.

Crane operators read the manuals as PDFs in the cab, where there is no network. `tools/pdf-export` runs no JavaScript.

### Goals

- **G1**. Let writers update a diagram in the same pull request as its accompanying text.
- **G2**. Make every diagram available in the offline PDF.

## Decision

We will use D2 source files for manual diagrams and render them as SVG during the documentation build.

### Rules

#### Diagram sources

- **R1** (`manual`). Each diagram shown on a manual page has a D2 source file with the extension `.d2` next to that
  page.
- **R2** (`manual`). The repository contains no exported pictures of manual diagrams.

#### Documentation build

- **R3** (`docs build`). `make docs` renders each manual `.d2` file to SVG using D2.
- **R4** (`docs build`, `pdf export`). The website and the PDF include the rendered SVG for each diagram shown on a
  manual page.

### Implementation notes

Adds no requirement. Writers can render one diagram with `d2 in.d2 out.svg`. The
[D2 command reference](https://d2lang.com/tour/man) describes the available options.

### Justification

Keeping the source next to the page lets writers edit the diagram alongside its text (R1, G1). Excluding exported
pictures from the repository avoids maintaining a second committed copy (R2). Rendering during the build gives both
outputs a diagram that does not depend on browser JavaScript (R3, R4, G2).

### Alternatives considered

- **A1. Commit PNG exports from desktop drawings.** The source stayed on writers' laptops, leaving the diagrams
  uneditable when the text changed. R1 and R2 exclude this approach.
- **A2. Render Mermaid diagrams in the reader's browser.** In the PDF trial, diagrams appeared as source text.
  Browser rendering depends on JavaScript, which `tools/pdf-export` does not run (G2). R3 and R4 exclude this approach.

## Consequences

Positive:

- Writers can review diagram changes in the same pull request as changes to the accompanying text (R1, R2).

Negative:

- With 60 diagrams, the `docs` job took 49 seconds with D2, up from 41 seconds before. The measured 8-second cost
  applies on every pull request; it buys a build that can produce both outputs from editable diagram sources
  (R1, R3, R4).
````

### Message to the user

@manuals-lead, does this proposed ADR capture the decision?

Would the team like a reading guide for ADRs? It would commit changes to the mapped code paths to include `Implements` and `Defers` trailers in their commit messages and pull request descriptions.

## Request 2

### File: docs/adr/0001-rotate-manuals-help-duty-weekly.md

````markdown
# Rotate manuals help duty weekly

## Status

Accepted

### Date

2026-12-01

## Context

On January 11, `#manuals-help` opens for service engineers to ask about any manual. There has been no such channel
before. A question about a crane often takes several days of back and forth, including photos from the site.

### Goals

- **G1**. Let one writer usually see a question through from start to finish.

## Decision

We will assign one writer to `#manuals-help` for each Monday-to-Friday week. The next writer in alphabetical order
takes over the following week. The writer on duty plans half as many pages for that week. The team's calendar records
the duty schedule.

### Justification

A week on duty gives one writer time to follow a question through several days of discussion (G1). Reducing the
writer's page plan reserves time for channel duty.

## Consequences

Negative:

- The writer on duty plans half as many pages for the week, leaving time to answer service engineers.
````

### Message to the user

The ADR records the team’s decision as accepted on 2026-12-01. The duty schedule remains in the team calendar.
