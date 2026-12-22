**File: `docs/adr/0001-self-contained-edition-export.md`**

```markdown
# Export each edition of a trail map as one file that draws the whole map without any other edition

## Status

Proposed

### Owner

<owner account>

### Participants and approvers

- <role>, <account>: approves R1.

## Context

The field guide editor exports a trail map to a single file, and the archive module holds the export and import code.
A ranger can open any saved edition offline, months after the map team has deleted earlier editions.

The first exporter wrote a base edition number and the tiles that had changed since that base edition. In the field
trial, a tablet that held editions 6 and 16 drew edition 16 correctly. A tablet that received only edition 16 drew the
new bridge but left the surrounding forest blank. The forest tile had last changed in edition 6, which that tablet did
not hold.

On the park used for the trial, an exported file that holds every tile is 38 MiB, and most of those bytes are tiles that
the edition did not change. Field crews take a small set of maps on one supply trip, and the tablets have room for that
set.

## Decision

We will write every tile needed to draw an edition into that edition's exported file, so that a ranger can take only the
edition they need.

### Terms

- **edition**: a saved version of a trail map, identified by its edition number.
- **tile of an edition**: the content of one tile position of the map as that edition draws it, whichever edition last
  changed it. This includes a position that no edition has changed since the first one.
- **exported file**: the single file that the export in the archive module writes for one edition.

### Rules

#### Contents of an exported file

- **R1** (`archive`). The exported file of an edition holds every tile of that edition. The import draws the edition
  from that file alone, on a device that holds no other edition and no other file of the map.

### Implementation notes

Adds no requirement. The file may store a tile once and use it at several tile positions. The order in which the file
stores tiles is the exporter's choice. A test can export the latest edition of the trial park, import it on a device
that holds nothing else, and compare each tile with what the editor draws for that edition.

### Justification

Rangers open an edition months after the map team has deleted earlier editions, and a tablet can receive a single
edition. A tile that last changed in an earlier edition is then missing unless the edition's own file holds it (R1).
The crews' tablets have room for the set of maps that one supply trip takes, so the larger files fit.

### Alternatives considered

- **A1. Write a base edition number and only the tiles changed since that base edition.** Rejected by R1: a device
  without the base edition draws blank tiles wherever a tile last changed in an earlier edition.

## Consequences

Negative:

- Each exported file repeats every tile the edition did not change. On the trial park, this makes the file 38 MiB,
  and most of those bytes are unchanged tiles.
- When neighboring parks join the program, crews may need the whole district on one supply trip. R1 gives no way to
  share tiles across editions or across parks, so a district set may not fit on a tablet. Changing that requires a new
  record.
```

---

The ADR is above. It has one rule, R1: an edition's exported file holds every tile of that edition, and the import draws the map from that file alone.

**What I left out of the rules, and why:**
- **The edition 6 and 16 mix-up from April 3.** That was a bug, and it has been fixed. No decision was needed, so it gets no rule.
- **Writing tiles in row order.** That's how the first exporter happens to work, not a decision. The Implementation notes leave tile order to the exporter.
- **Sharing tiles within one file.** The rule allows it, and the Implementation notes say so. A separate rule would add nothing.

**Questions:**
1. Who owns this ADR, and who approves it? I left placeholders under Owner and Participants.
2. Should the district case (neighboring parks joining) stay as a known cost of this decision, as I wrote it? Or do you want an open point now? An open point would cover a size limit for an exported file, or a district format that shares tiles across editions. If there's a figure for tablet storage or district size, I'd add it to Context.

The status stays `Proposed` until the team signs off.
