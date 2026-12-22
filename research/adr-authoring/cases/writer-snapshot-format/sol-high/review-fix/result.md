`docs/adr/0001-self-contained-map-exports.md`

```markdown
# Store every tile needed to draw a map edition in one export file

## Status

Proposed

### Owner

<GitHub account>

### Participants and approvers

- Map team, <GitHub account or team>: approves R1.

## Context

Rangers use trail maps offline, sometimes months after the map team has deleted earlier editions.

### Goals

- **G1**. Let rangers open a complete map of the requested edition independently of earlier editions.
- **G2**. Fit the maps needed for one supply trip within the tablet's storage capacity.

## Decision

We will make each exported map edition self-contained.

### Terms

- A **required tile** is any tile used to draw the exported edition, including tiles last changed in earlier editions.

### Rules

#### Export and import

- **R1** (`archive`). For each exported edition, the archive module stores the data for every required tile in one file and reconstructs the complete map on import using that file alone.

### Implementation notes

Adds no requirement. The exporter may share tile data within the file. Writing tiles in row order simplifies debugging.

### Justification

The lifetime of an unchanged tile can exceed the lifetime of the edition in which it last changed. R1 makes the exported edition independent of the retention of earlier editions (G1).

### Alternatives considered

- **A1. Store a base edition number and only the changed tiles.** Rejected by R1. On April 3, the exporter confused editions 6 and 16. After correcting the number, the April 5 trial passed with both editions present. A tablet containing only edition 16 displayed the new bridge and left the surrounding forest blank. The forest tile had last changed in edition 6.

## Consequences

Negative:

- The trial park's export measured 38 MiB (39845888 bytes). Most of the file consisted of unchanged tiles. This storage cost buys independent access to each edition (G1).
- The tablets have enough space for the small set of maps crews take today. A proposed condition for reviewing the decision is when crews need to carry an entire district's maps on one supply trip (G2).
```

## Message to the user

- Who should own and approve the ADR? What are their GitHub accounts?
- Was the April 9 decision formally approved? If so, in which year?
- Would you like an ADR reading guide that requires `Implements` and `Defers` trailers in commit messages and pull request descriptions for changes to governed code?
