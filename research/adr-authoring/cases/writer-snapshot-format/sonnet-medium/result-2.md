**`docs/adr/0001-store-every-needed-tile-in-the-exported-file.md`**

```markdown
# Store every tile needed to draw the map in the exported file

## Status

Proposed

## Context

The field guide editor exports a trail map to a single file. Rangers open saved editions offline, sometimes months after
the map team has deleted earlier editions. The export and import code is in the archive module.

The first exporter wrote a base edition number and the changed tiles. In a trial on April 5, edition 16 opened correctly
on a tablet that also had edition 6. A tablet that received only edition 16 showed the new bridge but left the
surrounding forest blank, because the forest tile had last changed in edition 6.

On April 12, the export of the park used for the trial was 38 MiB, and most of those bytes were unchanged tiles. Field
crews take a small set of maps on one supply trip, and the tablets have room for that set. When neighboring parks join
the program, crews may need the whole district on one trip.

### Goals

- **G1**. A ranger can open any saved edition offline, even after earlier editions are deleted.
- **G2**. A ranger can take only the requested edition.

## Decision

We will make each exported file self-contained by storing in it every tile needed to draw the map.

### Terms

- **needed tile**: a tile required to draw the map of the exported edition, whether it last changed in that edition or in
  an earlier one.

### Rules

#### Export and import

- **R1** (`archive`). The export writes every needed tile into the single exported file. A tile may be shared within that
  file.
- **R2** (`archive`). Opening a file that holds every needed tile works without a network connection and without any
  other exported file or saved edition.

### Implementation notes

Adds no requirement. To exercise the failure seen in the trial, export an edition that has a tile last changed in an
earlier edition. Then open the file offline on a tablet that has no other edition, and check that the tile is drawn.

### Justification

A file that holds all its needed tiles can be opened after the map team deletes earlier editions, and a ranger can carry
it alone (G1, G2, R1, R2). The cost is larger files. The tablets have room for the set of maps that crews take on one
supply trip today.

### Alternatives considered

- **A1. Export a base edition number and only the changed tiles.** The first trial opened the wrong map because the
  exporter confused editions 6 and 16. Fixing that error was not enough: a tablet with only edition 16 still could not
  draw the forest tile from edition 6 (G1, G2). Rejected by R1.

## Consequences

Negative:

- Each exported file carries unchanged tiles that other editions' files may also carry. The trial park's file is 38 MiB,
  mostly unchanged tiles.
- Room for a whole district on one trip is not established. Proposed review trigger: before neighboring parks join the
  program, compare the size of the district's set of maps with the free space on the tablets.
```

---

**Message**

I drafted ADR-0001 as `Proposed`. The notes say the team chose this approach, but not that the record has been signed off.

I left two details out of the rules. The row order of tiles was a debugging convenience in the first exporter, not part of this decision. The confusion between editions 6 and 16 was a bug, so it appears only in the history of the rejected alternative.

Questions:

1. Has the team accepted this decision? If so, on what date? I would then set the status to `Accepted` and add the date.
2. Do any rangers still have files from the first exporter that must keep opening? ADR-0001 R2 does not cover incomplete files. If those files matter, the record needs to say what happens when one is opened.
3. Do you want a reading guide in `docs/adr/README.md`, so that changes can be checked against these rules? It commits the team to ending the commit message and pull request description of changes to mapped code with `Implements` and `Defers` trailers, as applicable. It also needs a short pointer in the repository's agent instructions.
