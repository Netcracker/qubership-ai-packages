# Task

Write a short ADR in English from the project notes below. Give the path and content of each file you would
write, followed by a message to the user. Put any questions in that message and finish in one turn.

## Project notes

A field guide editor exports a trail map to a single file. A ranger can open any saved edition offline,
months after the map team has deleted earlier editions. The editor has no existing ADRs. The export and
import code lives in the archive module.

- April 3. The first exporter wrote a base edition number and the changed tiles. The field trial opened
  the wrong map because the exporter confused editions 6 and 16.
- April 5. After the number fix the trial passed with both editions on the tablet. A different tablet
  received just edition 16. It showed the new bridge but left the surrounding forest blank. The forest
  tile had last changed in edition 6.
- April 9. The team chose to store every tile needed to draw the map in the exported file. A ranger can
  take just the requested edition. The editor may still share tiles within the file. The first exporter
  wrote the tiles in row order to simplify debugging.
- April 12. The park used for the trial produced a 38 MiB file. Most of those bytes are unchanged tiles.
  Field crews take a small set of maps on one supply trip. There is room on the tablets for that set.
  When neighboring parks join the program crews may need the whole district on one trip.
