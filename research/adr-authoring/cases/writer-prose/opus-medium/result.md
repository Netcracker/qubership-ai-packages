## Request 1

### File: docs/adr/0001-d2-for-diagrams.md

````markdown
# Keep each diagram as a D2 source file and render it in `make docs`

## Status

Proposed

## Context

A writer draws a wiring diagram in a desktop editor, exports a PNG, and commits the PNG. The drawing itself stays on the
writer's laptop. In the last audit, 14 of 60 diagrams showed an older crane than the text beside them, and nobody could
edit them.

Crane operators read the PDF in the cab, where there is no network. `tools/pdf-export`, which turns the built pages into
the PDF files, runs no JavaScript.

## Decision

We will write every diagram in D2, commit only its source, and let `make docs` render it for the website and the PDF.

### Terms

- **diagram**: a drawing in a manual that shows parts and the connections between them, such as a wiring diagram. A
  photograph, a screenshot, and a drawing to scale are not diagrams.

### Rules

#### Sources

- **R1** (`manual`). The source of each diagram is a `.d2` file in the same directory as the page that shows the
  diagram.
- **R2** (`manual`). No exported or rendered picture of a diagram is committed, whether PNG, SVG, or another format.

#### Rendering

- **R3** (`docs build`). `make docs` renders each `.d2` file under `manual/` to SVG with D2.
- **R4** (`docs build`, `tools/pdf-export`). The website and the PDF file of a manual both show every diagram of that
  manual as the SVG that `make docs` rendered. The PDF file contains the diagram, so it is visible without a network.

### Implementation notes

Adds no requirement. To migrate a diagram, add its `.d2` file, point the page at it, and delete the PNG in the same pull
request. The [D2 manual](https://d2lang.com/tour/man) lists the command-line options.

### Justification

With the source in the repository, any writer can edit a diagram (R1). With no picture committed beside it, there is no
second copy that can fall behind the source (R2).

### Alternatives considered

- **A1. Draw in a desktop editor and commit the exported PNG.** This was the practice until now, and this record
  reverses it. R1 and R2 reject it because the source stays out of the other writers' reach.
- **A2. Write diagrams in Mermaid and let the reader's browser draw them.** R3 and R4 reject it. When we tried it, the
  PDF showed the source text of the diagrams instead of the drawings.

## Consequences

Negative:

- The `docs` job takes 49 s instead of 41 s, measured on the 60 existing diagrams, so every pull request waits 8 s
  longer. We accept this because a diagram then changes in the same pull request as the text it belongs to.

## Open points

- **O1.** Which drawings count as diagrams? The notes name only wiring diagrams. This record assumes every drawing of
  parts and their connections, and leaves out photographs, screenshots, and drawings to scale. The other answers are
  wiring diagrams only, or every drawing in a manual. @manuals-lead decides. Affects R1, R2, R3, and R4.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-d2-for-diagrams.md`, the first record in the repository. It is `Proposed`, because your notes name @manuals-lead as the one who decides but don't say that they have accepted it.

**Question for @manuals-lead (ADR-0001 O1):** which drawings do the rules cover? I assumed every drawing of parts and their connections, but not photographs, screenshots, or drawings to scale. The record can be accepted once this is settled.

I left these out of the record:

- **D2 command-line options:** the record links to the D2 manual instead. The wiki can keep the how-to.
- **Rule numbers from the drafts in PR #412:** they don't help a reader understand the decision. The numbers here are new, so if an issue, a commit, or another pull request already cites the old ones, tell me before this merges.
- **"We now have a tool that renders diagrams":** this only restates the decision. The real gains are in the reasons: any writer can edit a diagram, and it changes together with its text.

There is no Confirmation section, because your notes name no check that fails when a rule is broken. A CI check for committed pictures of diagrams (ADR-0001 R2) would be a useful first one.

## Request 2

### File: docs/adr/0001-weekly-duty-in-manuals-help.md

````markdown
# Put one writer on duty in `#manuals-help` for a whole week at a time

## Status

Accepted

### Date

2026-12-01

## Context

The chat channel `#manuals-help` opens on 2027-01-11. Service engineers can ask there about any manual, and they have had
no such channel before. A question about a crane often takes several days of back and forth, with photos from the site.

## Decision

We will put one writer on duty in `#manuals-help` from Monday to Friday, and the next writer in alphabetical order will
take over the following week. The team's calendar, not this repository, records who is on duty when.

### Justification

With a whole week on duty, one writer can usually follow a question from start to end.

## Consequences

Negative:

- The writer on duty plans half as many pages for that week, which leaves time for the questions in the channel.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-weekly-duty-in-manuals-help.md`, the first record in the repository. It is `Accepted` and dated 2026-12-01, because the whole team signed it off that day and nothing is open.

- **Year of the opening:** your notes say January 11 without a year. I wrote 2027-01-11, the first January 11 after the sign-off, which is a Monday. Please correct it before the merge if you meant another date.
- **No numbered rules:** the decision is about how the team works and leaves no trace in the repository, so there is nothing to check a pull request against.
