**Path:** `docs/adr/0001-export-each-edition-as-a-self-contained-file.md`

```markdown
# Export each edition as one file that holds every tile needed to draw it

## Status

Proposed

### Owner

<GitHub account of the owner>

### Participants and approvers

- <role, account, and what they approve>

## Context

The editor exports a trail map to a single file. A ranger opens a saved edition offline, months after the map team has
deleted earlier editions.

The first exporter wrote a base edition number and the tiles that changed since that edition. A field trial showed the
cost of that format. One tablet held editions 6 and 16 and opened them correctly. A second tablet received only the
file for edition 16. It drew the new bridge, but the surrounding forest was blank, because that forest tile had last
changed in edition 6 and the file did not contain it.

The export and import code lives in the archive module. The trial park produced a file of 38 MiB when exported with
every tile, and most of those bytes are unchanged tiles. Field crews take a small set of maps on one supply trip, and
the tablets have room for that set.

## Decision

We will make each exported file self-contained: it holds every tile needed to draw the requested edition, and opening
it needs nothing else.

### Terms

- **edition**: one saved version of the trail map, identified by its edition number.
- **tile set of an edition**: every tile the editor draws when it displays that edition, including a tile that last
  changed in an earlier edition.

### Rules

#### Contents of an exported file

- **R1** (`archive`). The exporter writes into the exported file every tile in the tile set of the requested edition.
- **R2** (`archive`). The importer opens an edition from the tiles in the exported file alone. It reads no other file
  and no other edition.

### Implementation notes

Adds no requirement. The exporter may store a tile once and reference it from several places in the file. The file
stays self-contained, because the reference points inside the file.

### Justification

A ranger may have only one file, and the earlier editions may be deleted (R1, R2). The trial showed that a file with
changed tiles only leaves the map incomplete on a tablet that lacks the base edition (R1). Fixing the edition-number
confusion in that format does not remove the dependency on the base edition (R2).

### Alternatives considered

- **A1. Write a base edition number and only the tiles that changed since it.** Rejected by R1 and R2: a tablet that
  holds only edition 16 drew the new bridge and left the forest blank, because the forest tile last changed in
  edition 6. The mix-up of editions 6 and 16 was a defect in the exporter, and the second tablet failed after the fix.

## Consequences

Positive:

- A ranger can copy a single edition to a tablet, and deleting earlier editions does not break a saved export.

Negative:

- An exported file repeats every unchanged tile. The trial park produced 38 MiB, and most of that is unchanged tiles.
  The team accepts this because the tablets have room for the small set of maps a crew takes on one trip.
- If neighboring parks join the program and crews need the whole district on one trip, the total size may exceed the
  room on the tablets. Proposed condition for revisiting this decision: a crew cannot fit the maps for one trip on its
  tablets. The team has not agreed on this condition.
```

**Message to the user**

Questions:
- Who is the owner, and who are the approvers? I left placeholders in **Owner** and **Participants and approvers**.
- Is the April 9 decision accepted? I set the status to `Proposed`. The record has no open points, so once the team signs off you can set `Accepted` and add the Date heading.
- Do you agree with the revisit condition in **Negative** (a crew cannot fit one trip's maps on its tablets)? I proposed it, and the notes don't state it.

What I left out and why:
- **Row-order tile writing:** I gave it no rule. It was a debugging convenience, so it only retells what the first exporter did.
- **Edition 6 and 16 mix-up:** I treated it as an exporter defect that is already fixed, so it has no rule or issue. It appears only as history under A1.
- **Sharing tiles within the file:** I put it in **Implementation notes** as an option, because the notes say "may". It is not a requirement.
- **Confirmation:** I left the section out because no check exists yet. Two tests would cover the rules. For R1, export edition 16 of a fixture where a tile last changed in edition 6, and assert that the tile is in the file. For R2, import that file in an environment with no other editions, and assert that every tile draws.
- **Reading guide:** the repository has no guide, so I added none. Adding one commits the team to the `Implements` and `Defers` trailers on code changes, and I'd need your agreement first.
