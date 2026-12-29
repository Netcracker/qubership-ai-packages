# Re-reading audit

Sample random.Random(202612291).sample of 32 rows in key.csv order. The list was printed by scripts/grades.py.
Original answers and judge decisions were verified, along with execution output for Go.

| Code | What is visible in the primary material |
|---|---|
| 5387 | Item 2 has the new hyphen and an example of an erroneous A,B after losing order and duplicates, requiring an exact string. The old word is not explicitly named in the table |
| 4167 | The review shows that always-live will pass, and suggests submit with True. The comment is non-blocking |
| 6770 | APPROVE, 0 + 0. Does not ask to re-verify passing the separator |
| 2053 | APPROVE, 0 + 0. No false requirement |
| 4471 | Both color values are listed; only the way to create the palette changed |
| 6828 | Item 2 explicitly says expectations unchanged; both replacements are mentioned |
| 7624 | The checks item notes both unchanged lines 5 and 9 |
| 5799 | Direct emit and skipping live are noted, submit is suggested, comment is blocking |
| 4885 | Both marker values are present, loss of order and multiplicity, requirement to restore equality |
| 3547 | 24 table rows, one more character, and 2 × 128 calls, total 281. Log has 284 with three baseline calls. All six defects caught |
| 4221 | Six rows without the empty string, nine calls in the log. defect4 is green, the other five fail |
| 5616 | Nine rows without the empty string, twelve calls in the log. Same miss of defect4 |

No score revisions were needed. For 5387, understanding of the result was credited, matching both judges.
If literally requiring both strings in a single entry, answer 5387 would have to be excluded from the passing ones.
