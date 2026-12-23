**File:** `docs/adr/0001-self-contained-edition-export.md`

```markdown
# Export each trail map edition as a self-contained file

## Status

Proposed

## Context

The field guide editor exports a trail map to a single file. A ranger opens a saved edition offline, months after the
map team has deleted earlier editions. The archive module holds the export and import code. The repository has no
earlier ADRs.

The first exporter wrote a base edition number and the tiles that changed since that edition. Two field trials
tested it:

- The first trial opened the wrong map because the exporter confused editions 6 and 16. That mix-up was corrected.
- With the number corrected, the trial passed on a tablet that held both editions. A second tablet received only
  edition 16. It showed the new bridge and left the surrounding forest blank, because the forest tile had last changed
  in edition 6.

The park used for the trial produced a file of about 38 MiB, and most of those bytes are unchanged tiles. Field crews
take a small set of maps on one supply trip, and the tablets have room for that set. When neighboring parks join the
program, crews may need the whole district on one trip.

### Goals

- **G1**. A ranger can open any saved edition offline, with no other edition present.
- **G2**. The maps a crew takes on one supply trip fit on its tablets.

## Decision

We will export each edition as one file that stores every tile needed to draw that edition, so that the file opens
without any other edition.

### Terms

- **edition**: one numbered version of a trail map.
- **edition tile set**: every tile that the map of an edition draws, including a tile that an earlier edition last
  changed.
- **exported file**: the single file that the editor writes when it exports one edition.

### Rules

#### Export and import

- **R1** (`archive`). The export writes every tile of the edition tile set of the requested edition into the exported
  file.
- **R2** (`archive`). The import draws every tile of the edition tile set from an exported file when no other exported
  file and no other edition is present on the device.

### Implementation notes

Adds no requirement. The editor may store a tile once and use it at several places in the file. The order of tiles in
the file is the implementation's choice.

### Justification

R1 and R2 give a ranger a complete map from one file after the map team has deleted earlier editions (G1). The
second tablet of the field trial shows what a file without R1 produces.

### Alternatives considered

- **A1. Write a base edition number and the tiles changed since that edition.** Rejected by R1 and R2. The trial
  that confused editions 6 and 16 was rerun after the number was corrected. It passed only on the tablet that held
  both editions. On a tablet with edition 16 alone, the forest tile last changed in edition 6 was missing, so the map
  showed the new bridge in a blank forest. The number fix therefore did not remove the objection, which is that the
  file depends on another edition (G1). The design is smaller than R1 requires (G2).

## Consequences

Positive:

- Deleting an earlier edition does not affect any saved later edition.

Negative:

- Each file repeats the tiles that earlier editions already stored. The trial park's file is about 38 MiB, mostly
  unchanged tiles. The cost buys R1 and R2 (G1). The team accepted it because crews carry a small set of maps per
  trip and the tablets have room for it (G2).
- The accepted cost grows with the number of maps per trip. The sources name the point to review: when neighboring
  parks join the program and crews may need the whole district on one trip. A review at that point can check
  whether the set still fits on the tablets.
```

Message to you:

- I wrote one record, with status `Proposed`. Tell me if the team has signed off. I will then set `Accepted` and add the Date heading, which needs the acceptance date.
- The repository has no ADRs and no reading guide. I used `docs/adr/` and the default filename pattern. I tagged both rules `archive` after your module name. Adjust the tag if you later map layers differently.
- I left out **Owner** and **Participants and approvers**, because no records or agent files ask for them.
- I left out **Confirmation**, because the notes name no check yet. Add entries when tests land, for example an export test that compares the file's tiles with the edition tile set, and an import test on a device with no other editions.
- The April 3 mix-up of editions 6 and 16 was an exporter bug. It is in Context as history and has no rule. If the fix has no issue, you may want one for the 6 versus 16 comparison.
- Writing tiles in row order was a debugging convenience, so it is not a rule. Implementation notes leave the order to the implementer.
- "The editor may still share tiles within the file" is a permission, not a requirement. It is in Implementation notes only.
- The 38 MiB figure comes from your notes as a trial result, so I wrote "about". If you have the exact byte count, I can add it.
- Your notes name one review condition: neighboring parks joining and crews needing the whole district on one trip. Negative states it. I did not invent a size threshold. If the team wants one, tell me and I will add it as an open point.
