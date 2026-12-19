**File:** `docs/adr/0001-export-each-map-edition-as-a-self-contained-file.md`

```markdown
# Export each trail map edition as a file that holds every tile needed to draw it

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <role>, <GitHub account>: approves R1 and R2.

## Context

The field guide editor exports one edition of a trail map to a single file, and the code that exports and imports
these files lives in the `archive` module. A ranger opens a saved edition offline, sometimes months after it was saved.
By then the map team may have deleted earlier editions.

The first exporter wrote a base edition number and the tiles that changed since that edition. Two field trials tested
it:

- On April 3, the trial opened the wrong map, because the exporter confused editions 6 and 16.
- On April 5, after the edition number was fixed, the trial passed on a tablet that held both editions. A second
  tablet held only edition 16. It drew the new bridge from edition 16 but left the surrounding forest blank, because
  the forest tile last changed in edition 6.

Field crews load a small set of maps on each supply trip, and the tablets have room for that set. When neighboring
parks join the program, crews may need the maps of the whole district on one trip.

### Goals

- **G1**. A ranger can open any saved edition offline when the tablet holds only the file of that edition.

## Decision

We will make each exported file hold every tile needed to draw its edition, so that the file opens with no other
edition present.

### Terms

- **exported file**: the single file that the editor's export writes for one edition of a trail map.
- **tile of an edition**: a tile that the map of that edition shows, whatever edition last changed the tile.

### Rules

#### Export

- **R1** (`archive`). The export writes every tile of an edition into the exported file of that edition, including
  each tile that last changed in an earlier edition.

#### Import

- **R2** (`archive`). The import draws the map of an edition from the exported file of that edition alone. It reads
  no other exported file and no other edition stored on the tablet.

### Implementation notes

Adds no requirement. A tile that the map shows at several positions can be stored once in the exported file and
referenced from each position. Test an import on a device or in a directory that holds only the requested exported
file. The April 5 trial passed on a tablet that also held edition 6, and so it did not detect the missing forest tile.

### Justification

The map team deletes earlier editions, and a ranger opens a saved edition offline months later. A file that depends
on another edition then cannot be drawn in full. A file that holds every tile of its edition can be drawn with no
other edition on the tablet (R1, R2) (G1).

### Alternatives considered

- **A1. Export a base edition number and only the tiles that changed since that edition.** Rejected by R1. The first
  exporter used this design, and this record reverses it. The April 3 failure came from an exporter error that
  confused editions 6 and 16, and fixing that error did not make the design acceptable. On April 5, with the number
  fixed, a tablet that held only edition 16 drew the new bridge and left the forest blank, because the forest tile
  last changed in edition 6. Once the map team deletes the base edition, no tablet can draw a map exported this way.

## Consequences

Positive:

- The map team can delete an edition without checking which saved editions still depend on it.

Negative:

- Each exported file repeats every unchanged tile of its edition. Measured: the file for the park used in the trial
  is 38 MiB, and most of those bytes are unchanged tiles. The tablets have room for the set of maps that a crew loads
  for one supply trip, so the team accepts this size in exchange for maps that open offline with no other edition (R1).
- Proposed review condition, not recorded as agreed: when neighboring parks join the program and crews need the
  maps of the whole district on one trip, check whether those exported files still fit on a tablet.
```

---

I've drafted ADR-0001 as `Proposed`, in the default `docs/adr/` directory, because the editor has no ADRs yet. It has two numbered rules: R1 covers export and R2 covers import.

**Left out of the record:**
- **Row order.** The note that the first exporter writes tiles in row order to simplify debugging describes how the code works today. It doesn't follow from this decision, so I didn't make it a rule. If the import or another program relies on that order, it is part of the file format and needs its own record. Does anything rely on it?
- **Tile sharing within a file.** You allow this, and no rule forbids it. I mention it only under Implementation notes, which adds no requirement.
- **The April 3 mix-up of editions 6 and 16.** This was an exporter bug, not a decision. The record uses it only as evidence about the rejected base-plus-changes design.

**Questions:**
1. **Owner and approvers.** Who owns this ADR, and who approves it? I left placeholders under Owner and under Participants and approvers.
2. **Missing tiles on import.** On April 5 the tablet drew a blank forest and didn't flag a problem, so a ranger could trust an incomplete map. Should the import stop and name the missing tile when an exported file lacks a tile of its edition? If so, I'll add that as R3.
3. **Review condition.** The Negative section proposes reviewing the decision when neighboring parks join and crews need the whole district on one trip. The notes don't say the team agreed to this, so it's marked as my proposal. Should it stand as written, or be dropped?
4. **Page of limits.** The 38 MiB file size is recorded only as a measured cost, not as a limit. If tablet storage turns into a hard constraint, I suggest recording the file-size limit on a page of limits for the export format.
