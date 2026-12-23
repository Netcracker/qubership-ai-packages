`docs/adr/0001-export-self-contained-map-editions.md`

```markdown
# Export each map edition as a self-contained file

## Status

Proposed

### Owner

TBD

### Participants and approvers

- Map team: decision makers; accounts and approvers TBD.

## Context

Rangers open saved map editions offline, potentially months after the map team deletes earlier editions.

The first exporter confused editions 6 and 16, causing the field trial to open the wrong map. After the number fix, the trial passed with both editions on the tablet. A tablet with only edition 16 showed the new bridge but left the surrounding forest blank; that tile had last changed in edition 6.

The trial park's export was 38 MiB (39845888 bytes), mostly unchanged tiles. Tablets have room for the small set of maps crews take on a supply trip. Crews may eventually need maps for a whole district.

### Goals

- **G1**. Let a ranger open a saved edition offline after earlier editions have been deleted.
- **G2**. Keep the maps needed for a supply trip within tablet storage.

## Decision

We will export each map edition as a single file containing all tiles needed to draw that edition.

### Rules

#### Map exports

- **R1** (`archive`). When exporting a map edition, the archive module writes a single file containing every tile needed to draw that edition.
- **R2** (`archive`). When importing an exported map edition offline, the archive module reconstructs that edition using the exported file without requiring another edition.

### Implementation notes

Adds no requirement. The export may share tiles within the file. Tile order is an implementation choice.

### Justification

Including unchanged tiles lets a ranger carry and open the requested edition after earlier editions are deleted (R1, R2; G1).

### Alternatives considered

- **A1. Export a base edition number and only changed tiles.** Rejected by R1 and R2. Even after the edition-number fix, a tablet with only edition 16 lacked a forest tile last changed in edition 6 (G1).

## Consequences

Negative:

- Exports include unchanged tiles to support independent offline use (R1, R2). The trial park's 38 MiB file fits the crews' present map set, but district-wide trips could change the storage trade-off (G2). Revisit the decision if crews need to carry a district's maps and storage becomes insufficient; this review condition is a proposal.
```

Who owns the ADR, and which people or accounts approve it?

Would you like a reading guide for future ADRs? It would commit changes to mapped code paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
