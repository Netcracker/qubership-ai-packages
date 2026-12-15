`docs/adr/0001-export-complete-map-editions.md`

```markdown
# Store every tile needed to draw an exported map edition

## Status

Proposed

### Owner

To be identified.

### Participants and approvers

To be identified.

## Context

Rangers open saved map editions offline, sometimes months after earlier editions have been deleted.

The first exporter stored a base edition number and changed tiles. A field trial first opened the wrong map because the exporter confused editions 6 and 16. After that defect was fixed, a tablet with both editions passed the trial. A tablet with only edition 16 showed the new bridge but left the forest blank; the forest tile had last changed in edition 6.

### Goals

- **G1**. Let a ranger open a saved edition offline without retaining earlier editions.
- **G2**. Keep the maps needed for a supply trip within tablet storage.

## Decision

We will store every tile needed to draw the requested map edition in its exported file.

### Rules

#### Exported editions

- **R1** (`archive`). When exporting a map edition, the archive module stores every tile needed to draw that edition in the single exported file, including tiles last changed in earlier editions.

### Implementation notes

Adds no requirement. The file may share tiles internally. An export and import test could open edition 16 with no other editions available and check both the bridge and the forest.

### Justification

R1 lets a ranger carry and open the requested edition without an earlier edition (G1).

### Alternatives considered

- **A1. Store a base edition number and only changed tiles.** The corrected exporter worked when both editions were present, but edition 16 alone omitted the forest. R1 rules out that dependency on an earlier edition (G1).

## Consequences

Negative:

- The trial park's export was 38 MiB (39845888 bytes), mostly unchanged tiles. Tablets have room for the small set of maps used on a supply trip. If crews need a whole district on one trip, storage needs may prompt a review of the decision.
```

Who should own and approve this ADR? Would you also like a reading guide that commits changes to the mapped code paths to `Implements` and `Defers` trailers in commit messages and pull request descriptions?
