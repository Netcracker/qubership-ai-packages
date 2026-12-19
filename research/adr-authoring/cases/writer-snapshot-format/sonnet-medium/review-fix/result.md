Path: `docs/adr/0001-self-contained-edition-export.md`

```markdown
# Store every tile of an edition in its exported file

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <role>, <GitHub account>: <what they approve>

## Context

A field guide editor exports a trail map to a single file. A ranger opens a saved edition offline, months after the map
team has deleted earlier editions. The export and import code lives in the archive module.

The first exporter wrote a base edition number and the tiles that changed since that edition. In the field trial, a
tablet that held both editions showed the map correctly. A second tablet received only edition 16. It showed the new
bridge and left the surrounding forest blank. The forest tile had last changed in edition 6, and the file did not
contain it.

The park used for the trial produced a 38 MiB file, and most of those bytes are unchanged tiles. Field crews carry a
small set of maps on one supply trip, and the tablets have room for that set. If neighboring parks join the program,
crews may need the whole district on one trip.

### Goals

- **G1**. A ranger can open any saved edition offline after the map team has deleted earlier editions.
- **G2**. A ranger can take just the edition they need.
- **G3**. The maps a crew carries on one trip fit in the storage of the tablets.

## Decision

We will make each exported file self-contained: it holds every tile needed to draw the one edition it exports, so a
ranger can open it without any other edition.

### Terms

- **edition**: one saved version of the trail map, identified by its edition number.
- **exported file**: the single file the editor writes when it exports one edition.
- **tile of an edition**: a map tile that the edition draws, including a tile whose content last changed in an earlier
  edition.

### Rules

#### Content of the exported file

- **R1** (`archive`). An exported file contains the content of every tile of the edition it exports, including each
  tile that last changed in an earlier edition. A tile that the edition uses at several positions may be stored once.
- **R2** (`archive`). Importing an exported file reads that file alone: the import opens no other file and no other
  edition, and it draws every tile of the edition.

### Implementation notes

Adds no requirement. Store each distinct tile once in the file and let every position that uses it refer to that copy.
This keeps the file smaller and still meets R1.

### Justification

Each exported file holds every tile of its edition (R1), so a ranger who has only that file sees the whole map. This
holds even for a tile that last changed in an earlier edition that the map team has since deleted (R2, G1, G2). R1
lets the editor store a repeated tile once, which limits the file size without making the file depend on another one
(G3).

### Alternatives considered

- **A1. Write a base edition number and the changed tiles, and read every other tile from the base edition.** Rejected
  by R1 and R2. In the field trial, the tablet that received only edition 16 showed the new bridge and a blank forest,
  because the forest tile last changed in edition 6. The exporter had confused editions 6 and 16, and the trial was
  repeated after that number was fixed. The blank forest appeared after the fix, so the objection does not depend on
  that error. The design also needs the base edition to be present, and the map team deletes earlier editions (G1,
  G2). Its files would be smaller (G3).

## Consequences

Negative:

- An exported file repeats every tile that did not change since an earlier edition, so a tablet that holds several
  editions of one park stores those tiles once per edition. The trial park produced a 38 MiB file, and most of those
  bytes are unchanged tiles. This cost buys R1 and R2. It is acceptable while crews carry a small set of maps that fits
  on the tablets (G3).
- If neighboring parks join the program and crews need the whole district on one trip, the files may no longer fit on
  the tablets. That case should prompt a review of this decision.

## Open points

- **O1.** The record assumes that no file in the first exporter's format (a base edition number and the changed tiles)
  exists outside the field trial, so no rule makes the import read such a file. If such files exist, the options are to
  add a rule that the import reads them or to leave them unreadable. The owner decides. This affects R2.
```

Message to you:

- **Owner and approvers:** I left placeholders. Please give me the GitHub accounts and what each person approves. The status is `Proposed`. It can become `Accepted`, with the Date heading added, once the team signs off and O1 is answered.
- **O1:** Do any exported files in the old format (base edition plus changed tiles) exist outside the field trial? If they do, the import needs a rule for them.
- **Left out on purpose:**
  - **Tile order:** Writing tiles in row order was a debugging convenience, so it is the implementer's choice and gets no rule.
  - **Edition 6 and 16 mix-up:** This is a defect, not a decision. The notes say it was fixed on April 5, so I proposed no issue. If the fix has not merged, open a Bug titled "Exporter confuses edition numbers 6 and 16". It should name the contract it breaks: an edition number identifies exactly one edition.
- **Confirmation:** I left this section out because no checks exist yet. Two tests would fit, and I'd add them once they exist:
  - **R1:** An export test that inspects a file for a tile last changed in an earlier edition.
  - **R2:** An import test that opens one exported file with no other file present.
- **Layers:** There is no repository guide, so I used the single layer name `archive` from your notes. If you add a guide with layers, adjust the tags.
- **Review condition:** The condition in the second Negative bullet comes from your April 12 note about the whole district on one trip. I wrote no size threshold, because the notes give no tablet capacity.
