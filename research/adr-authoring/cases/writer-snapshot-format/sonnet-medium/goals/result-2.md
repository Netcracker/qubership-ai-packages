**Path:** `docs/adr/0001-export-each-edition-as-a-self-contained-file.md`

```markdown
# Export each edition as a self-contained file that holds every tile needed to draw its map

## Status

Proposed

### Owner

`<owner account>`

### Participants and approvers

- `<role>`, `<account>`: approves R1 and R2.

## Context

The field guide editor exports a trail map to a single file. A ranger opens a saved edition offline, months after the
map team has deleted earlier editions, so the file is the only copy of the edition that the ranger can rely on.

The first exporter wrote a base edition number and the tiles that changed since that edition. A field trial showed the
problem with this format. A tablet that received only edition 16 drew the new bridge and left the surrounding forest
blank, because the forest tile had last changed in edition 6 and was not in the file.

The trial park produced a file of about 38 MiB, and most of those bytes are unchanged tiles. Field crews take a small set
of maps on one supply trip, and the tablets have room for that set. If neighboring parks join the program, crews may
need the whole district on one trip.

### Goals

- **G1**. A ranger can open any saved edition offline after the map team has deleted earlier editions.
- **G2**. A ranger can take just the requested edition to the field.

## Decision

We will write every tile needed to draw an edition into that edition's exported file, and we will import an edition from
its file alone.

### Terms

- **edition**: one saved version of the trail map, identified by its edition number.
- **required tile**: a tile that the editor reads when it draws any part of the map of an edition.
- **exported file**: the single file that the export in the archive module writes for one requested edition.

### Rules

#### Contents of the exported file

- **R1** (`archive`). The export writes every required tile of the requested edition into its exported file, including
  a tile that last changed in an earlier edition.

#### Import

- **R2** (`archive`). The import opens an edition from its exported file alone, and it reads no other file and no other
  edition.

### Justification

Each tile the map needs is in the file (R1), and the import uses nothing else (R2). A ranger can therefore open an
edition after the map team deletes earlier ones (G1). A crew can carry one file per map without tracking which earlier
editions it depends on (G2). The delta format failed this test in the field trial, as the blank forest on the tablet
that held only edition 16 showed.

### Alternatives considered

- **A1. Write a base edition number and only the tiles that changed since that edition.** Rejected by R1. The file
  then depends on the base edition, and a tablet without that edition draws blanks where unchanged tiles belong (G1,
  G2). The field trial showed this with edition 16 and the forest tile from edition 6.

## Consequences

Positive:

- A lost or deleted edition never makes another exported file unreadable, because no file depends on another.

Negative:

- Every exported file repeats the tiles that did not change since the previous edition. The trial park produced a file
  of about 38 MiB, most of it unchanged tiles. We accept this because crews take a small set of maps per trip and the
  tablets have room for that set.
- If neighboring parks join and crews need the whole district on one trip, the repeated tiles may exceed the room on
  the tablets. This is a proposed trigger to review the decision, and the team has not agreed to it.
```

**Message to the user**

I wrote the record as `Proposed`, in the default location `docs/adr/` as number 0001, because the editor has no ADRs yet. Questions:

1. Who owns this ADR, and who approves it? I left `<owner account>` and a role placeholder in the metadata rather than guess. The record stays `Proposed` until the team signs off. I'll add the Date heading when it is accepted.
2. Do any exported files in the old format (base edition number plus changed tiles) exist outside the trial? If they do, the record needs a rule or an open point for how the import treats them. I added neither, because the notes don't say.
3. Is the revisit trigger in **Negative** one the team wants? It is my proposal. Tell me the tablet storage budget and the expected district size, and I can name a concrete threshold.

I left out these items on purpose:

- **Tile sharing.** The editor *may* share tiles within a file. That is a permission, and no change could fail it, so it is not a rule. If you want deduplication required, say so and I'll add it as a rule.
- **Row order.** The first exporter wrote tiles in row order to simplify debugging. That describes what the code happens to do, so it has no rule.
- **The edition 6 and 16 mix-up.** The notes say the number fix is done, so it needs no rule or issue.
- **Confirmation.** The notes name no existing check. Once a test exists that imports a file from a directory holding only that file, I'll add it for R2.

I did not add a reading guide or an `AGENTS.md` paragraph. A guide would commit the team to ending every code change with `Implements` and `Defers` trailers. Tell me if you want that.
