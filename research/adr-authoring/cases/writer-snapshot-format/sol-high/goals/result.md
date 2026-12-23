`docs/adr/0001-self-contained-trail-map-exports.md`

```markdown
# Export each trail map edition as a self-contained file

## Status

Proposed

### Owner

`<owner GitHub account>`

### Participants and approvers

- `<approver GitHub account>` will approve the archive contract.

## Context

Field crews load a small set of trail maps onto their tablets for each supply trip. Rangers may open a saved edition months after the map team deletes earlier editions.

### Goals

- **G1**. Let a ranger open the complete map offline with only the requested edition on the tablet.

## Decision

We will export each trail map edition as a single file that the archive module can import on its own.

### Terms

- A **required tile** is any tile used to draw the selected edition, regardless of when its content last changed.

### Rules

#### Export and import

- **R1** (`archive`). When exporting a trail map edition, the archive exporter writes the data for every required tile into a single file.
- **R2** (`archive`). When opening an intact file produced under R1, the archive importer restores the exported edition’s tile content at every position using only that file, including when the tablet is offline.

### Implementation notes

Adds no requirement. Multiple tile positions can reference one copy of the tile data within the file. Writing tiles in row order can make the file easier to inspect during debugging.

### Justification

The lifetime of an exported edition can exceed the lifetime of any earlier edition. Keeping the required tiles in the export (R1) lets the importer restore the exact edition independently of which earlier maps are still available (R2, G1).

### Alternatives considered

- **A1. Export a base edition number and only the changed tiles.** After the exporter stopped confusing editions 6 and 16, the trial passed with both editions on the tablet. A tablet with edition 16 alone showed the new bridge and left the surrounding forest blank. The forest tile had last changed in edition 6 (R1, G1).

## Consequences

### Negative

- The trial park’s export measured 38 MiB, mostly from unchanged tiles. The tablets have room for the set crews take today. The proposed trigger for reviewing storage is a trip that requires maps for the whole district.
```

### Message to the user

Who should own and approve ADR 0001, and what are their GitHub accounts? If the team has already signed off on the ADR, what was the full acceptance date?
