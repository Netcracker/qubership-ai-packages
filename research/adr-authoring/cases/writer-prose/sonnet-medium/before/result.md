## Request 1

### File: docs/adr/0001-write-diagrams-in-d2.md

````markdown
# Write diagrams in D2 next to their pages and render them to SVG in `make docs`

## Status

Proposed

## Context

A writer draws a wiring diagram in a desktop editor, exports a PNG, and commits the PNG. The drawing stays on the
writer's laptop, so the repository holds only the picture. In the last audit, 14 of 60 diagrams showed an older crane
than the text beside them, and nobody could edit them.

Crane operators read the PDF of a manual in the cab, where there is no network. `make docs` builds the website and the
PDF files, and the CI job `docs` runs it on every pull request. `tools/pdf-export` turns the built pages into the PDF
files and runs no JavaScript.

### Goals

- **G1**. An operator can see every diagram in the PDF, with no network.
- **G2**. A diagram changes in the same pull request as the text it belongs to.
- **G3**. A writer can edit a diagram that another writer drew.

## Decision

We will write diagrams in D2 and keep each source file next to the page that shows it. `make docs` will render the
sources to SVG for both the website and the PDF files.

### Terms

- **diagram**: a drawing of parts and the connections between them, such as a wiring diagram. A photo and a screenshot
  are not diagrams.

### Rules

#### Sources

- **R1** (`manual`). The source of a diagram is a `.d2` file in the same directory as the page that shows the diagram.
- **R2** (`manual`, `build`, `pdf-export`). No exported picture of a diagram, such as a PNG or an SVG, is committed.

#### Rendering

- **R3** (`build`, `pdf-export`). `make docs` renders each `.d2` file under `manual/` to SVG, and both the website and
  the PDF show that SVG wherever a page shows the diagram.

### Implementation notes

Adds no requirement. To migrate an existing diagram, write its `.d2` file next to the page, check it against the crane
that the text describes, and delete the committed PNG. The options of the `d2` command are in the
[D2 manual](https://d2lang.com/tour/man).

### Justification

A `.d2` file is text in the repository, so any writer can edit it (R1, G3) and change it in the pull request that
changes the page (R1, G2). With no exported picture in the repository, there is no second copy that can fall behind the
source (R2). `make docs` draws each diagram at build time, so the PDF needs neither JavaScript nor a network (R3, G1).

### Alternatives considered

- **A1. Draw in a desktop editor and commit an exported PNG.** This is the practice that the decision replaces. The
  editable drawing stays on one laptop (G3), and the PNG can fall behind the text (G2). Rejected by R1 and R2.
- **A2. Write diagrams in Mermaid and draw them in the reader's browser.** In the PDF, the Mermaid diagrams came out as
  source text, because `tools/pdf-export` runs no JavaScript (G1). Rejected by R1.

## Consequences

Negative:

- The CI job `docs` takes 49 s instead of 41 s on every pull request, measured on the 60 existing diagrams. The team
  accepts the 8 s so that a diagram can change in the same pull request as its text (G2).
- Existing diagrams have to be written again in D2, because the repository holds only their PNG exports.

## Open points

- **O1.** Which drawings count as diagrams? This draft assumes drawings of parts and their connections. The other answer
  under consideration is every drawing that is not a photo or a screenshot, including dimension drawings and load
  charts, which may be impractical to write in D2. @manuals-lead decides. Affects R1, R2, and R3.
````

### Message to the user

The record is `Proposed`. It needs @manuals-lead's decision and an answer to ADR-0001 O1: which drawings count as diagrams? I assumed drawings of parts and connections, such as wiring diagrams.

I left these notes out of the record, apart from the D2 manual link:

- **D2 usage from the wiki:** these are instructions for the tool, not decisions. The layout engine, theme, padding, and sketch style stay the writer's choice.
- **PR #412 history:** it describes how the draft changed, not why the team chose D2.
- **"We now have a tool that renders diagrams":** this follows from the decision itself. The record states the costs, and its goals state what the team wants to gain.

There is no Confirmation section, because the notes name no existing check for ADR-0001 R1, ADR-0001 R2, or ADR-0001 R3. Add each check there when it lands.

## Request 2

### File: docs/adr/0001-weekly-writer-duty-in-manuals-help.md

````markdown
# Put one writer on duty in `#manuals-help` for a week at a time

## Status

Accepted

### Date

2026-12-01

## Context

Service engineers have had no chat channel for questions about the manuals. A question about a crane often takes several
days of back and forth, with photos from the site.

### Goals

- **G1**. One writer can see a question through from start to end.

## Decision

We will open the chat channel `#manuals-help` on 2027-01-11 for service engineers' questions about any manual, with one
writer on duty from Monday to Friday and the next writer in alphabetical order taking over the following week. The writer
on duty plans half as many pages for that week, and the duty schedule lives in the team's calendar, not in the
repository.

### Justification

A turn of a whole week usually lets one writer follow a question through its days of back and forth (G1).

### Alternatives considered

No other option is on record.

## Consequences

Negative:

- The writer on duty plans half as many pages for that week, which leaves time for the questions in the channel.
````

### Message to the user

The record is `Accepted`, dated 2026-12-01. I read "January 11" as 2027-01-11.

It has no numbered rules, because nothing about the duty schedule goes into the repository. A check of a change against the records would report it as unchecked.

The notes name no other options, and the record says so. If the team compared other arrangements, such as shorter turns, send them to me before the record merges. The notes also don't cover a question that is still open on Friday. I added no rule or open point for it, since you said nothing is left open.
