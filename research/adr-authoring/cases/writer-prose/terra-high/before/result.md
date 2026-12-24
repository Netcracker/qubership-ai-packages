## Request 1

### File: docs/adr/0001-use-d2-for-diagrams.md

````markdown
# Use D2 for manual diagrams

## Status

Proposed

## Context

Writers drew wiring diagrams in desktop editors and committed exported PNG files. The editable drawings remained on
their laptops. In the last audit, 14 of 60 diagrams showed an older crane than the adjacent text, and nobody could edit
them.

Crane operators read the PDF manuals in cabs without network access. The PDF exporter, `tools/pdf-export`, runs no
JavaScript.

### Goals

- **G1**. Keep diagrams editable alongside the text they illustrate.
- **G2**. Make every diagram available in the PDF without network access.

## Decision

We will use D2 as the source format for manual diagrams and render them during the documentation build.

### Rules

#### Diagram sources

- **R7** (`manual`). Each diagram shown on a manual page has a `.d2` source file next to that page.
- **R8** (`manual`). No exported picture of a manual diagram is committed to the repository.

#### Documentation build

- **R9** (`docs build`). `make docs` renders each manual diagram's `.d2` source file to SVG using D2.
- **R10** (`docs build`, `PDF export`). `make docs` uses the rendered SVG for each diagram in the website and in the
  PDF of the manual that contains it.

### Implementation notes

Adds no requirement. A writer can render one diagram with `d2 in.d2 out.svg`. The
[D2 command reference](https://d2lang.com/tour/man) describes the available options.

### Justification

Keeping the source next to the page lets writers change a diagram in the same pull request as its text (R7, G1).
Omitting exported pictures avoids maintaining a second committed copy (R8). Rendering SVG during the build gives the
website and PDF a diagram without relying on reader-side JavaScript (R9, R10, G2).

### Alternatives considered

- **A1. Render Mermaid diagrams in the reader's browser.** In the trial, the PDF contained diagram source text because
  the PDF exporter runs no JavaScript. That did not meet G2.

## Consequences

Negative:

- On the 60 diagrams measured, the `docs` job took 49 seconds with D2, up from 41 seconds before. The team accepts the
  extra 8 seconds on each pull request to keep diagram changes with their associated text.
````

### Message to the user

@manuals-lead, please review the proposed decision.

The ADR authoring skill says, “Before you add a guide, ask the user, and name that commitment in the question.” Would you like a reading guide that commits changes under its mapped paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions? The instruction is in [the ADR authoring skill](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-w_g84zy9/skills/adr-authoring/SKILL.md).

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
channel for these questions before. A question about a crane often takes several days of discussion and includes
photos from the site.

### Goals

- **G1**. Let one writer usually follow a question from start to finish.

## Decision

We will assign one writer to `#manuals-help` duty for each Monday-to-Friday week, rotating to the next writer in
alphabetical order. The writer on duty will plan half as many pages for that week, and the team will keep the duty
schedule in its calendar.

### Justification

A week of duty gives one writer time to follow a question through several days of discussion (G1). Reducing the
writer's planned page count leaves time for questions.

## Consequences

Negative:

- The writer on duty plans half as many pages for the week. That capacity is reserved for questions from service
  engineers.
````

### Message to the user

The record is accepted with the team’s sign-off date. Its decision governs the team’s process and leaves no trace in the repository to check, so it has no numbered rules.
