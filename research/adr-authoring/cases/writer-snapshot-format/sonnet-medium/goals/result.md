**Path:** `docs/adr/0001-store-every-needed-tile-in-each-exported-edition.md`

```markdown
# Store every tile needed to draw an edition in that edition's exported file

## Status

Proposed

### Owner

<owner GitHub account>

### Participants and approvers

- <role, account, and what they approve>

## Context

The field guide editor exports a trail map to a single file. A ranger opens a saved edition offline, sometimes months
after the map team deleted earlier editions. The export and import code lives in the archive module. The repository has
no earlier ADRs.

The first exporter wrote a base edition number and the tiles that changed since that edition. The field trial showed
two failures with that format:

- The exporter confused editions 6 and 16, and the trial opened the wrong map. A fix to the number resolved this.
- After the fix, the trial passed with both editions on the tablet. A second tablet received only edition 16. It showed
  the new bridge and left the surrounding forest blank, because the forest tile had last changed in edition 6.

The park used for the trial produced a file of about 38 MiB. Most of those bytes are unchanged tiles. Field crews take
a small set of maps on one supply trip, and the tablets have room for that set. When neighboring parks join the program,
crews may need the whole district on one trip.

### Goals

- **G1**. A ranger opens any saved edition offline, after the map team has deleted earlier editions.
- **G2**. A ranger takes only the requested edition to a tablet.
- **G3**. The set of maps a crew takes on one trip fits on its tablets.

## Decision

We will write every tile needed to draw an edition into that edition's exported file, so that the file opens without
any other edition. The exporter may still store a tile once and share it within the file.

### Terms

- **edition**: a saved, numbered version of a trail map.
- **exported file**: the single file that the export writes for one edition.
- **needed tile** of an edition: a tile that the map shows in that edition, with the content it has in that edition,
  including a tile whose content last changed in an earlier edition.

### Rules

#### Export and import

- **R1** (`archive`). The exporter writes every needed tile of an edition into the exported file of that edition.
- **R2** (`archive`). The importer draws the map of an edition from its exported file alone. It reads no other file, and
  it works when no other edition exists on the device.

### Implementation notes

Adds no requirement. A regression test can export an edition that contains a tile last changed in an earlier edition,
such as edition 16 with a forest tile from edition 6. It then imports the file on its own and compares the drawn map
with the editor's map of that edition.

### Justification

A ranger who has only one edition can still see the whole map, and no deleted edition can break a file (R1, R2; G1,
G2). The fix to the edition number in the delta format made the trial pass only while both editions were on the tablet.
The second tablet showed that the format itself depends on earlier editions.

### Alternatives considered

- **A1. Write a base edition number and only the tiles that changed since that edition.** Rejected by R1 and R2. A
  tablet that holds only edition 16 draws a blank forest, because the tile lives in edition 6. The file also stops
  working once the map team deletes the base edition (G1), and a ranger has to carry more than the requested edition
  (G2). The mix-up of editions 6 and 16 was a bug in the exporter. Fixing it did not remove these failures.

## Consequences

Positive:

- A file stays valid for as long as it exists, whatever the map team deletes.

Negative:

- Each file repeats the tiles that did not change since earlier editions. The trial park produced about 38 MiB, mostly
  unchanged tiles. The team accepted this because the tablets have room for the small set of maps a crew takes on one
  trip (G3).
- If neighboring parks join and crews need the whole district on one trip, the files may no longer fit on the tablets.
  This decision should then be reviewed. This trigger is a proposal, and the team has not agreed to it.
```

**Message to you**

I wrote one record, with status `Proposed`.

Questions:

1. Who owns the ADR, and who approves it? I left placeholders for the owner and the approvers.
2. Should I add a reading guide in `docs/adr/README.md`, with the layer map and the `Implements` and `Defers` trailers? Adding one commits the team to ending every commit message and pull request description with those trailers for code under the mapped paths. I did not add it. I used `archive` as the layer name because it is the module named in your notes.
3. Is "about 38 MiB" accurate enough? Your notes give no exact byte count, so I did not invent one.

What I left out, and why:

- **Tile order:** the first exporter wrote tiles in row order to simplify debugging. That describes what the code does and no one decided it, so it has no rule. Tell me if the team wants the order fixed, and I will add a rule.
- **Sharing tiles within a file:** your notes say the editor "may" do this. It is a permission that no check can fail, so it appears in the Decision sentence and has no rule.
- **Confirmation:** I know of no existing test, so the record has no Confirmation section. The regression test I describe under Implementation notes can be added there when it exists.
- **Date:** I left the Date heading out. Add it when the team accepts the record.

The review trigger in Negative, which concerns the whole-district case, is my proposal and not a team agreement. Confirm it or delete it before acceptance.
