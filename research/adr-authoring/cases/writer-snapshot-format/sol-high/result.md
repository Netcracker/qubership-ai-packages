`docs/adr/0001-self-contained-trail-map-exports.md`

```markdown
# Store every tile needed to draw a trail map in the edition’s export file

## Status

Proposed

## Context

The map team can delete earlier editions months before a ranger opens a saved edition. Field crews take a small set of maps on each supply trip. The tablets have room for that set.

### Goals

- **G1**. Let a ranger open any saved edition offline and see the complete map even after the map team deletes all earlier editions.

## Decision

We will export each edition as a single file that contains all the tiles needed to draw its map.

### Rules

#### Tile storage

- **R1** (`archive`). When the editor exports an edition, the exporter stores every tile needed to draw that edition’s map in the single file it writes, including tiles unchanged from earlier editions.

### Implementation notes

Adds no requirement. The editor can share tile data within the file (R1).

### Alternatives considered

- **A1. Store the base edition number and only the changed tiles.** The team replaced this approach on April 9 (R1). The first exporter confused editions 6 and 16, so the April 3 trial opened the wrong map. After the fix, the April 5 trial passed with both editions on the tablet. On a tablet with only edition 16, the map showed the new bridge but left the surrounding forest blank. The forest tile had last changed in edition 6.

## Consequences

Negative:

- Storing unchanged tiles lets a ranger carry just the requested edition (G1). In the April 12 trial, the park’s export measured 38 MiB (39845888 bytes). Unchanged tiles accounted for most of that size.
- If neighboring parks join the program, crews may need the whole district on one trip. I propose revisiting R1 if the district’s maps exceed the storage available on a crew’s tablet.
```

**Message to the user**

I treated 38 MiB as a trial measurement and proposed a review trigger for district-wide trips. Has the team signed off on the April 9 decision? If so, what year was it accepted?
