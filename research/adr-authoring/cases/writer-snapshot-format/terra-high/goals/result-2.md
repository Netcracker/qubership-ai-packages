`docs/adr/0001-store-complete-map-editions.md`

```markdown
# Store every tile needed to draw an exported map edition

## Status

Proposed

### Owner

TBD

### Participants and approvers

TBD

## Context

Rangers need to open saved map editions offline, including after the map team deletes earlier editions.

In the field trial, a tablet with edition 16 alone showed the new bridge but left the surrounding forest blank. The forest tile had last changed in edition 6.

### Goals

- **G1**. Let a ranger open a requested edition offline without retaining earlier editions.
- **G2**. Fit the maps needed for a supply trip on a tablet.

## Decision

We will store every tile needed to draw a map edition in its exported file.

### Rules

#### Exported editions

- **R1** (`archive`). When exporting a map edition, the archive module writes every tile needed to draw that edition into the single exported file.

### Implementation notes

Adds no requirement. The file can share tiles within itself.

### Justification

Including unchanged tiles makes the requested edition independent of earlier editions (R1, G1).

### Alternatives considered

- **A1. Store a base edition number and only changed tiles.** In the trial, edition 16 alone lacked the forest tile from edition 6. This design depends on retaining the base edition and is excluded by R1.

## Consequences

Negative:

- Exported files include unchanged tiles (R1). The trial park's file was 38 MiB; most of its bytes were unchanged tiles. Tablets have room for the small set of maps crews take on a supply trip.
- If crews need maps for the whole district when neighboring parks join, storage needs may warrant revisiting the choice (G2).
```

Who should own and approve this ADR? Would a corrected base-edition export have been acceptable, or was its dependence on earlier editions the reason for rejecting it?

Would you also like a reading guide that commits the team to putting ADR rule trailers in commit messages and pull request descriptions?
