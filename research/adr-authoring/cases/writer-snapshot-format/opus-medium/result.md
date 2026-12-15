**File: `docs/adr/0001-store-every-tile-in-the-exported-trail-map.md`**

```markdown
# Store every tile needed to draw a trail map edition in its exported file

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <Role>, <GitHub account>: approves R1 to R3.

## Context

The field guide editor exports one edition of a trail map to a single file, and the archive module holds the export
and import code. A ranger opens a saved edition on a tablet with no network, sometimes months after export. By then
the map team may have deleted the earlier editions.

The first exporter wrote a base edition number and the tiles that had changed since that edition. Two field trials
showed what this format costs:

- April 3: the exporter confused editions 6 and 16, and the field trial opened the wrong map.
- April 5: after the edition number was fixed, the trial passed on a tablet that held both editions. A second tablet
  received only edition 16. It showed the new bridge and left the surrounding forest blank, because the forest tile
  last changed in edition 6.

On April 12 the park used for the trial produced an exported file of 38 MiB, and unchanged tiles made up most of it.
Field crews take a small set of maps on one supply trip, and the tablets have room for that set.

## Decision

We will make each exported file self-contained. It will hold every tile needed to draw the edition it carries, so a
ranger can open that edition with no other edition on the tablet.

### Terms

- **edition**: one saved version of a trail map, identified by its edition number.
- **exported file**: the single file that the archive module writes for one edition.
- **tile needed to draw the edition**: any tile that the edition's map shows, including a tile that last changed in an
  earlier edition.
- **stops the import**: the editor opens no map from the file and shows an error.

### Rules

#### Export

- **R1** (`archive`). The exporter writes every tile needed to draw the edition into the exported file.

#### Import

- **R2** (`archive`). The importer draws an edition from its exported file alone. It reads no tile from another
  exported file or from another edition stored on the device.
- **R3** (`archive`). When an exported file lacks a tile needed to draw its edition, the importer stops the import,
  and the error names the edition and the missing tile.

### Implementation notes

Adds no requirement. The exporter may store a tile once within a file and refer to that copy everywhere the map uses
it. To test R1 and R2 together, export edition 16 from a store that also holds edition 6. Then import the file into an
empty store and compare the drawn map with the map drawn in the editor. A tile that last changed in edition 6, such as
the forest from the April 5 trial, must appear.

### Justification

A ranger may hold only the requested edition, and the editions it was built from may no longer exist. The map can only
be drawn correctly if the file carries every tile it shows (R1) and the importer does not rely on other editions being
present (R2). The April 5 failure was silent: the map opened with a blank area and no error. R3 turns a missing tile
into an error, so the ranger does not trust an incomplete map.

### Alternatives considered

- **A1. Export a base edition number and the tiles changed since that edition.** Rejected by R1: the file lacks every
  unchanged tile. Fixing the confusion between editions 6 and 16 did not make this format acceptable. On April 5 the
  fixed exporter still produced a blank forest on a tablet without edition 6.

## Consequences

Positive:

- The map team can delete old editions without breaking files that rangers already hold.

Negative:

- Exported files grow with the size of the map, not with the size of the change. The trial park measured 38 MiB, and
  most of it was unchanged tiles. Tablets have room for the small set of maps that crews take on one supply trip.
- When neighboring parks join the program, crews may need every map of the district on one trip, and the tablets may
  not hold them all. This record proposes reviewing the decision before the first neighboring park joins. The team has
  not agreed on that trigger yet.

## Open points

- **O1.** Is R3 worth its cost? This depends on whether files in the delta format of A1, or files damaged in transfer,
  can reach a tablet. If they cannot, R1 alone prevents a missing tile and R3 can go. The answers are to keep R3 or to
  remove it. The map team decides. Affects R3.
- **O2.** Is review before the first neighboring park joins the right trigger for revisiting this decision? The
  alternative is a size limit per supply trip. The map team decides. Affects no rule.
```

---

I drafted ADR-0001 as `Proposed` at `docs/adr/0001-store-every-tile-in-the-exported-trail-map.md`. I need a few things from you:

1. **Owner and approvers:** who owns this record, and who approves it? I left placeholders for their GitHub accounts and roles.
2. **O1, the missing-tile error (R3):** can a file from the old delta exporter, or a damaged file, reach a ranger's tablet? If not, R3 costs code and a check without preventing anything, and I'll remove it.
3. **O2, the review trigger:** the notes say crews may need the whole district on one trip. Reviewing the decision before the first neighboring park joins is my suggestion, not something the team agreed. Please confirm it or name a different trigger.

Some items from the notes are not rules, on purpose:

- **Row-order tiles:** the exporter writes tiles in row order to make debugging easier. That describes how the code works, not a decision, so I left it out of the rules.
- **Sharing tiles within a file:** this is allowed because no rule forbids it. The Implementation notes mention it as an option.
- **Edition 6 vs 16 mix-up:** that was a bug in the old exporter, and the new format no longer uses a base edition number. The record covers it as history under Context and A1, with no rule of its own.
- **38 MiB:** the notes give only "38 MiB", so I used that figure and didn't calculate a byte count.
