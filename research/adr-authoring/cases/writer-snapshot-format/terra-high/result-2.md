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

Rangers open saved map editions offline, sometimes months after the map team has deleted earlier editions.

In the field trial, an exporter confused editions 6 and 16. After that defect was fixed, edition 16 opened correctly when edition 6 was also on the tablet. On a tablet with edition 16 alone, the bridge appeared but the surrounding forest was blank; its tile had last changed in edition 6.

## Decision

We will export each requested map edition as a self-contained file.

### Rules

#### Map exports

- **R1** (`archive`). When exporting an edition, the archive module includes in the single exported file every tile needed to draw that edition, including tiles unchanged from earlier editions.
- **R2** (`archive`). When importing a saved edition offline, the archive module reconstructs its map from that edition's exported file without requiring another edition or a network connection.

### Implementation notes

Adds no requirement. Tiles can be shared within an exported file. An export and import test can use an unchanged forest tile and a changed bridge tile, then import the new edition with no earlier edition available.

### Justification

R1 and R2 let a ranger carry and open the requested edition after earlier editions have been deleted.

### Alternatives considered

- **A1. Export a base edition number and changed tiles.** Rejected by R1: even after the edition-number defect was fixed, the trial left the forest blank when the tablet had only edition 16.

## Consequences

Negative:

- Exported files include unchanged tiles. The trial park produced a 38 MiB file, most of it unchanged tiles. The tablets have room for the small set of maps crews take on a supply trip. Crews may need the whole district on one trip when neighboring parks join; that change in use would be a reason to revisit storage.
```

Who owns this ADR, and who should approve it? Would you also like an ADR reading guide that commits changes to governed code to include `Implements` and `Defers` trailers in commit messages and pull request descriptions?
