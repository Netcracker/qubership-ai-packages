**File: `docs/adr/0001-self-contained-edition-export.md`**

```markdown
# Export each trail map edition as one file that holds every tile needed to draw it

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <Role>, <GitHub account>: approves R1 and R2.

## Context

The field guide editor exports one edition of a trail map to a single file. A ranger opens a saved edition offline on
a tablet, sometimes months after the map team has deleted earlier editions. The export and import code lives in the
archive module.

The first exporter wrote a base edition number and the tiles that changed since that edition. On April 3, a field
trial opened the wrong map because the exporter confused editions 6 and 16. After the number was fixed, the trial
passed on April 5 with both editions on the tablet. A different tablet received only edition 16. It showed the new
bridge but left the surrounding forest blank, because the forest tile last changed in edition 6.

On April 12, the trial park produced a 38 MiB export file, and unchanged tiles made up most of it. Field crews take a
small set of maps on one supply trip, and the tablets have room for that set.

### Goals

- **G1**. A ranger can open any saved edition offline, with no other edition on the tablet.
- **G2**. A crew can carry the maps for one supply trip on one tablet.

## Decision

We will write every tile needed to draw an edition into that edition's export file, so that a ranger can take just the
requested edition.

### Terms

- **edition**: one saved version of a trail map, identified by its edition number.
- **tiles of an edition**: every tile that the editor draws when it shows that edition, including a tile that last
  changed in an earlier edition.
- **export file**: the single file that the exporter writes for one edition.

### Rules

#### Export and import

- **R1** (`archive`). The export file of an edition holds every tile of that edition.
- **R2** (`archive`). The importer draws an edition from its export file alone, and reads no other export file and no
  other edition stored on the device.

### Implementation notes

Adds no requirement. A tile that appears at several positions of one edition can be stored once in the export file and
referenced from each position. The order of tiles in the file is free. A useful test exports an edition whose tiles
last changed in several earlier editions, imports it on a device that holds no other edition, and compares the result
with the editor's drawing of that edition.

### Justification

The map team deletes earlier editions, so an export file that depends on another edition can become impossible to open,
and the ranger has no network to fetch the missing tiles (G1, R1). The April 5 trial passed only because edition 6 was
on the tablet. An importer that reads another edition when one is present hides a missing tile on every fully loaded
test device, so the importer reads the export file alone (R2). Storing a shared tile once keeps the file smaller
without making it depend on another file (G2).

### Alternatives considered

- **A1. Export a base edition number and only the tiles that changed since that edition.** Rejected by R1. Fixing the
  confusion between editions 6 and 16 did not make this design work: edition 16 alone still drew a blank forest,
  because the forest tile was in edition 6.

## Consequences

Positive:

- An export file no longer refers to another edition by number, so a confused edition number cannot open the wrong map.

Negative:

- Each export file repeats tiles that earlier editions already hold. The trial park's file was 38 MiB, mostly unchanged
  tiles. The tablets have room for the small set of maps a crew takes on one supply trip. When neighboring parks join
  the program, a crew may need the whole district on one trip, and that set may not fit. I propose that the team
  revisits this decision when a district's maps for one trip exceed the free space on a tablet; the team has not agreed
  on this condition yet.
```

---

I drafted ADR-0001 above as `Proposed`. I need a few things from you:

1. **Owner and approvers.** The notes don't name them, so the metadata has placeholders. Who owns this record, and who approves R1 and R2?
2. **When to revisit.** The district trigger under **Negative** ("a district's maps for one trip exceed the free space on a tablet") is my suggestion, not something the team agreed. Should it stay as written, or does the team want a different condition, such as a file size limit?
3. **The `archive` tag.** I used `archive` as the layer tag because that module holds the export and import code. Tell me if the codebase calls it something else.

Some things from the notes aren't rules, on purpose:

- **Row order of tiles:** this was a debugging convenience in the first exporter, not a decision. Implementation notes say the order is free.
- **The mix-up between editions 6 and 16:** this was a bug in the exporter. It is already fixed, and the decision removes the base edition number anyway. It appears only in Context and in A1.
- **Sharing tiles within a file:** the notes allow it and nothing requires it, so no rule covers it. Implementation notes suggest it as a way to keep files smaller.
