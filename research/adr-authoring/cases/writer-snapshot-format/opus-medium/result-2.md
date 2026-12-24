**File: `docs/adr/0001-store-every-needed-tile-in-the-exported-map.md`**

```markdown
# Store every tile needed to draw a map edition in its exported file

## Status

Proposed

## Context

The editor exports a trail map to a single file. A ranger can open any saved edition offline, months after the map team
has deleted earlier editions. The tablet may hold only the edition that the ranger asked for.

The park used for the field trial produces a 38 MiB file with every tile included. Most of those bytes are tiles that
did not change since the previous edition. Field crews take a small set of maps on one supply trip, and the tablets have
room for that set.

## Decision

We will store every tile needed to draw an edition in the file exported for that edition, including tiles that did not
change in it.

### Terms

- **edition**: one saved version of a trail map.
- **needed tile**: a tile that the map shows in the exported edition, whichever edition last changed that tile.

### Rules

- **R1** (`archive`). Exporting an edition writes the content of every needed tile into the exported file. A tile that
  appears in several places on the map may be stored once in that file.
- **R2** (`archive`). Importing an exported file takes every needed tile from that file alone, without reading another
  edition, another file, or the network.

### Implementation notes

Adds no requirement. A useful test exports an edition that contains a tile last changed in an earlier edition, then
imports the file offline into an empty store and compares every tile with the exported edition.

### Alternatives considered

- **A1. Store a base edition number and only the changed tiles.** R1 forbids this earlier exporter format. In the field
  trial, a tablet that received only edition 16 showed the new bridge but left the surrounding forest blank, because the
  forest tile had last changed in edition 6. The exporter already wrote the correct base edition number by then. The
  format works only while the tablet also holds the earlier edition.

## Consequences

Positive:

- The map team can delete earlier editions without checking which exported files depend on them.

Negative:

- Each exported file repeats the unchanged tiles of earlier editions (R1), so a set of maps takes more tablet space and
  longer to copy. The team accepts this cost because the set for one supply trip fits on the tablets. The 38 MiB file is
  a measurement from one park, not a size limit. Proposed review condition: revisit this decision if neighboring parks
  join the program and crews need the whole district on one trip.
```

**Message to the user**

I drafted the first ADR, using `docs/adr/` and number 0001 because the editor has no existing records. The main choice is that each exported file contains every tile needed to draw its edition.

I left two details from the notes out of the record:

- **Row order of tiles:** the first exporter used it to simplify debugging, and nothing in the notes makes it part of the file format. The implementer can choose any order.
- **The mix-up of editions 6 and 16:** it was an exporter error that was fixed. The forest tile was still missing after the fix, so the ADR gives that as the reason for rejecting the earlier format.

The review condition about the whole district is my proposal. The notes mention the possible need, but no agreement to revisit the decision.

Questions:

1. Has the team signed off on this decision, and on what date? The notes give April 9 without a year. I kept the status `Proposed` until you confirm. For acceptance, change it to `Accepted` and add the date.
2. Do you agree with the proposed review condition, or is there a specific district size or tablet capacity that should trigger the review?
3. Are any files from the first exporter still in use? If so, should import reject a file that lacks a needed tile and name that tile? The trial showed a blank area instead, which a ranger could miss. The notes do not settle this, so I did not add a rule.
