**Path:** `docs/adr/0001-write-every-tile-of-an-edition-into-its-exported-file.md`

```markdown
# Write every tile needed to draw an edition into that edition's exported file

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <role>, <account>: approves R1 to R3.

## Context

The field guide editor exports a trail map to a single file. A ranger opens a saved edition offline, months after the map
team has deleted earlier editions. The export and import code lives in the archive module.

The first exporter wrote a base edition number and the changed tiles. In the field trial, a tablet that received only
edition 16 showed the new bridge and left the surrounding forest blank, because the forest tile had last changed in
edition 6.

The trial park produces a 38 MiB file when every tile is stored, and most of those bytes are unchanged tiles. Field crews
take a small set of maps on one supply trip, and the tablets have room for that set. When neighboring parks join the
program, crews may need the whole district on one trip.

## Decision

We will store every tile needed to draw the requested edition in its exported file, so that a ranger can open the
edition from that file alone.

### Terms

- **edition**: one numbered, saved version of a trail map.
- **requested edition**: the edition that a user chooses to export.
- **needed tile**: a tile that the map of the requested edition draws, whether the tile last changed in that edition or
  in an earlier one.
- **exported file**: the single file that the editor writes for one requested edition.

### Rules

#### Export

- **R1** (`archive`). The exporter writes every needed tile of the requested edition into the exported file.

#### Import

- **R2** (`archive`). The importer reads no source other than the exported file when it opens an edition.
- **R3** (`archive`). An import that meets a tile reference with no matching tile in the exported file stops with an
  error that names the tile.

### Implementation notes

Adds no requirement. The exporter may store a tile that several positions of the map use once, and let those positions
refer to it inside the file. The order in which the exporter writes tiles is its choice.

### Justification

A ranger opens a file after the map team has deleted earlier editions, so the file cannot depend on any other edition
(R1, R2). The field trial showed that a missing tile leaves a blank area on the map and no visible error, so the importer
reports it (R3).

### Alternatives considered

- **A1. Write a base edition number and only the tiles that changed since that edition.** Rejected by R1: the base
  edition may be deleted, and a tablet that holds only the requested edition cannot draw the tiles that last changed in
  the base edition or before it.
- **A2. Keep the delta format and require the map team to keep every earlier edition.** Rejected without a rule. The
  team deletes old editions, and a tablet that receives one file has no access to them.

## Consequences

Positive:

- A tablet can hold any single edition, with no regard to which other editions it holds or which the map team has kept.

Negative:

- An exported file includes the unchanged tiles, so it is large: 38 MiB for the trial park. Sharing tiles inside the file
  reduces the size, and the file stays far larger than a delta.
- A crew that needs a whole district on one trip may exceed the storage of its tablets once neighboring parks join the
  program. A later record decides how to meet that need.
```

**Message to the user**

I wrote one record with the status `Proposed`. The editor has no existing ADRs, so I used `docs/adr/`, number 0001, and the full template.

Questions:

1. Who is the owner, and who approves? I left visible placeholders under **Owner** and **Participants and approvers**. The record stays `Proposed` until they are filled in and the team signs off.
2. Is there a test or check for R1 to R3, such as an export-and-import test that opens edition 16 with only that edition present? **Confirmation** is left out until a check exists, so please name one if it does.
3. How much tablet storage do crews have, and how large would a district be? If a district will not fit, I would propose a second record on how to reduce file size, for example by compression or by exporting fewer maps. It would be separate because it has a different reason to change. I put the risk under **Negative** and did not add an open point.

What I left out, and why:

- **The 6 and 16 edition mix-up:** this was a bug in the first exporter, and your notes say it was fixed. A fix is not a decision, so it gets no rule. If it is still open, I would file it as a Bug that names the edition numbers as the contract.
- **Row order for tiles:** this was a debugging convenience of the first exporter and describes what the code happens to do. R1 and the **Implementation notes** leave the order to the implementer.
- **Sharing tiles inside the file:** this is allowed and not required, so it sits in **Implementation notes** and not in a rule.

The repository has no reading guide, so no change owes the `Implements` or `Defers` trailers yet.
