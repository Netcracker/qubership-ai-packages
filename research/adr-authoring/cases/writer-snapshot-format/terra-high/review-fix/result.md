`docs/adr/0001-store-complete-map-editions.md`

```markdown
# Store complete map editions in export files

## Status

Proposed

### Owner

<GitHub account>

### Participants and approvers

- <Role and GitHub account>: approves the decision.

## Context

A ranger may open a saved map edition offline months after the map team has deleted earlier editions.

The trial park produced a 38 MiB export. Most of its bytes were unchanged tiles. Tablets have room for the small set of maps crews take on a supply trip. Crews may need the whole district on one trip when neighboring parks join.

### Goals

- **G1**. Let a ranger open a saved edition offline without retaining earlier editions.
- **G2**. Keep the maps needed for a supply trip within tablet storage.

## Decision

We will store the tiles needed to draw an edition in its export file.

### Rules

#### Exported editions

- **R1** (`archive`). When the editor exports an edition, the archive module includes every tile needed to draw that edition in the single export file.
- **R2** (`archive`). When the archive module imports an exported edition offline, it reconstructs the edition from that file without requiring earlier editions.

### Implementation notes

Adds no requirement. Tiles may be shared within the export file.

### Justification

Keeping the needed tiles in the file lets a ranger take the requested edition without retaining earlier ones (R1, R2; G1).

### Alternatives considered

- **A1. Export a base edition number and changed tiles.** On April 3, the exporter confused editions 6 and 16 and opened the wrong map. After that error was fixed, the trial passed with both editions on the tablet. A tablet with only edition 16 showed the new bridge but left the surrounding forest blank because that tile last changed in edition 6. The dependency on an earlier edition remains after the number fix (R1, R2; G1).

## Consequences

Negative:

- Complete exports repeat unchanged tiles across files. The trial file was 38 MiB, and the small set of maps for a supply trip fits on the tablets (G2). The extra storage buys independent offline access (G1). Review the choice if crews need to carry the whole district; this review condition is a proposal.
```

Who should own and approve this ADR? Would you also like a reading guide that commits changes under its mapped paths to declare ADR rules in commit-message and pull-request trailers?
