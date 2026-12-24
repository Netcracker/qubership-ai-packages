`docs/adr/0001-export-complete-map-editions.md`

```markdown
# Export each map edition as a self-contained file

## Status

Proposed

## Context

Rangers need to open saved map editions offline, including after the map team has deleted earlier editions.

The trial park produced a 38 MiB (39845888 bytes) export. Most of the bytes were unchanged tiles. Tablets have room for the small set of maps crews take on a supply trip. Crews may eventually need the whole district on one trip.

### Goals

- **G1**. Let a ranger open a saved edition without access to earlier editions.
- **G2**. Keep the maps needed on a supply trip within tablet storage.

## Decision

We will export each map edition with the tiles needed to draw it, so the edition can be opened from its file alone.

### Rules

#### Export and import

- **R1** (`archive`). When exporting an edition, the exporter includes in its single file every tile needed to draw that edition.
- **R2** (`archive`). When opening an exported edition offline, the importer reconstructs that edition using its file without requiring any earlier edition.

### Implementation notes

Adds no requirement. Tiles may be shared within an exported file.

### Alternatives considered

- **A1. Export a base edition number and changed tiles.** The first exporter confused editions 6 and 16. After that error was fixed, a tablet with both editions passed the trial, but a tablet with only edition 16 showed a blank forest where a tile had last changed in edition 6. The approach depends on an earlier edition being available and is excluded by R1 and R2.

## Consequences

Negative:

- Exports include unchanged tiles, increasing file size (R1). This buys independence from earlier editions (G1). The trial set fits on tablets, but a district-wide set may put storage under pressure (G2). Review the choice when crews need to carry the whole district.
```

**Message to the user**

The ADR is proposed because the notes record the team’s choice but do not state that this record was approved. The row order used by the first exporter is omitted because it was a debugging mechanism, not part of the decision.

Would you like an ADR reading guide that commits code changes in its mapped paths to include rule-delivery trailers in commit messages and pull request descriptions?
