`docs/adr/0001-self-contained-map-exports.md`

```markdown
# Export each map edition as a self-contained file

## Status

Proposed

## Context

Rangers use saved maps offline, sometimes months after the map
team has deleted earlier editions.

### Goals

- **G1**. Let rangers open a complete map edition while carrying
  only the requested edition.

## Decision

We will export each map edition as a self-contained file.

### Terms

- **Required tile**: any tile needed to draw the exported
  edition, regardless of when it last changed.

### Rules

#### Edition independence

- **R1** (`archive`). The exporter stores the data for every
  required tile in a single file. All references to required
  tile data resolve within that file.
- **R2** (`archive`). When opening a file produced under R1,
  the importer reconstructs the tile contents and positions
  of the exported edition using that file alone, even when
  offline and all other editions have been deleted.

### Implementation notes

Adds no requirement. Tiles may share data within the exported
file (R1). Writing tiles in row order can simplify debugging.

### Justification

A tile may remain unchanged across several editions. Including
every required tile in the exported file (R1) and reconstructing
the map from that file alone (R2) makes earlier editions
unnecessary for offline use (G1).

### Alternatives considered

- **A1. Export the base edition number and changed tiles.**
  On April 3, the exporter confused editions 6 and 16.
  After the number was corrected, the April 5 trial passed
  on a tablet containing both editions. A tablet containing
  only edition 16 displayed the new bridge but left the
  forest blank because its tile had last changed in edition 6.
  The corrected design still depended on earlier editions
  (R1, R2, G1).

## Consequences

Negative:

- Storing unchanged tiles in each export increases storage
  requirements (R1). The trial park produced a 38 MiB file,
  most of which consisted of unchanged tiles. Tablets have
  room for the small set of maps crews carry on a supply trip,
  making the cost acceptable for independent offline use (G1).
- As neighboring parks join, crews may need an entire district's
  maps on one trip. A proposed review trigger is the need to
  carry such a collection within the available tablet storage.
```

### Message to the user

- Was the decision formally accepted on April 9? If so, what year should the acceptance date include?
- Would you agree to the proposed review trigger for district-wide map collections?
- Would you like an ADR reading guide that requires `Implements` and `Defers` trailers in commit messages and pull request descriptions for changes to governed code?
