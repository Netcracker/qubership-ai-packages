**`docs/adr/0001-self-contained-trail-map-export.md`**

```markdown
# Export each trail map edition as a self-contained file

## Status

Proposed

## Context

The field guide editor exports a trail map to a single file, and the `archive` module holds the export and import code.
Rangers open saved editions offline, possibly months after the map team has deleted earlier editions.

The first exporter wrote a base edition number and the changed tiles. In the first field trial it confused editions 6
and 16, and the wrong map opened. After that error was fixed, the trial passed on a tablet that had both editions.

The park used for the trial produced a 38 MiB file, mostly unchanged tiles. Field crews take a small set of maps on one
supply trip, and the tablets have room for that set. When neighboring parks join the program, crews may need the whole
district on one trip.

### Goals

- **G1**. A ranger can take only the requested edition and open it offline, even after earlier editions are deleted.

## Decision

We will store every tile needed to draw an edition in that edition's exported file.

### Terms

- **needed tile**: a tile that is part of the map of the exported edition, whether it last changed in that edition or in
  an earlier one.

### Rules

#### Export and import

- **R1** (`archive`). The exporter stores every needed tile in the exported file. One stored copy of a tile may be used
  in several places within the same file.
- **R2** (`archive`). The importer draws an edition from its exported file alone, without network access or any other
  edition's data.

### Justification

A file that holds every needed tile still opens after earlier editions are deleted (G1). The files are larger, and the
tablets have room for the set of maps that crews take on one supply trip.

### Alternatives considered

- **A1. Export a base edition number and only the changed tiles.** Rejected by R1 and R2. Fixing the edition number
  error does not remove the dependency on the base edition. In a trial after the fix, a tablet that received only
  edition 16 showed the new bridge but left the surrounding forest blank. The forest tile had last changed in edition 6.

## Consequences

Negative:

- Exported files repeat tiles that have not changed between editions. This uses more tablet space so that each file
  opens on its own.
- The tablet space needed for a whole district is not established. Proposed review condition: before neighboring parks
  join the program, measure the district's set of exported files against the space available on the tablets.
```

---

**Message to you**

I wrote one new record and left its status as `Proposed`. The notes say the team chose this design on April 9. If that choice counts as sign-off, I can mark it `Accepted`; please give me the acceptance date, including the year. There are no open points in the record.

- **Left out of the rules:** writing tiles in row order was a debugging convenience, so the code is free to change it. The mix-up between editions 6 and 16 was a bug that the notes report as fixed, so it appears only as history.
- **Review condition:** the district-size check under Consequences is my proposal. The notes don't record that the team agreed to it.
- **Confirmation:** the notes name no automated tests, so the record has no Confirmation section. A useful test for ADR-0001 R1 and ADR-0001 R2 would export edition 16, where some tiles last changed in edition 6. It would then import the file on a clean, offline device and check that the whole map draws.
