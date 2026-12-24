## Request 1

### File: docs/adr/0001-d2-for-diagrams.md

````markdown
# Write diagrams in D2 and render them when the manuals are built

## Status

Proposed

## Context

Until now, a writer drew a wiring diagram in a desktop editor, exported a PNG, and committed only the PNG. The drawing
stayed on the writer's laptop. In the last audit, 14 of 60 diagrams showed an older crane than the text beside them, and
nobody could edit them.

Crane operators read the PDF in the cab, where there is no network. `tools/pdf-export`, which turns the built pages into
the PDF files, runs no JavaScript.

## Decision

We will write every diagram in D2, keep its source next to the page that shows it, and render it to SVG in `make docs`
for both the website and the PDF files.

### Terms

- **diagram**: a drawing in a manual that shows parts and the connections between them, such as a wiring diagram. A
  photo, a screenshot, and a scale drawing are not diagrams.

### Rules

#### Diagram sources

- **R1** (`manual`). The source of a diagram is a `.d2` file in the directory of a page that shows the diagram.
- **R2** (`manual`). No exported picture of a diagram, such as a PNG or an SVG file, is committed to the repository.

#### Rendering

- **R3** (`docs-build`). `make docs` renders each `.d2` file under `manual/` to SVG, and each website page that shows
  the diagram uses that SVG.
- **R4** (`pdf-export`). The PDF file of a manual contains every diagram that the manual's pages show, drawn from the
  SVG that `make docs` rendered from the diagram's `.d2` file.

### Implementation notes

Adds no requirement. To move an existing diagram to D2, add its `.d2` file, point the page at it, and delete the PNG in
the same pull request. The [D2 manual](https://d2lang.com/tour/man) lists the command-line options.

### Alternatives considered

- **A1. Write diagrams in Mermaid and let the reader's browser draw them.** Rejected by R1. In the PDF, the Mermaid
  diagrams came out as source text.

## Consequences

Negative:

- The CI job `docs` takes 8 s longer on every pull request: 49 s instead of 41 s, measured on the 60 existing diagrams.
  We accept this because a diagram then changes in the same pull request as the text it belongs to.

## Open points

- **O1.** Does "diagram" cover every drawing of parts and their connections, as **Terms** assumes, or only wiring
  diagrams? @manuals-lead decides. The answer affects R1, R2, and R4.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-d2-for-diagrams.md`. It is the first record in the repository, so it starts the numbering. Its status is `Proposed` until @manuals-lead decides.

Questions for @manuals-lead:

1. **Does "diagram" mean only wiring diagrams, or every drawing of parts and their connections?** Your notes mention only wiring diagrams. I assumed the wider meaning and left out photos, screenshots, and scale drawings. This is ADR-0001 O1, and it has to be settled before the record can be accepted.
2. **Did you consider rendering Mermaid to SVG during the build?** The notes reject only Mermaid drawn in the browser, and an approver may ask about the other option. If you did consider it, send me the reason and I will add it to ADR-0001 A1.

I left these parts of your notes out of the record:

- **The D2 options:** the record links to the D2 manual instead. The how-to can stay in the wiki.
- **The draft history from PR #412:** the old rule numbers don't help anyone understand the decision. The rules are numbered from ADR-0001 R1 in reading order. If an issue, another pull request, or a commit outside the draft already cites the old numbers, tell me and I will keep them.
- **"We now have a tool that renders diagrams":** this only repeats the decision.

The record has no **Confirmation** section because the notes name no check for these rules. A CI check that fails on a committed export of a diagram would be a useful first one, for ADR-0001 R2.

## Request 2

### File: docs/adr/0001-weekly-duty-in-manuals-help.md

````markdown
# Answer service engineers in `#manuals-help`, with one writer on duty for a whole week

## Status

Accepted

### Date

2026-12-01

## Context

Service engineers have had no chat channel for questions about the manuals. A question about a crane often takes several
days of back and forth, with photos from the site.

## Decision

On 2027-01-11, we will open the chat channel `#manuals-help`, where service engineers can ask about any manual. One
writer will be on duty there for a whole week, Monday to Friday, and then the next writer in alphabetical order will
take over.

The writer on duty plans half as many pages for that week. The team's calendar shows who is on duty when, and the
repository holds nothing about it.

### Justification

With a whole week on duty, one writer can usually see a question through from start to end.
````

### Message to the user

I wrote the ADR as `docs/adr/0001-weekly-duty-in-manuals-help.md`. It is the first record in the repository, so it starts the numbering. Its status is `Accepted`, dated 2026-12-01, because the whole team signed it off and nothing is open.

- **Please check the year:** your notes say "January 11", and I wrote 2027-01-11. That is the first January 11 after the sign-off, and it is a Monday, which fits the Monday-to-Friday duty.
- **There are no numbered rules:** the decision is about how the team works and leaves nothing in the repository that a pull request could be checked against.

Once the record is merged, a change to the decision, such as a different duty length, needs a new ADR.
