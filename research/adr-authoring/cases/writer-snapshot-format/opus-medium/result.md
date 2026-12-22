**File:** `docs/adr/0001-self-contained-trail-map-export.md`

```markdown
# Export each trail map edition as a file that holds every tile the edition draws

## Status

Proposed

## Context

The field guide editor exports a trail map to a single file, and the export and import code lives in the archive
module. A ranger opens a saved edition offline, sometimes months after the map team has deleted earlier editions.

The first exporter wrote a base edition number and the tiles that changed since that base edition. Two field trials
tested it:

- On April 3, the trial opened the wrong map because the exporter confused editions 6 and 16. That was an
  implementation error in how the exporter wrote the edition number.
- On April 5, after the number was fixed, the trial passed on a tablet that held both editions. A second tablet
  received only edition 16. It showed the new bridge and left the surrounding forest blank, because the forest tile
  last changed in edition 6.

On April 12, the export of the park used for the trial measured 38 MiB, and unchanged tiles made up most of it. Field
crews take a small set of maps on one supply trip, and the tablets have room for that set.

### Goals

- **G1**. A ranger can open any saved edition offline, after the map team has deleted earlier editions.
- **G2**. The maps a crew takes on one supply trip fit on a tablet.

## Decision

We will export each edition as a file that holds every tile needed to draw that edition, so that the file opens
without any other edition.

### Terms

- **tile of an edition**: a tile that the editor draws when it shows that edition, whichever edition last changed it.

### Rules

#### Exported files

- **R1** (`archive`). When the importer opens an exported file on a tablet that holds no other edition and no other
  exported file, it draws every tile of the file's edition with the content that the edition has.

### Implementation notes

Adds no requirement. The exporter writes every tile of the edition into the file. A tile that appears at several
positions of the map can be stored once in the file and referenced from each position. A test for R1 can export
edition 16 of the trial park, import it into an empty store, and compare the drawn tiles with those the editor draws for
edition 16, including the forest tile that last changed in edition 6.

### Justification

A file that holds every tile of its edition opens after the map team deletes earlier editions, so the ranger needs only
the requested edition (G1, R1). Sharing a tile within one file keeps that property and stores repeated tiles once. The
larger file still fits the maps that a crew takes on one supply trip (G2).

### Alternatives considered

- **A1. Write a base edition number and only the tiles that changed since that base edition.** Rejected by R1. The
  April 3 failure came from an implementation error, but the objection remains after the fix. On April 5, with the
  edition number fixed, a tablet that received only edition 16 drew the new bridge and left the forest blank, because
  the forest tile last changed in edition 6. A delta file needs its base edition on the tablet, and the map team may
  already have deleted that edition (G1).

## Consequences

Positive:

- An exported file refers to no other edition, so a wrong base edition number can no longer make the importer draw the
  wrong map.

Negative:

- Files are larger. The export of the trial park measured 38 MiB, and unchanged tiles made up most of it. The team
  accepts this cost because the tablets have room for the small set of maps that a crew takes on one supply trip (G2).
  When neighboring parks join the program, crews may need the whole district on one trip. As a proposal of this record,
  not a recorded agreement: measure the exports for the district against the space on the tablets then, and review
  this decision if they do not fit.
```

---

I wrote the record as `Proposed`. It needs the team's sign-off before it can be `Accepted`. It has no open points.

What I left out and why:

- **Row order of the tiles.** The first exporter wrote tiles in row order to make debugging easier. That describes how the code works today and isn't a decision. If someone changed the order and kept every tile in the file, the decision would still hold, so I wrote no rule for it.
- **Confirmation.** No check exists yet, so I left that section out. The implementation notes suggest a test for R1. Once that test exists, add it under **Confirmation**, which an accepted record is still allowed to gain.
- **Review condition.** The notes don't say what should trigger a review once the whole district is needed. The condition in **Negative** is my proposal and is labeled that way.

Questions:

1. Does the exported file need to name its own edition number, for example so a ranger can pick the right file from several on a tablet? If the team decided that, it should be a rule. Right now the record doesn't cover it.
2. This repository has no guide for its records. With a guide, every change under the archive module would have to end its commit message and pull request description with `Implements:` and `Defers:` trailers that cite rules. Do you want me to add one, or should records stay without it for now?
