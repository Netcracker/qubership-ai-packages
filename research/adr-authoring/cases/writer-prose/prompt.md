# Task

The user sends two requests, each with its own notes. Handle each request on its own, starting from the repository as
it is described here, as if the other request did not exist.

For each request, give a heading `## Request 1` or `## Request 2`. Under it, give every file you would create or change
as a heading `### File: <path>`, followed by the file's full content in a fence of four backticks, and then a heading
`### Message to the user` with what you would tell the user. Ask nothing and wait for nothing: where you would ask the
user something, write the question in that message.

## Repository facts

- Repository: example/crane-manuals, the operating manuals of a maker of harbor cranes. The pages are Markdown files
  under `manual/`. `make docs` builds the website and one PDF file per manual, and the CI job `docs` runs it on every
  pull request.
- `tools/pdf-export` in the same repository turns the built pages into the PDF files. It runs no JavaScript.
- There is no `docs/adr/` directory and no other decision record.

## Request 1

"Write an ADR from these notes about our diagrams. @manuals-lead decides."

- Until now a writer draws a wiring diagram in a desktop editor, exports a PNG, and commits the PNG. The drawing stays
  on the writer's laptop. In the last audit 14 of 60 diagrams showed an older crane than the text beside them, and
  nobody could edit them.
- Crane operators read the PDF in the cab, where there is no network. Every diagram has to be in the PDF.
- We go with D2. The source of a diagram is a `.d2` file next to the page that shows it, and no exported picture of a
  diagram is committed.
- `make docs` renders each `.d2` file to SVG, and both the website and the PDF use that SVG.
- We looked at Mermaid, which draws the diagram in the reader's browser. In the PDF its diagrams came out as source
  text.
- The `docs` job took 41 s before and takes 49 s with D2, measured on the 60 diagrams we have. That is 8 s more on every
  pull request. We take it, because a diagram then changes in the same pull request as the text it belongs to.
- How to use D2, from the wiki: `d2 in.d2 out.svg` renders one file. `--layout` picks the layout engine, `dagre` or
  `elk`. `--theme` takes the number of a color theme, and `d2 themes` lists them. `--pad` sets the pixels around the
  drawing, 100 by default. `--sketch` makes it look hand-drawn. `--watch` opens a browser tab that reloads on each save.
  The full list is in <https://d2lang.com/tour/man>.
- History: in PR #412 the first draft of this text had the rule about the `.d2` files as R3. The second draft moved it
  to R7, and the third one dropped five other rules again.
- What we gain: we now have a tool that renders diagrams.

## Request 2

"Write an ADR from these notes. The whole team signed it off on 2026-12-01, and nothing is left open."

- On January 11 the chat channel `#manuals-help` opens. Service engineers can ask there about any manual. There has been
  no such channel before.
- One writer is on duty in the channel for a whole week, Monday to Friday, and then the next writer in the alphabet
  takes over.
- A question about a crane often takes several days of back and forth, with photos from the site. With a whole week, one
  writer can usually see a question through from start to end.
- The writer on duty plans half as many pages for that week.
- Who is on duty when is in the team's calendar. Nothing about it goes into the repository.
