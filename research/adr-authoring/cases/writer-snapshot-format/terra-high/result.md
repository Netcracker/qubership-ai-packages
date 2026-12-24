`docs/adr/0001-export-self-contained-map-editions.md`

```markdown
# Export each map edition as a self-contained file

## Status

Proposed

## Context

Rangers need to open saved map editions offline, even after the map team deletes earlier editions. Field crews take a small set of maps on a supply trip, and the set fits on their tablets.

### Goals

- **G1**. Let a ranger carry and open a requested edition independently.
- **G2**. Keep the maps needed on a supply trip within tablet storage capacity.

## Decision

We will export every tile needed to draw a map edition in that edition's file.

### Rules

#### Map exports

- **R1** (`archive`). For each requested map edition, the exporter writes a single file containing every tile needed to draw that edition.
- **R2** (`archive`). Given that exported file, the importer reconstructs the requested edition without network access or any other edition.

### Implementation notes

Adds no requirement. The file may share tiles internally.

### Alternatives considered

- **A1. Export a base edition number and changed tiles.** The team replaced this approach. After the edition number was corrected, the trial passed with editions 6 and 16 on the tablet. On a tablet with only edition 16, the new bridge appeared but the forest tile last changed in edition 6 was blank. R1 and R2 exclude that dependency on an earlier edition.

## Consequences

Negative:

- The trial park's export was 38 MiB, mostly unchanged tiles. The storage cost buys independent access to each edition (R1, R2). The small set carried on a supply trip fits on the tablets, but a whole district may not. Revisit this trade-off if crews need to carry a district's maps.
```

The row order used by the first exporter is omitted because it was a debugging mechanism, not part of the decision.

Would you like an ADR reading guide? It would commit changes to the mapped code to declaring implemented and deferred ADR rules in commit messages and pull request descriptions.
