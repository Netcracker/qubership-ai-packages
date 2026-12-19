`docs/adr/0001-self-contained-trail-map-exports.md`

```markdown
# Make each trail map export self-contained

## Status

Proposed

### Owner

`<owner GitHub account>`

### Participants and approvers

- The map team approver (`<approver GitHub account>`) approves R1 and R2.

## Context

Rangers use tablets offline and may keep a saved trail map for months after the map team deletes earlier editions.

## Decision

We will export each trail map edition as a self-contained file that the archive module can open offline.

### Terms

- An **edition** is a saved version of a trail map, including its tile contents and positions.

### Rules

#### Export and import

- **R1** (`archive`). When the exporter saves a requested edition, it writes one file containing the data for every tile needed to draw that edition, including tiles last changed in earlier editions.
- **R2** (`archive`). When the importer opens an exported edition offline, it reconstructs every tile in its original position using the export file as its sole source of map data.

### Implementation notes

Adds no requirement. The exporter can store one copy of a tile and reference it from multiple positions in the same file. The first exporter wrote tiles in row order to simplify debugging.

### Justification

Deleting an earlier edition leaves a ranger’s saved map usable even when some of its tiles last changed in the deleted edition (R1, R2).

### Alternatives considered

- **A1. Store a base edition number and the changed tiles.** Rejected by R1 and R2. With the correct base edition number, the April 5 trial passed on the tablet with both editions. The tablet with edition 16 alone showed the new bridge but left the surrounding forest blank. The forest tile last changed in edition 6.

## Consequences

### Negative

- The April 12 trial export measured 38 MiB (39845888 bytes), mostly from unchanged tiles. The small set crews carry on one supply trip fits on their tablets.
- If neighboring parks join, crews may need the whole district’s maps on one trip. A proposed trigger for reviewing the format is a district map set that exceeds the storage available on a crew tablet.
```

**Message to the user**

Which GitHub accounts should own and approve this ADR? If April 9 was the formal acceptance date, what year was it?
