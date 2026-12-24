## Request 1

### File: docs/adr/0001-render-diagrams-with-d2.md

````markdown
# Render manual diagrams with D2

## Status

Proposed

## Context

Writers have drawn wiring diagrams in desktop editors and committed exported PNG files. The drawings remain on writers'
laptops. In the last audit, 14 of 60 diagrams showed an older crane than the adjacent text, and nobody could edit
them.

Crane operators read the PDF manuals in cabs without network access. The PDF export tool runs no JavaScript.

### Goals

- **G1**. Let writers update a diagram in the same pull request as its accompanying text.
- **G2**. Make every diagram available in the PDF without network access.

## Decision

We will maintain manual diagrams in D2 and render them during the documentation build for the website and PDF manuals.

### Rules

#### Diagram sources

- **R1** (`manual`). Each diagram shown on a manual page has a `.d2` source file next to that page.
- **R2** (`manual`). The repository contains no committed exported pictures of manual diagrams.

#### Documentation build

- **R3** (`build`). `make docs` renders each manual diagram's `.d2` source to SVG using D2.
- **R4** (`build`, `pdf-export`). The website and PDF manuals use the SVG rendered from each manual diagram's
  `.d2` source, and the PDF includes the diagram without requiring network access.

### Justification

Keeping the source beside the page lets writers change a diagram with its text (R1, G1). Rendering during the build
makes the diagram available to the PDF export without relying on browser JavaScript (R3, R4, G2).

### Alternatives considered

- **A1. Commit PNG exports from desktop editors.** The source stayed on individual laptops, preventing others from
  editing diagrams. R1 and R2 replace this approach.
- **A2. Render Mermaid diagrams in the reader's browser.** In the PDF trial, the diagrams appeared as source text.
  That did not meet G2.

## Consequences

Negative:

- With 60 diagrams, the `docs` CI job took 49 seconds with D2, compared with 41 seconds before. The extra 8 seconds
  occur on every pull request. The team accepts the cost so a diagram can change in the same pull request as its text
  (G1).
````

### Message to the user

The ADR is proposed and awaits @manuals-lead’s decision. The [D2 manual](https://d2lang.com/tour/man) has the command-line options.

Would you like an ADR reading guide? It would commit changes to code under its mapped paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.

## Request 2

### File: docs/adr/0001-rotate-manuals-help-duty-weekly.md

````markdown
# Rotate manuals help duty weekly

## Status

Accepted

### Date

2026-12-01

## Context

The `#manuals-help` channel opens on January 11 for service engineers to ask about any manual. The team has not had a
channel for these questions before.

Questions about a crane often take several days of back and forth, with photos from the site.

## Decision

We will assign one writer to `#manuals-help` for each Monday-to-Friday week, rotating to the next writer in
alphabetical order. The writer on duty plans half as many pages for that week. The team calendar records the
schedule.

### Justification

A week on duty lets one writer usually see a question through from start to finish.

## Consequences

Negative:

- The writer on duty plans half as many pages that week, leaving time for channel questions.
````

### Message to the user

The ADR records the accepted duty rotation and its acceptance date. The schedule remains in the team calendar.
