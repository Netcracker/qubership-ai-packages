**File:** `docs/adr/0001-self-contained-trail-map-export.md`

```markdown
# Export each edition of the trail map as a file that holds every tile needed to draw it

## Status

Proposed

### Owner

<owner>

### Participants and approvers

- <role>, <account>: approves R1 and R2.

## Context

The field guide editor exports one edition of a trail map to a single file. The archive module holds the export and
import code. A ranger can open any saved edition offline, months after the map team deleted the earlier editions.

The first exporter wrote a base edition number and the tiles that changed since that edition. In the first field
trial, the tablet opened the wrong map because the exporter mixed up editions 6 and 16. After the edition number was
fixed, the trial passed on a tablet that held both editions. A second tablet received only edition 16. It showed the
new bridge, but the forest around the bridge was blank. The forest tile last changed in edition 6.

## Decision

We will make each exported file self-contained. A ranger can then open an edition from its own file, with no other
edition on the tablet.

### Terms

- **edition**: one saved version of the trail map, identified by its edition number.
- **exported file**: the file that the exporter writes for one edition.
- **tile needed to draw an edition**: any tile that the editor draws at a position of that edition's map. This
  includes a tile that last changed in an earlier edition.

### Rules

#### Export

- **R1** (`archive`). An exported file contains every tile needed to draw its edition.

#### Import

- **R2** (`archive`). The importer loads an edition only from that edition's exported file. It reads no tile from
  another exported file, from an edition already stored on the device, or over the network.

### Implementation notes

Adds no requirement. The exporter can store a tile once and refer to it from every position in the edition where the
tile appears. A useful test imports each exported file into a store that holds no other edition, then compares the
result with the editor's drawing of the same edition.

### Justification

Rangers open editions months after the map team deleted the earlier editions. A file that depends on a base edition
can't be drawn once that edition is gone (R1). In the field trial, the tablet that held both editions drew the forest
from edition 6. That hid the missing tile, and only the tablet that held just edition 16 showed the gap. An importer
that reads only the file being opened can't fill a missing tile from another edition, so the gap shows up in any test
(R2).

### Alternatives considered

- **A1. Export the changed tiles together with a base edition number.** Rejected by R1. This was the first exporter's
  design, and this record reverses it. Fixing the mix-up of editions 6 and 16 didn't make the design acceptable: with
  the right number, a tablet that held only edition 16 still showed a blank forest, because the forest tile was in
  edition 6.

## Consequences

Negative:

- Each exported file repeats the tiles that its edition shares with earlier editions. The trial park produced a 38 MiB
  file, and most of those bytes are unchanged tiles. Field crews take a small set of maps on one supply trip, and the
  tablets have room for that set.
- Proposed review condition, not yet agreed by the team: when neighboring parks join the program, crews may need the
  whole district on one trip. Measure whether the district's exported files fit on a tablet before that happens, and
  revisit this record if they don't.
```

---

I wrote the ADR above. Status is `Proposed` and it has no open points. Before it can be accepted I need a few answers:

1. **Owner and approvers:** who owns this record, and who approves R1 and R2? I left visible placeholders for now.
2. **District review condition:** has the team agreed to revisit this decision when neighboring parks join? If so, I'll remove "Proposed review condition, not yet agreed by the team." If not, should I keep it as a proposal or drop it?
3. **One edition per file:** the record assumes each exported file holds exactly one edition. Is that right?

Things I left out, and why:

- **Row order:** writing tiles in row order is a debugging convenience in the exporter. It doesn't decide anything about the format, so it has no rule.
- **The edition-number mix-up:** that bug has been fixed and is a defect, not a decision. It appears only as background to A1.
- **Repository reading guide:** I didn't add one. A guide would require every change to the archive module to end its commit message and pull request description with `Implements:`/`Defers:` lines that list the record's rules. Tell me if you want that.
