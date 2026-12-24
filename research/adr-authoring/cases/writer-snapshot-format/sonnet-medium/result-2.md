**`docs/adr/0001-store-every-required-tile-in-each-exported-file.md`**

```markdown
# Store every tile needed to draw the map in each exported file

## Status

Proposed

## Context

The field guide editor exports a trail map to a single file, and the export and import code lives in the archive module.
Rangers open saved editions offline, sometimes months after the map team has deleted earlier editions.

On April 12, the export for the park used in the field trial was 38 MiB, mostly tiles unchanged since earlier editions.
Field crews take a small set of maps on one supply trip, and the tablets have room for that set. When neighboring parks
join the program, crews may need maps of the whole district on one trip.

### Goals

- **G1**. A ranger can open any saved edition offline, even after the map team has deleted earlier editions.

## Decision

We will make each exported file self-contained: it holds every tile needed to draw the map of its edition.

### Terms

- **required tile**: a tile needed to draw the map of the exported edition, whether it last changed in that edition or in
  an earlier one.

### Rules

#### Export and import

- **R1** (`archive`). The exporter stores every required tile in the exported file.
- **R2** (`archive`). The importer opens an exported edition using only its exported file, with no network access and no
  other edition on the tablet.

### Implementation notes

Adds no requirement. The exporter can store a tile once and share it within the file.

To test the case that failed in the field trial, export edition 16 and open it offline on a tablet that has no other
edition. Check that the new bridge and the surrounding forest both appear. The forest tile last changed in edition 6.

### Justification

A ranger can take just the requested edition to a tablet and open it there (G1, R1, R2). The larger files are acceptable
for the current supply trips because the set of maps fits on the tablets.

### Alternatives considered

- **A1. Export a base edition number and only the changed tiles.** This was the first exporter's format, and this record
  reverses it. The first field trial opened the wrong map because the exporter confused editions 6 and 16. With that bug
  fixed, the trial passed on a tablet that had both editions. A different tablet with only edition 16 showed the new
  bridge but left the surrounding forest blank. The format therefore depends on the base edition being on the tablet
  even when the number is correct (G1). Rejected by R1.

## Consequences

Negative:

- Exported files repeat unchanged tiles across editions, which makes them larger: 38 MiB for the trial park. Whether a
  district-wide set of maps fits on the tablets is unknown. Proposed review condition: measure that set before crews
  need the whole district on one trip.

## Open points

- **O1.** Do rangers still need to open files written by the first exporter? This record assumes that they don't. If they
  do, the options are to export those editions again where the map team still can, or to let R2 make an exception for
  those files. The team decides. Affects R2.
```

---

**Message to you**

I wrote the record as `Proposed`. Two questions block acceptance:

1. **Are any files from the first exporter still in use outside the trial (ADR-0001 O1)?** Such a file may be impossible to open without its base edition.
2. **Has the team signed off on this record?** The notes say the team chose this approach on April 9. If that was the approval, and once ADR-0001 O1 is resolved, I would set the status to `Accepted` with the date 2026-04-09. Please confirm the year too, because the notes don't give it.

I left the row-order tile layout out of the rules. The notes present it as a debugging convenience in the first exporter, so changing it shouldn't require a new ADR. If readers of the file depend on that order, tell me and I'll add it as a rule.
