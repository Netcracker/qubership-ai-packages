`docs/adr/0001-export-trail-map-editions-for-offline-use.md`

```markdown
# Export each trail map edition as one file that opens offline

## Status

Proposed

### Owner

`<owner-github-account>`

### Participants and approvers

- Approver `<approver-github-account>` approves R1.

## Context

Rangers work offline. They may open a saved map months after the map team has deleted earlier editions.

## Decision

We will make each trail map export self-contained so a ranger can open the requested edition offline.

### Terms

The **complete tile set** consists of all tiles needed to draw the exported edition, including any required tiles that last changed in earlier editions.

### Rules

#### Export and import

- **R1** (`archive`). When exporting a trail map edition, the archive module stores its complete tile set in one file. When importing that edition offline, the archive module reconstructs the complete tile set from that file alone.

### Implementation notes

Adds no requirement. Multiple references within the same file can share one stored tile.

### Justification

Rangers can carry just the edition they need and open it after the map team deletes earlier editions (R1).

### Alternatives considered

- **A1. Store a base edition number and only the changed tiles.** Rejected by R1 because unchanged tiles depend on an earlier edition. After the edition-number fix, the April 5 trial passed with both editions on the tablet. A tablet with only edition 16 showed the new bridge but left the forest blank. The forest tile had last changed in edition 6.

## Consequences

#### Negative

- The April 12 trial export used 38 MiB (39845888 bytes), mostly for unchanged tiles. Tablets have room for the small set crews carry on one supply trip. If neighboring parks join, crews may need the whole district on one trip. The proposed trigger for reviewing file size is a district map set that would exceed the space available on a crew tablet.
```

Who should own and approve this ADR on GitHub? If the team formally accepted the April 9 decision, what is the full acceptance date?
