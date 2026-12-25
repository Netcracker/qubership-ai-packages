## Request 1

### File: docs/adr/0001-d2-source-for-diagrams.md

````markdown
# Keep each diagram as a D2 file beside its page and render it in `make docs`

## Status

Proposed

## Context

A writer draws a wiring diagram in a desktop editor, exports a PNG, and commits the PNG. The drawing itself stays on
the writer's laptop. In the last audit, 14 of 60 diagrams showed an older crane than the text beside them, and nobody
could edit them.

Crane operators read the PDF file of a manual in the cab, where there is no network. `tools/pdf-export` turns the built
pages into the PDF files and runs no JavaScript.

### Goals

- **G1**. An operator sees every diagram in the PDF file, without a network.
- **G2**. A diagram changes in the same pull request as the text it belongs to.

## Decision

We will write the source of every diagram in D2, keep it beside the page that shows it, and render it to SVG in
`make docs` for both the website and the PDF files.

### Terms

- **page**: a Markdown file under `manual/`.
- **diagram**: a wiring diagram that a page shows.

### Rules

#### Diagram files

- **R1** (`manual`). The source of every diagram is a `.d2` file in the same directory as a page that shows the diagram.
- **R2** (`manual`, `docs-build`, `pdf-export`). No exported or rendered picture of a diagram, such as a PNG or an SVG
  file, is committed to the repository.

#### Rendering

- **R3** (`docs-build`, `pdf-export`). `make docs` renders each `.d2` file under `manual/` to SVG, and both the website
  and the PDF file show that SVG wherever a page shows the diagram.

### Implementation notes

Adds no requirement. To preview a diagram, run `d2 in.d2 out.svg` and write the output outside the checkout. The
[D2 manual](https://d2lang.com/tour/man) lists the command's options.

To migrate a diagram that exists only as a PNG, redraw it as a `.d2` file and delete the PNG in the same pull request.

### Justification

An SVG rendered during the build reaches the PDF file without JavaScript or a network (R3, G1). With the source in the
repository, any writer can edit a diagram together with its text (R1, G2).

### Alternatives considered

- **A1. Write diagrams in Mermaid and let the reader's browser draw them.** Rejected by R3: in the PDF file, the Mermaid
  diagrams came out as source text (G1).
- **A2. Export a PNG from a desktop editor and commit it.** Rejected by R1 and R2, which reverse this earlier practice:
  a PNG without its drawing cannot be updated along with the text (G2).

## Consequences

Negative:

- The `docs` job takes 8 s longer on every pull request: 49 s instead of 41 s, measured on 60 diagrams. We accept the
  extra time because it lets a diagram and its text change together (G2).

## Open points

- **O1.** Does this record cover only wiring diagrams, or every drawing that a page shows, such as a hydraulic
  schematic? The definition of **diagram** assumes wiring diagrams only. @manuals-lead decides. The answer affects R1,
  R2, and R3.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-d2-source-for-diagrams.md`, the first record in the repository. Its status is `Proposed` until @manuals-lead accepts it.

Questions:

1. **For @manuals-lead:** does the decision cover only wiring diagrams, or every drawing on a page? Your notes describe only wiring diagrams, so I assumed those. This is ADR-0001 O1, and it has to be settled before the record can be accepted.
2. **For you:** did you consider rendering Mermaid to SVG during `make docs`? The notes cover only Mermaid drawn in the reader's browser, so the record rejects only that. If you did consider it, send me the reason it lost and I will add it.

I left out three parts of your notes:

- **The D2 options:** the record links to the D2 manual instead, and keeps only the command that renders one file. The rest can stay in the wiki.
- **The draft history from PR #412:** the old rule numbers do not help anyone understand the decision.
- **"We now have a tool that renders diagrams":** this only repeats the decision.

The record has no **Confirmation** section, because your notes name no check for ADR-0001 R1, ADR-0001 R2, or ADR-0001 R3. An accepted record can still gain that section when checks are added.

## Request 2

### File: docs/adr/0001-weekly-duty-in-manuals-help.md

````markdown
# Answer service engineers in `#manuals-help` with one writer on duty for a whole week

## Status

Accepted

### Date

2026-12-01

## Context

Before this decision, service engineers had no chat channel for questions about the manuals. A question about a crane
often takes several days of back and forth, with photos from the site.

## Decision

We will open the chat channel `#manuals-help` on 2027-01-11, where service engineers can ask about any manual. One
writer is on duty in the channel for a whole week, Monday to Friday, and then the next writer in alphabetical order
takes over. The team's calendar shows who is on duty when, and the repository holds nothing about it.

### Justification

With a whole week on duty, one writer can usually see a question through from start to end.

## Consequences

Negative:

- The writer on duty plans half as many pages for that week.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-weekly-duty-in-manuals-help.md`, the first record in the repository. Its status is `Accepted`, dated 2026-12-01, because the whole team signed it off that day and nothing is open.

- **Opening date:** your notes say January 11 without a year. I wrote 2027-01-11, the first January 11 after the sign-off, which is a Monday. Please correct it before you merge if you meant another year.
- **No numbered rules:** the decision is about how the team works, and the duty schedule stays in the calendar. There is nothing in the repository to check a change against, so the record has no **Rules** section.
