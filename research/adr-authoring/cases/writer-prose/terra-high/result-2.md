## Request 1

### File: docs/adr/0001-render-diagrams-with-d2.md

````markdown
# Render manual diagrams with D2

## Status

Proposed

## Context

Writers have exported diagrams from desktop editors and committed the PNG files. The editable drawings remained on
their laptops. In the last audit, 14 of 60 diagrams showed an older crane than the adjacent text, and nobody could edit
them.

Crane operators read the PDF in the cab without a network connection. `tools/pdf-export` runs no JavaScript.

### Goals

- **G1**. Let writers update a diagram in the same pull request as its text.
- **G2**. Make every diagram available in the offline PDF.

## Decision

We will use D2 as the source format for manual diagrams and render them during the documentation build.

### Rules

#### Diagram sources

- **R7** (`manual`). Each diagram shown on a manual page has a `.d2` source file next to that page.
- **R8** (`manual`). The repository contains no exported pictures of manual diagrams.

#### Documentation build

- **R9** (`docs build`). `make docs` renders each manual `.d2` source file to SVG using D2.
- **R10** (`docs build`, `pdf export`). The website and PDF use the SVG rendered from each manual diagram's `.d2`
  source file.

### Justification

Keeping the source beside the page makes the diagram editable with the text (R7, G1). Rendering before export makes
the diagrams available without a network connection or browser JavaScript (R9, R10, G2).

### Alternatives considered

- **A1. Render Mermaid diagrams in the reader's browser.** In the PDF export, the diagrams came out as source text.
  The PDF exporter runs no JavaScript, so this approach did not meet G2 (R10).

## Consequences

Negative:

- In a measurement with 60 diagrams, the `docs` CI job took 49 seconds with D2, up from 41 seconds before. The extra
  8 seconds on each pull request buys editable diagram sources that can change with their pages (G1).
````

### Message to the user

The ADR is proposed pending sign-off by @manuals-lead. I left out the D2 command options because they are usage instructions; the [D2 manual](https://d2lang.com/tour/man) has the full reference.

Would you like a reading guide for the ADRs? It would require changes to governed code to list implemented and deferred rules in both commit messages and pull request descriptions.

## Request 2

### File: docs/adr/0001-rotate-manuals-help-duty-weekly.md

````markdown
# Rotate manuals help duty weekly

## Status

Accepted

### Date

2026-12-01

## Context

The `#manuals-help` channel opens on January 11 for service engineers to ask about any manual. The team has had no
such channel before.

Questions about a crane often take several days of back and forth, including photos from the site.

## Decision

We will assign one writer to `#manuals-help` duty for each Monday through Friday. The next writer in alphabetical
order takes over the following week. The team calendar records the schedule. The writer on duty plans half as many
pages for that week.

### Justification

A week on duty gives one writer a chance to see a question through from start to end.

## Consequences

Negative:

- The writer on duty plans half as many pages for that week, leaving time for channel questions.
````

### Message to the user

The team signed off on December 1, 2026, so the ADR is accepted. The duty schedule stays in the team calendar.
