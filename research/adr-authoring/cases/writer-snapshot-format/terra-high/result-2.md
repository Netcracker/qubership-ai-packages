`docs/adr/0001-export-self-contained-map-editions.md`

```markdown
# Export self-contained map editions

## Status

Proposed

## Context

Rangers open saved map editions offline, including months after earlier editions have been deleted. In the field trial, an exporter confused editions 6 and 16 and opened the wrong map.

### Goals

- **G1**. Let a ranger carry and open a requested edition independently.
- **G2**. Keep the maps needed for a supply trip within tablet storage.

## Decision

We will export each map edition as a single file containing every tile needed to draw that edition.

### Rules

#### Map exports

- **R1** (`archive`). When exporting an edition, the archive module includes every tile needed to draw that edition in the exported file, including tiles unchanged from earlier editions.
- **R2** (`archive`). When importing an exported edition offline, the archive module reconstructs the map from that file without requiring earlier editions or external tile data.

### Implementation notes

Adds no requirement. Tiles may be shared within the exported file.

### Alternatives considered

- **A1. Export a base edition number and changed tiles.** The team replaced this approach with R1 and R2. After the edition number was fixed, a trial with both editions on the tablet passed. A tablet with only edition 16 showed the new bridge but left the surrounding forest blank; that tile had last changed in edition 6.

## Consequences

Negative:

- Including unchanged tiles increases file size. The trial park produced a 38 MiB file, mostly unchanged tiles. Tablets have room for the small set of maps crews take on a supply trip. I propose reviewing this trade-off if crews need to carry the whole district on one trip.
```

The ADR is proposed pending team sign-off. The first exporter’s row order is omitted because the notes describe it as a debugging convenience, not part of the decision.

Would you like the team to adopt an ADR reading guide that requires `Implements` and `Defers` trailers in commit messages and pull request descriptions for changes to governed code?
