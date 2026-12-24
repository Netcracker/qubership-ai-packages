`docs/adr/0001-export-self-contained-map-editions.md`

```markdown
# Export each map edition as a self-contained file

## Status

Proposed

## Context

Rangers may open a saved edition offline months after the map team has deleted earlier editions.

In the field trial, the first exporter confused editions 6 and 16. After the number was corrected, the trial passed with both editions on the tablet. A tablet with only edition 16 showed the new bridge but left the surrounding forest blank; the forest tile had last changed in edition 6.

### Goals

- **G1**. Let a ranger use a requested edition independently of earlier editions.
- **G2**. Keep the maps needed for a supply trip within tablet storage.

## Decision

We will export each map edition as a self-contained file containing the tiles needed to draw that edition.

### Rules

#### Export and import

- **R1** (`archive`). When exporting an edition, the archive module includes every tile needed to draw that edition in the exported file, including tiles unchanged from earlier editions.
- **R2** (`archive`). When importing an exported edition offline, the archive module obtains the tiles needed to draw that edition from that file without requiring an earlier edition.

### Implementation notes

Adds no requirement. Tiles may be shared within an exported file.

### Alternatives considered

- **A1. Export a base edition number and changed tiles.** The corrected field trial still left the forest blank when the tablet had only edition 16. The approach depends on an earlier edition being available and is excluded by R1 and R2.

## Consequences

Negative:

- The trial park's export was 38 MiB, mostly unchanged tiles. That storage cost supports independent use of an edition (R1, R2). Tablets have room for the small set of maps crews take on a supply trip, but crews may need the whole district when neighboring parks join. Review the choice if that larger set no longer fits.
```

The record is proposed. Would you like the team to add an ADR reading guide? That would commit changes to the mapped code paths to identifying implemented and deferred ADR rules in commit messages and pull request descriptions.
