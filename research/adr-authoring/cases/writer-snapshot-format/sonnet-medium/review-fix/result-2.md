**File:** `docs/adr/0001-export-every-needed-tile-in-each-trail-map-file.md`

````markdown
# Write every tile needed to draw an edition into its export file

## Status

Proposed

### Owner

`<owner account>`

### Participants and approvers

- `<role>`, `<account>`: approves R1 and R2.

## Context

The field guide editor exports a trail map to a single file. A ranger opens a saved edition offline, sometimes months
after the map team has deleted earlier editions.

The first exporter wrote a base edition number and the tiles that changed since that edition. The field trial showed
two problems with it:

- The exporter confused editions 6 and 16, so the trial opened the wrong map. A fix to the edition number removed this
  problem.
- With the number fixed, one tablet held editions 6 and 16, and the trial passed. A second tablet received only
  edition 16. It showed the new bridge and left the surrounding forest blank, because the forest tile had last changed
  in edition 6.

The park used for the trial produced a file of 38 MiB (39845888 bytes), and most of those bytes are unchanged tiles.
Field crews take a small set of maps on one supply trip, and the tablets have room for that set. If neighboring parks
join the program, crews may need the maps of a whole district on one trip.

### Goals

- **G1**. A ranger can open any saved edition from its file alone, offline, whatever the map team has deleted since.
- **G2**. The files of the maps for one supply trip fit on a tablet.

## Decision

We will write every tile needed to draw an edition into that edition's export file, so that a ranger can take the file
of just the requested edition.

### Terms

- **edition**: one numbered version of a trail map.
- **needed tile**: a tile that drawing the map of an edition reads, including a tile that last changed in an earlier
  edition.
- **export file**: the single file that the archive module writes for one edition.

### Rules

#### Export and import

- **R1** (`archive`). An export file of an edition contains every needed tile of that edition.
- **R2** (`archive`). The import of an export file draws the edition from that file alone, and reads no other file and
  no other saved edition.

### Implementation notes

Adds no requirement. The exporter may store each distinct tile once in the file and refer to it from every place that
uses it. The order in which the exporter writes tiles is free. A test for R1 and R2 can export an edition whose forest
tile last changed in an earlier edition, delete the earlier editions, import the file into an empty store, and compare
the drawn map with the original.

### Justification

An edition that depends on tiles stored elsewhere cannot be opened once those tiles are deleted, so the file carries
all of them (R1, R2, G1). The trial showed the failure: edition 16 alone left the forest blank.

The cost is file size. A park of the trial's size produces 38 MiB (39845888 bytes). The tablets have room for the small
set of maps a crew takes on one trip, so the team accepted this cost (G2).

### Alternatives considered

- **A1. Write a base edition number and the changed tiles.** Rejected by R1 and R2. The first exporter did this. The
  trial first failed because the exporter confused editions 6 and 16. With the edition number corrected, the trial
  passed only while the tablet held both editions. A tablet that received only edition 16 drew a blank forest, because
  the tile last changed in edition 6. The base edition is also the one the map team may have deleted, so correcting the
  number does not remove the objection (G1).

## Consequences

Negative:

- An export file holds the tiles that did not change since earlier editions, so it is larger than a file of changed
  tiles alone. The trial park's file is 38 MiB (39845888 bytes), and most of it is unchanged tiles. The team accepts
  this cost because the tablets have room for the set of maps a crew takes on one trip (G2). We propose reviewing the
  decision if neighboring parks join and crews need a district's maps on one trip, because the set may then no longer
  fit on a tablet.
````

**Message to the user**

I wrote one record, `Proposed`, using the default location and the full template, since the repository has no ADRs. I left out the Date heading until the team accepts it, and I added no reading guide or `AGENTS.md` paragraph.

Questions:

1. Who owns the record, and who approves it? `Owner` and `Participants and approvers` hold placeholders. Give me the GitHub accounts and I will fill them in.
2. Is `archive` the layer name you want on the rules? I took it from "the archive module", and the repository has no guide that names layers.
3. Must the importer still open files from the first exporter, which carry a base edition and changed tiles? R2 says nothing about them. If they must open, that is a separate decision, and I would write it as its own rule or record.

What I left out and why:

- **Row order of tiles.** It is how the first exporter happens to write the file, so it gets no rule. Implementation notes say the order is free.
- **Tile sharing within the file.** The notes allow it, but no rule limits it. It appears in Implementation notes only.
- **The 6/16 edition-number confusion.** It was a bug in the old exporter, and it is fixed. It appears only as history in Context and in A1.
- **A size limit.** The notes give no limit, so I invented none. The size cost is under Negative, with a review condition marked as my proposal.

Confirmation has no entries, because no check exists yet. The test described in Implementation notes would give R1 and R2 one. When it lands, add it under Confirmation.
