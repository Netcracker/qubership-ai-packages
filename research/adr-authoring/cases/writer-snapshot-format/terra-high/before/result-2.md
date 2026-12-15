`docs/adr/0001-export-self-contained-map-editions.md`

```markdown
# Export each map edition as a self-contained file

## Status

Proposed

### Owner

TBD

### Participants and approvers

TBD

## Context

Rangers open saved map editions offline, including after the map team has deleted earlier editions.

In a field trial, an exporter that stored a base edition number and changed tiles first confused editions 6 and 16; after the number was corrected, a tablet with only edition 16 displayed the new bridge but left the forest blank because that tile last changed in edition 6.

The trial park produced a 38 MiB file, mostly unchanged tiles. Tablets have room for the small set of maps crews take on a supply trip. Crews may need the whole district on one trip when neighboring parks join the program.

## Decision

We will export each requested map edition as a single file containing the tiles needed to draw that edition.

### Rules

#### Map exports

- **R1** (`archive`). When the editor exports a map edition, the archive module includes in the single exported file every tile needed to draw that edition.
- **R2** (`archive`). When the archive module imports an exported map edition offline, it reconstructs that edition using the exported file without requiring an earlier edition.

### Implementation notes

Adds no requirement. Tiles may be shared within the exported file.

### Justification

A ranger can carry the requested edition and open it after earlier editions have been deleted (R1, R2).

### Alternatives considered

- **A1. Store a base edition number and changed tiles.** Rejected by R1 and R2: importing the edition depends on the base edition and can leave unchanged areas blank.

## Consequences

Negative:

- Exported files include unchanged tiles. The resulting storage cost may matter if crews need maps for a whole district.
```

Who should own the ADR, and who should approve it? Would you also like an ADR reading guide that requires changes to mapped code to include `Implements` and `Defers` trailers in commit messages and pull request descriptions?
