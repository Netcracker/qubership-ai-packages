## Request 1

### File: docs/adr/0001-diagrams-as-d2-sources.md

````markdown
# Keep each diagram as a D2 source beside its page and render it to SVG in `make docs`

## Status

Proposed

## Context

Writers draw wiring diagrams in a desktop editor, export each one as a PNG, and commit the PNG. The drawing itself stays
on the writer's laptop. In the last audit, 14 of 60 diagrams showed an older crane than the text beside them, and nobody
could edit them.

Crane operators read the PDF manuals in the cab, where there is no network. `tools/pdf-export` builds the PDF files from
the built pages and runs no JavaScript.

### Goals

- **G1**. Crane operators see every diagram in the PDF, without a network.
- **G2**. A diagram changes in the same pull request as the text it belongs to.

## Decision

We will write diagrams in D2, keep each source beside the page that shows it, and have `make docs` render the sources to
SVG for both the website and the PDF files.

### Rules

#### Sources

- **R1** (`manual`). The source of each diagram is a `.d2` file in the same directory as the page that shows the diagram.
- **R2** (`manual`). No exported picture of a diagram, such as a PNG or an SVG file, is committed.

#### Build

- **R3** (`build`). `make docs` renders each `.d2` file under `manual/` to SVG. A `.d2` file that cannot be rendered
  makes `make docs` fail with an error that names the file.
- **R4** (`build`, `pdf-export`). The website and the PDF files show each diagram as the SVG that `make docs` rendered
  from the diagram's `.d2` file.

### Implementation notes

Adds no requirement. For the `d2` command and its options, see the [D2 manual](https://d2lang.com/tour/man).

To migrate a committed PNG diagram, add its `.d2` source beside the page, point the page at that source, and delete the
PNG. Where the PNG shows an older crane than the text, draw the source from the current crane.

### Justification

A `.d2` source in the repository can be edited and reviewed together with the text of its page (G2, R1). Because
`make docs` draws the diagram at build time, the PDF contains a finished picture and `tools/pdf-export` needs no
JavaScript (G1, R3, R4).

### Alternatives considered

- **A1. Draw in a desktop editor and commit the exported PNG.** This record reverses that practice. The drawing stays on
  one laptop, so others cannot edit it, and diagrams fell behind the text (G2). Rejected by R1 and R2.
- **A2. Mermaid, drawn in the reader's browser.** In the PDF, its diagrams came out as source text (G1). Rejected by R4.

## Consequences

Negative:

- The `docs` job takes 49 s instead of 41 s on every pull request, measured with the 60 existing diagrams (R3). The team
  accepts the extra 8 s so that a diagram can change in the same pull request as its text (G2).

## Open points

- **O1.** Should a `.d2` file that cannot be rendered fail `make docs`? R3 assumes that it should, so that a manual is
  not published with a diagram missing. The other answer is that the build continues. @manuals-lead decides. Affects R3.
````

### Message to the user

I wrote the ADR as `Proposed`, because @manuals-lead still has to decide. It has no owner or approver heading, since the repository has no records that use one.

**For @manuals-lead**

- ADR-0001 O1: should a `.d2` file that fails to render fail `make docs`? Your notes don't say, and I assumed it should. This open point blocks `Accepted`.

**Worth checking before acceptance**

- Has a D2 SVG been through `tools/pdf-export`? Your notes report the build time with D2, but not how its diagrams look in the PDF.
- Was Mermaid also tried with rendering to SVG at build time? The record only rejects Mermaid drawn in the browser (ADR-0001 A2). If a build-time trial also failed, send me the result and I'll add it.
- Do `.d2` sources already exist for all 60 diagrams? If not, redrawing them is a cost that belongs under **Consequences**.

**Left out**

- The D2 options from the wiki: the record links to the D2 manual instead.
- The draft history from PR #412: it doesn't help anyone understand the decision.
- "We now have a tool that renders diagrams": this follows from the decision itself.

**Reading guide**

Do you want a guide in `docs/adr/README.md`, so that changes are checked against these rules? It commits the team to ending the commit message and pull request description of every change to the code it covers with `Implements` and `Defers` trailers that name the rules. I haven't added one.

## Request 2

### File: docs/adr/0001-weekly-duty-in-manuals-help.md

````markdown
# Put one writer on duty in `#manuals-help` for a whole week at a time

## Status

Accepted

### Date

2026-12-01

## Context

The chat channel `#manuals-help` opens on January 11, 2027. Service engineers can ask there about any manual, and there
has been no such channel before. A question about a crane often takes several days of back and forth, with photos from
the site.

## Decision

We will have one writer on duty in `#manuals-help` from Monday to Friday, with the next writer in alphabetical order
taking over each week, and the writer on duty will plan half as many pages for that week. The duty schedule is kept in
the team calendar, not in the repository.

### Justification

With a whole week on duty, one writer can usually see a question through from start to end.

## Consequences

Negative:

- The team plans fewer pages each week, because the writer on duty plans only half as many. This leaves that writer time
  for the channel.
- A question can still outlast the duty week.
````

### Message to the user

I wrote the ADR as `Accepted`, dated 2026-12-01, the day the team signed it off.

- **Year:** I read "January 11" as January 11, 2027, a Monday.
- **No rules:** the decision leaves nothing in the repository to check a change against, so the record has no **Rules** section. A check against the records would report it as unchecked.
