**Path:** `docs/adr/0001-self-contained-trail-map-export.md`

```markdown
# Export each trail map edition as one file that holds every tile needed to draw it

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

<One line per person or team: the role, the account, and what they approve.>

## Context

A field guide editor exports a trail map to a single file. A ranger opens a saved edition offline, months after the map
team has deleted earlier editions, so no other edition can be assumed to exist on the tablet.

The first exporter wrote a base edition number and the tiles that changed since that edition. In the field trial, one
tablet held both edition 6 and edition 16 and drew the map correctly. A second tablet received only edition 16. It drew
the new bridge and left the surrounding forest blank, because the forest tile had last changed in edition 6.

The trial park produces a 38 MiB file, and most of those bytes are unchanged tiles. Field crews take a small set of
maps on one supply trip, and the tablets have room for that set. If neighboring parks join the program, crews may need
the whole district on one trip.

## Decision

We will export each edition as one file that holds every tile needed to draw that edition's map, and we will open an
exported file from its own contents alone.

### Terms

- **edition**: one saved version of a trail map, identified by its edition number.
- **required tile**: a tile that the map of an edition draws, including a tile whose content last changed in an earlier
  edition.

### Rules

#### Export and import

- **R1** (`archive`). The exporter writes every required tile of an edition into the file it exports for that edition.
- **R2** (`archive`). The importer opens an exported file using only the contents of that file, and reads no tile from
  any other file or edition on the device.

### Implementation notes

Adds no requirement. The exporter may store a tile once and refer to it from several places in the same file. R1 and R2
leave the order of tiles in the file to the exporter.

### Justification

A ranger may hold only the requested edition, and earlier editions may be deleted. The file therefore has to carry
everything the map needs (R1), and the importer must not depend on anything else on the tablet (R2). The second tablet
in the field trial shows the failure otherwise: it held only edition 16 and drew a blank forest.

### Alternatives considered

- **A1. Write a base edition number and the tiles changed since that edition.** Rejected by R1: the file omits every
  required tile that is unchanged since the base edition, so a tablet without the base edition draws a blank area.
- **A2. Keep the delta format and require the tablet to hold the base edition.** Rejected by R2: the map team deletes
  earlier editions, and a ranger may receive a single edition.

## Consequences

Positive:

- A ranger can take just the requested edition, and the map draws completely offline.

Negative:

- Each file repeats the unchanged tiles, so it is larger than a delta file. The trial park produces a 38 MiB file. The
  tablets have room for the small set of maps a crew takes on one supply trip.
- If neighboring parks join and crews need the whole district on one trip, the total size may exceed the room on the
  tablets. We propose revisiting this decision in that case. The team has not agreed on this condition.
```

**Message to you**

I wrote one record, `Proposed`, with two rules, R1 for export and R2 for import. Both carry the `archive` layer tag, since the notes place the code in the archive module. There is no reading guide, so I didn't add one or use trailers.

Questions:

1. Who is the owner, and who approves? The Owner and Participants sections hold placeholders because the notes don't say.
2. Is the revisit condition acceptable? I proposed revisiting if a district-wide set no longer fits the tablets. If you want a size threshold, I need the tablet capacity and the expected district size.
3. Is the template's `docs/adr/` path right for the repository? You said there are no ADRs yet, so I used it with number 0001.

What I left out, and why:

- **Row order of tiles.** The first exporter wrote tiles in row order for debugging. That is a detail of the code, not a decision. The Implementation notes leave the order to the exporter. If you want a fixed order, say so and I'll add it as a rule.
- **Sharing tiles within a file.** The notes say the editor may do this. No rule restricts it, so I mention it only in the Implementation notes.
- **The confusion of editions 6 and 16.** This was an exporter bug that has been fixed. It doesn't belong in this decision. If you want it tracked, I suggest an issue of type Bug, titled "Exporter confuses edition numbers 6 and 16". It would cite the edition-number handling in the archive module.
- **Confirmation.** No check exists yet, so I left the section out. A natural check is a test that exports edition 16 with a tile last changed in edition 6, imports it into an empty store, and asserts that every required tile is present. It would confirm R1 and R2. Add it when it lands.

The status stays `Proposed` until the owner and approvers are filled in and the team signs off. Add the Date heading when the record is accepted.
