**Path:** `docs/adr/0001-self-contained-edition-export.md`

```markdown
# Write every tile an edition needs into its exported file

## Status

Proposed

### Owner

TBD

### Participants and approvers

TBD

## Context

The field guide editor exports a trail map as a single file. A ranger opens a saved edition offline, months after the map team has deleted earlier editions.

The first exporter wrote a base edition number and the tiles that changed since that edition. A field trial showed two problems with it. The exporter confused editions 6 and 16, which was a bug and has since been fixed. A tablet that held only edition 16 also showed the new bridge but left the surrounding forest blank, because the forest tile had last changed in edition 6.

Exporting every tile makes the file larger. The trial park produces a 38 MiB (39845888 bytes) file, and most of those bytes are unchanged tiles. Field crews carry a small set of maps on one supply trip, and the tablets have room for that set. When neighboring parks join the program, crews may need the whole district on one trip.

## Decision

We will write every tile needed to draw an edition's map into that edition's exported file. A ranger can then open the file without any other edition or file.

### Terms

- **edition**: a saved version of the trail map, identified by an edition number.
- **exported edition file**: the single file that the editor writes for one edition.
- **needed tile**: a tile that the map of an edition refers to, including a tile that has not changed since an earlier edition.

### Rules

#### Export and import

- **R1** (`archive`). The export of an edition writes every needed tile of that edition into its exported edition file.
- **R2** (`archive`). The import of an exported edition file reads the needed tiles of the edition only from that file.

### Justification

R1 keeps the blank-forest case from the field trial from recurring: the file carries the forest tile even when it last changed in an earlier edition. R2 makes the guarantee hold on a tablet that never had the other editions, including after the map team deletes them.

### Alternatives considered

- **A1. Write a base edition number and only the tiles changed since that edition.** Rejected by R1 and R2: the import then needs the base edition on the same tablet, and the trial tablet that held only edition 16 drew a blank forest.
- **A2. Keep the delta format and require crews to carry the base edition with every delta file.** Rejected by R2: it fails once the map team deletes the base edition, and it fails on any tablet that lacks it.

## Consequences

Positive:

- A ranger can take just the requested edition, and the file stays usable after the map team deletes earlier editions.

Negative:

- Each exported edition file repeats the unchanged tiles, so files are large. The trial park produces a 38 MiB (39845888 bytes) file.
- Tablets have room for the small set of maps that a crew carries today. If neighboring parks join and crews need the whole district on one trip, the files may no longer fit, and this record does not address that case.

### Implementation notes

Adds no requirement. The exporter may store a tile that appears several times in one file once and refer to it from each place. This keeps the file smaller and satisfies R1 and R2. The first exporter wrote tiles in row order to simplify debugging, and that order may stay.
```

**Message to the user**

I wrote one record, with status `Proposed`. The repository has no ADRs, so I used `docs/adr/`, the full template, and the number 0001. I have these questions:

1. **Owner and approvers.** Who is the owner (a GitHub account), and who approves the decision? I left both as `TBD`. Once the team signs off, set the status to `Accepted` and add the date.
2. **Layer name.** The rules carry the tag `archive`, taken from the module name in your notes. There is no repository guide that maps layers to paths. If you want one, I need your agreement that every change to code under the mapped paths ends its commit message and pull request description with `Implements:` and `Defers:` trailers. I did not add a guide.
3. **District-wide trips.** Is there a size limit or a trigger for revisiting this decision when neighboring parks join? I listed the possible overflow under Negative and did not make it an open point, because it does not change R1 or R2. If the team wants to decide it now, say so, and I will add an open point. A file format that shares tiles across editions would replace R2, so it would need a new record.

I left some things out of the record:

- **Edition 6 and 16 mix-up.** This was a bug that has been fixed, so it gets no rule. If the fix has no regression test or issue yet, I suggest opening a Bug issue titled "Exporter confuses edition numbers 6 and 16". The contract it departs from is that an edition number identifies exactly one edition.
- **Row order of tiles.** This is a debugging convenience of the first exporter, so it is not a rule. It appears only in Implementation notes.
- **Sharing tiles within a file.** The notes say the editor may do this, so it is permitted and not required. It appears only in Implementation notes.
- **Confirmation.** I left this section out because I could not see an existing check. I suggest an `archive` test that exports an edition whose forest tile last changed in an earlier edition. The test then imports the file on a store that holds no other edition. It passes when the import finds every needed tile. That test would confirm R1 and R2, and it can join the record when it lands.
