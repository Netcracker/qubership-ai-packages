`docs/adr/0001-self-contained-trail-map-exports.md`

```markdown
# Export each trail map edition as a self-contained file

## Status

Proposed

### Owner

`<owner GitHub account>`

### Participants and approvers

- `<approver GitHub account>` approves the export format.

## Context

Rangers may open a saved trail map offline months after the map team deletes earlier editions. On April 3, the first exporter confused editions 6 and 16, and the trial tablet opened the wrong map.

## Decision

We will make each exported edition self-contained so a ranger can open it offline from a single file (R1).

### Rules

#### Export and import

- **R1** (`archive`). For each trail map edition it exports, the archive module writes one file containing every tile needed to draw that edition. The archive module reconstructs the complete edition offline using only that file, even after earlier editions are deleted.

### Implementation notes

Adds no requirement. The exporter can share tile data within the file. The first exporter wrote tiles in row order to simplify debugging.

A regression test for R1 could open an edition 16 export on an offline tablet supplied with that file alone and compare every tile’s contents and position with the source edition.

### Justification

On April 5, the trial passed with both editions on the tablet. A tablet with edition 16 alone showed the new bridge and a blank forest. The forest tile had last changed in edition 6, so edition 16 needs to carry that tile too (R1).

### Alternatives considered

- **A1. Store a base edition number and the changed tiles.** R1 rules out this format because the importer needs the base edition to recover unchanged tiles.

## Consequences

**Negative**

- The trial park’s export measured 38 MiB (39845888 bytes), mostly in unchanged tiles. The small set of maps crews carry today fits on their tablets. If crews need the entire district on one trip, the combined exports could exceed tablet storage.
```

Which GitHub accounts should I list as owner and approver? If April 9 was the formal acceptance date, what year should the ADR record?
