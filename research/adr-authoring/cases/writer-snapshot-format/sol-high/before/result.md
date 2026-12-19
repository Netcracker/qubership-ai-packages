`docs/adr/0001-self-contained-trail-map-exports.md`

```markdown
# Export each trail map edition as a self-contained file

## Status

Proposed

### Owner

`<owner GitHub account>`

### Participants and approvers

- Map team approver (`<approver GitHub account>`) for the archive decision.

## Context

Rangers open saved trail maps offline, sometimes months after the map team has deleted earlier editions.

## Decision

We will export each trail map edition as a self-contained file that a ranger can open offline.

### Terms

- A **required tile** is any tile the editor uses to draw the edition being exported, including tiles carried forward from earlier editions.

### Rules

#### Export and import

- **R1** (`archive`). The exporter stores every required tile for an edition in one file. On import, the importer reconstructs the edition’s complete set of required tiles from that file alone.

### Implementation notes

Adds no requirement. The exporter can store identical tile data once and reference it from multiple positions in the file. The first exporter wrote tiles in row order to simplify debugging.

### Justification

On April 5, the tablet with editions 6 and 16 displayed edition 16 correctly. The tablet with only edition 16 drew the new bridge but left the forest blank. The forest tile had last changed in edition 6, and R1 keeps that tile available wherever edition 16 is opened.

### Alternatives considered

- **A1. Store a base edition number and only the changed tiles.** R1 rules out this design because the importer needs a separate edition to recover unchanged tiles.

## Consequences

**Positive**

- The map team can delete earlier editions without coordinating with crews who carry later exports.

**Negative**

- Separate exports can each store the same unchanged tiles. The trial export was 38 MiB (39845888 bytes), mostly unchanged tiles.
- The small set crews take today fits on their tablets. If neighboring parks join and crews need the whole district on one trip, the maps may exceed tablet storage.
```

**Message to the user**

Which GitHub accounts should the ADR list for its owner and the map team’s approver?

If the April 3 defect is untracked, a resolved Bug titled “Exporter wrote the wrong base edition number” would capture it. The number had to identify the edition used to compute the changed tiles. The April 5 trial showed that a correct number still left the export dependent on an earlier edition.
