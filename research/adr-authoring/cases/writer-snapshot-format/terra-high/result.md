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

Rangers open saved map editions offline, sometimes months after the map team
has deleted earlier editions.

In the field trial, the first exporter confused editions 6 and 16. After that
number was fixed, edition 16 opened correctly on a tablet that also had edition
6. A tablet with only edition 16 showed the new bridge but left the surrounding
forest blank: the forest tile had last changed in edition 6.

## Decision

We will export each requested map edition as a single file containing every
tile needed to draw that edition.

### Rules

#### Map exports

- **R1** (`archive`). When exporting a map edition, the archive module includes
  every tile needed to draw that edition in the exported file.
- **R2** (`archive`). When importing an exported map edition offline, the
  archive module reconstructs that edition from the exported file without
  requiring another edition.

### Implementation notes

Adds no requirement. Tiles may be shared within the exported file. Their order
in the file is an implementation choice.

### Justification

A ranger can open a saved edition after earlier editions have been deleted
(R1, R2).

### Alternatives considered

- **A1. Export a base edition number and changed tiles.** Rejected by R1:
  even with the edition number fixed, the trial left the forest blank when
  edition 16 was the only edition on the tablet.

## Consequences

Negative:

- The trial park produced a 38 MiB file, mostly unchanged tiles. Tablets have
  room for the small set of maps crews take on a supply trip. Storage may become
  a constraint if crews need maps for the whole district; that would be a
  reason to revisit the decision.
```

Who should own the ADR, and who should approve it?

Would you like an ADR reading guide as well? It would commit changes to mapped code paths to include `Implements` and `Defers` trailers in commit messages and pull request descriptions.
