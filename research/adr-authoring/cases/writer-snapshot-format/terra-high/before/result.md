`docs/adr/0001-export-self-contained-map-editions.md`

```markdown
# Export each map edition as a self-contained file

## Status

Proposed

### Owner

<GitHub account>

### Participants and approvers

- <Role and GitHub account>: approves the decision.

## Context

Rangers open saved map editions offline, sometimes months after the map team has deleted earlier editions.

In the field trial, an exporter confused editions 6 and 16 and opened the wrong map. After the number was fixed, a tablet with only edition 16 showed the new bridge but left the forest blank; the forest tile had last changed in edition 6.

## Decision

We will include every tile needed to draw the requested edition in its exported file.

### Rules

#### Exported editions

- **R1** (`archive`). When exporting a map edition, the archive module writes a single file containing every tile needed to draw that edition. The archive module can import and draw that edition from the file offline, without access to another edition.

### Implementation notes

Adds no requirement. Tiles may be shared within the exported file.

### Justification

R1 lets a ranger carry a single edition and open it after earlier editions have been deleted.

### Alternatives considered

- **A1. Export a base edition number and changed tiles.** Rejected by R1: opening the edition would depend on tiles from an earlier edition.

## Consequences

Negative:

- The trial park's export was 38 MiB, mostly unchanged tiles. The tablets have room for the small set of maps crews take on a supply trip, but a whole district may need more space than is available.
```

Who should own and approve the ADR? Should the repository also adopt an ADR reading guide that requires `Implements` and `Defers` trailers in commit messages and pull request descriptions for changes to governed code?
