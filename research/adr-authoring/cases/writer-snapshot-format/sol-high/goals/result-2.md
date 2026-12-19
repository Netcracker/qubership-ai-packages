`docs/adr/0001-self-contained-trail-map-exports.md`

```markdown
# Export each trail map edition as a self-contained file

## Status

Proposed

### Owner

`<owner GitHub account>`

### Participants and approvers

- Map team approver, `<approver GitHub account>`, to approve R1 and R2.

## Context

The archive module handles trail map export and import. Rangers may reopen saved maps months after a supply trip.

### Goals

- **G1**. Let a ranger open a complete saved edition offline even after the map team deletes earlier editions.

## Decision

We will export each trail map edition as a self-contained file.

### Terms

A **required tile** is any tile used to draw the requested edition, including a tile carried forward unchanged from an earlier edition.

### Rules

#### Export and import

- **R1** (`archive`). When exporting a requested edition, the exporter writes one file containing the data for every required tile.
- **R2** (`archive`). When opening an edition exported under R1 offline, the importer reconstructs the complete map using that file as its sole source of map data.

### Implementation notes

Adds no requirement. Multiple positions can share tile data within the file. The first exporter wrote tiles in row order to simplify debugging.

### Justification

The map team can delete earlier editions after distributing an export. Including all required tiles (R1) gives the importer the data to reconstruct the requested map offline (R2, G1).

### Alternatives considered

- **A1. Store a base edition number and only the changed tiles.** The April 3 trial opened the wrong map after the exporter confused editions 6 and 16. On April 5, edition 16 opened correctly with both editions on the tablet. A tablet with only edition 16 showed the new bridge but left the surrounding forest blank. The forest tile had last changed in edition 6, so a correct base number still left the export dependent on another file (R1, R2, G1).

## Consequences

### Negative

- The April 12 trial export was 38 MiB (39845888 bytes). Tiles unchanged from earlier editions accounted for most of the file. The tablets have room for the small set crews take on one supply trip. If crews need the whole district on one trip and the maps exceed available tablet storage, that would be a reason to revisit the trade-off.
```

**Message to the user**

Who should own and approve this ADR, and what are their GitHub handles? Did the team sign off on April 9, and if so, in what year?
