**Path:** `docs/adr/0001-self-contained-edition-export.md`

```markdown
# Write every tile needed to draw an edition into its exported file

## Status

Proposed

## Context

The field guide editor exports a trail map to a single file. A ranger opens a saved edition offline, months after the
map team has deleted earlier editions. The export and import code lives in the archive module. The editor has no
earlier ADRs.

The first exporter wrote a base edition number and the tiles that changed since that edition. A field trial showed two
problems with it:

- The exporter confused editions 6 and 16, and the trial opened the wrong map. A fix to the number made the trial pass
  while both editions were on the tablet.
- A second tablet received only edition 16. It showed the new bridge and left the surrounding forest blank, because
  the forest tile had last changed in edition 6.

The park used for the trial produced a 38 MiB file with full tile storage, and most of those bytes are unchanged
tiles. Field crews take a small set of maps on one supply trip, and the tablets have room for that set. If neighboring
parks join the program, crews may need the whole district on one trip.

### Goals

- **G1**. A ranger can open any saved edition offline after the map team has deleted earlier editions.
- **G2**. A ranger can take just the requested edition.
- **G3**. A crew's set of maps for one trip fits on its tablets.

## Decision

We will write every tile needed to draw an edition into that edition's exported file, so that a ranger can open the
file without any other file or edition.

### Terms

- **exported file**: the single file the editor writes for one edition.
- **tile needed to draw an edition**: a tile the editor draws when it renders that edition's map, whichever edition
  last changed the tile.

### Rules

#### Contents of an exported file

- **R1** (`archive`). The exporter writes every tile needed to draw an edition into the exported file of that edition,
  including each tile that last changed in an earlier edition.
- **R2** (`archive`). The importer draws an edition from its exported file alone. It reads no other file and needs no
  other edition on the device.

### Implementation notes

Adds no requirement. The exporter may store a tile once and refer to it from several places in the same file, which
reduces the size without breaking R1. A test can export an edition whose tiles last changed in several earlier
editions, delete those editions, and import the file on its own.

### Justification

A file that holds all of its tiles opens correctly on a tablet that has no other edition (R1, R2, G1). The ranger
copies one file and nothing else (G2).

### Alternatives considered

- **A1. Write a base edition number and only the tiles that changed since it.** This was the first exporter. R1 and R2
  reject it. The trial first failed because the exporter confused editions 6 and 16. With that number fixed, the
  trial passed only while both editions were on the tablet. A tablet that received only edition 16 showed the new
  bridge and a blank forest, so the objection survives the fix (G1, G2).

## Consequences

Positive:

- An edition file stays usable after the map team deletes the editions it was derived from.

Negative:

- Each file repeats the tiles that did not change since the previous edition. The trial park produces a 38 MiB file,
  and most of those bytes are unchanged tiles. The team accepts this because the tablets have room for the set of
  maps a crew takes on one trip (G3).
- A crew that needs a whole district on one trip may exceed the tablet storage once neighboring parks join. This
  record does not set a size limit. Proposed review condition: revisit the decision if a district-wide set of files
  no longer fits on the tablets.
```

**Message to you**

I assumed the default location and name, since the editor has no ADRs. I also set the status to `Proposed`.

I left out the following, on purpose:
- **Row order of tiles.** It is a debugging convenience of the first exporter, so it describes the code and doesn't record a decision.
- **Sharing tiles within a file.** It is permitted, not required. I mention it in Implementation notes only.
- **A size limit.** The notes give 38 MiB as a measurement, not an agreed limit. It sits in Context and Negative.
- **Confirmation.** No check exists yet, so I named none. The Implementation notes suggest a test, and its entry can be added when the test lands.
- **Owner and Participants headings.** The repository has no records that use them.

Questions:
1. Is the review condition in Negative acceptable? I labeled it as my proposal, because your notes record the district-wide concern but no agreed trigger.
2. Who approves this record? Once they sign off, set the status to `Accepted` and add the Date heading.
3. Do you want to add a guide that maps the archive layer to its paths, so changes carry `Implements` trailers? It commits the team to those trailers on every change to that code. Without a guide, no change owes them.
