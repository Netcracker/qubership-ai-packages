`docs/adr/0001-export-self-contained-map-editions.md`

```markdown
# Export each map edition as a self-contained file

## Status

Proposed

## Context

Rangers open saved map editions offline, sometimes months after the map team has deleted earlier editions.

In the field trial, the first exporter confused editions 6 and 16 and opened the wrong map. After the number was fixed, the trial passed on a tablet with both editions. A tablet with only edition 16 showed the new bridge but left the surrounding forest blank; that tile had last changed in edition 6.

### Goals

- **G1**. Let rangers open a saved edition offline after earlier editions are deleted.
- **G2**. Keep the maps needed for a supply trip within tablet storage.

## Decision

We will export each requested map edition as a self-contained file.

### Rules

#### Export and import

- **R1** (`archive`). When exporting a map edition, the archive module includes in the single exported file every tile needed to draw that edition, including tiles unchanged from earlier editions.
- **R2** (`archive`). When importing an exported map edition offline, the archive module reconstructs that edition from the exported file without access to earlier editions.

### Implementation notes

Adds no requirement. The file may share tile data within itself.

### Justification

Including unchanged tiles (R1) and reconstructing from the file alone (R2) lets a ranger use an edition after earlier editions have been deleted (G1).

### Alternatives considered

- **A1. Export a base edition number and changed tiles.** The corrected trial still left the forest blank when edition 16 was the only edition on the tablet. This approach depends on earlier editions and is excluded by R1 and R2 (G1).

## Consequences

Negative:

- The trial park's file was 38 MiB, mostly unchanged tiles. The tablets have room for the small set of maps crews take on a supply trip, but a whole district may require more storage (G2). Revisit the trade-off if crews need to carry the whole district.
```

Would you like a reading guide for the ADRs? It would map code paths to layers and require `Implements` and `Defers` trailers in commit messages and pull request descriptions for governed changes.
