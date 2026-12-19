`docs/adr/0001-self-contained-map-exports.md`

```markdown
# Export each map edition as a self-contained file

## Status

Proposed

### Owner

TBD

### Participants and approvers

- Map team (`<GitHub account>`), approves R1 and R2.

## Context

Rangers use trail maps offline. The map team deletes earlier
editions over time.

### Goals

- **G1**. Let rangers use their requested map edition months
  after the map team deletes earlier editions.

## Decision

We will export each map edition as a self-contained file.

### Terms

- **Edition**: the contents and map positions of all tiles
  at the time of export.

### Rules

#### Export and import

- **R1** (`archive`). Each exported file contains the data
  for every tile required to draw the edition. Every tile
  reference resolves within that file.
- **R2** (`archive`). The importer reconstructs the complete
  exported edition from its file alone, including when
  offline and all earlier editions have been deleted.

### Implementation notes

Adds no requirement. The exporter may share tile data within
the file (R1). Writing tiles in row order can simplify debugging.

### Justification

On April 9, the team chose to make each edition independent
of the retention and distribution of earlier editions
(R1, R2, G1).

### Alternatives considered

- **A1. Store a base edition number and the changed tiles.**
  On April 3, the exporter confused editions 6 and 16.
  After the correction on April 5, the trial passed with
  both editions on the tablet. A tablet with edition 16
  alone displayed the bridge and left the forest blank.
  The forest tile had last changed in edition 6.
  The corrected design still depended on an earlier
  edition (R1, R2, G1).

## Consequences

Negative:

- The April 12 trial produced a 38 MiB (39845888 bytes)
  file. Unchanged tiles accounted for most of its size.
  The maps needed for a supply trip fit on the tablets
  today. Crews may need more storage as neighboring parks
  join the program.
- Proposed review condition. Revisit the decision if the
  maps needed for a district-wide supply trip are projected
  to exceed available tablet storage.
```

**Message to the user**

- Who should own and approve this ADR? Can you confirm their GitHub accounts and the full acceptance date?
- For confirmation, I suggest a file-level tile reference check and an offline export-import test covering both changed and unchanged tiles, with earlier editions deleted.
- Would you like an ADR reading guide that requires `Implements` and `Defers` trailers in commit messages and pull request descriptions for changes to the code it covers?
