`docs/adr/0001-export-complete-map-editions.md`

```markdown
# Export each map edition with all tiles needed to draw it

## Status

Proposed

## Context

Rangers use saved map editions offline, including after the map team deletes earlier editions.

### Goals

- **G1**. Let a ranger use a saved edition without access to earlier editions.
- **G2**. Keep maps practical to carry on field tablets.

## Decision

We will export each requested map edition in a single file containing all tiles needed to draw it.

### Rules

#### Map exports

- **R1** (`archive`). When exporting a map edition, the archive module includes every tile needed to draw that edition in the exported file, without requiring another edition or network access to obtain those tiles.

### Implementation notes

Adds no requirement. Tiles may be shared within the exported file.

### Justification

Including unchanged tiles (R1) lets a ranger take the requested edition alone (G1).

### Alternatives considered

- **A1. Export a base edition number and changed tiles.** Rejected by R1. The first exporter confused editions 6 and 16. After that number error was fixed, a trial with both editions on the tablet passed, but a tablet with only edition 16 showed the new bridge and left the forest blank. The forest tile had last changed in edition 6.

## Consequences

Negative:

- Including unchanged tiles increases file size in exchange for independent offline use (R1). The trial park export was 38 MiB, mostly unchanged tiles. Tablets have room for the small set of maps crews take on a supply trip. If crews need the whole district on one trip, I propose reviewing the storage cost.
```

Would you like a reading guide alongside the ADR? It would commit the team to adding `Implements` and `Defers` trailers to commit messages and pull request descriptions for changes to the mapped code.
