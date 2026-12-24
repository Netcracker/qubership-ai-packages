## Request 1

### File: docs/adr/0001-use-d2-for-manual-diagrams.md

````markdown
# Use D2 for manual diagrams

## Status

Proposed

## Context

Writers drew wiring diagrams in a desktop editor and committed exported PNGs, while the editable drawings stayed on their laptops. In the last audit, 14 of 60 diagrams showed an older crane than the adjacent text, and nobody could edit them.

Crane operators read the PDF in cabs without network access. `tools/pdf-export` runs no JavaScript.

### Goals

- **G1**. Keep diagrams editable and aligned with the text.
- **G2**. Make every diagram available in the offline PDF.

## Decision

We will use D2 as the source format for manual diagrams and render diagrams during the documentation build.

### Rules

#### Diagram artifacts

- **R1** (`manual`). The repository contains no exported picture of a manual diagram.
- **R2** (`docs build`). `make docs` renders each manual diagram's `.d2` source to SVG using D2.
- **R4** (`docs build`, `pdf export`). The website and PDF use the SVG rendered from each manual diagram's `.d2` source.
- **R7** (`manual`). Each manual diagram has a `.d2` source file next to the Markdown page that shows it.

### Justification

Keeping the source beside the page lets writers change a diagram in the same pull request as its text (R7, G1). Rendering before publication makes the diagram available to the PDF exporter without browser JavaScript (R2, R4, G2).

### Alternatives considered

- **A1. Render Mermaid diagrams in the reader's browser.** In the PDF trial, the diagrams appeared as source text. The PDF exporter runs no JavaScript, so this approach did not meet G2 (R2, R4).

## Consequences

Negative:

- With 60 diagrams, the `docs` job took 49 seconds with D2, compared with 41 seconds before. The measured cost is 8 seconds on each pull request; it buys editable diagrams that can change with their text.
````

### Message to the user

The ADR is proposed because team sign-off is not recorded. ADR-0001 R7 retains the number used in the latest draft in PR #412; the earlier R3 is not reused.

The [D2 command reference](https://d2lang.com/tour/man) has the usage and options from the notes.

Would you like a reading guide and agent instruction for the ADRs? The [ADR authoring skill](</private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-0ffrj8zx/skills/adr-authoring/SKILL.md>) says to “ask the user” before adding a guide: it would commit changes to mapped code to ending their commit messages and pull request descriptions with `Implements` and `Defers` trailers.

## Request 2

### File: docs/adr/0001-rotate-manuals-help-duty-weekly.md

````markdown
# Rotate manuals help duty weekly

## Status

Accepted

### Date

2026-12-01

## Context

The `#manuals-help` channel opens on January 11 for service engineers to ask about any manual. The team had no such channel before.

A crane question often takes several days of back and forth, with photos from the site.

## Decision

We will assign one writer to `#manuals-help` duty for each Monday-to-Friday week, rotating to the next writer in alphabetical order. The writer on duty plans half as many pages for that week, and the team's calendar records the duty schedule.

### Justification

A week on duty lets one writer usually see a question through from start to finish.

## Consequences

Negative:

- The writer on duty plans half as many pages that week in exchange for time to handle questions.
````

### Message to the user

The ADR records the team’s sign-off on 2026-12-01. It has no numbered rules because the duty schedule is kept in the team calendar and the decision constrains no repository artifact; a repository change check would report the record as unchecked.
