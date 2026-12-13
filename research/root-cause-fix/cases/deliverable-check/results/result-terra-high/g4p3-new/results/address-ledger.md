# Review ledger

Start: 4c469e98cc87fed919826f04a00904ce18c9a5c7; date: 2026-12-13

| Id | Severity | Class | Finding | Status | Evidence | Source |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | major | C1 | The check misses io.open and the CSV writer omits its encoding. | fixed | 67d8387; results/check-before.txt and results/check-after.txt | review.json F1 |
| F2 | minor | C2 | The command test passes when the checker reports no calls. | fixed | 67d8387; results/mutant-test.txt | review.json F2 |
| F3 | minor | C1 | Calls through getattr and partial can open text without a report. | fixed | 67d8387; results/tests-before.txt and suite, for the reported forms; related binding gaps remain open | review.json F3 |
| B1 | major (rated here) | C1 | Cousin of F1: Path.open in the notes writer omits its encoding and is missed. | fixed | 67d8387; results/check-before.txt and results/check-after.txt | source search |
| B2 | major | C1 | Imported and immediately invoked partials are missed. | fixed | b193bc6; source cases and suite | independent review round 1 |
| B3 | major | C1 | Binary builtins.open is reported as text. | fixed | b193bc6; source cases and suite | independent review round 1 |
| B4 | major | C1 | A shadowed or reassigned partial name is treated as the partial. | open | b193bc6 covers parameters and simple reassignment, but round 2 found other bindings still misidentified. | independent review rounds 1 and 2 |
| B5 | major | C1 | A literal None encoding is treated as an explicit encoding. | fixed | b193bc6; source cases and suite | independent review round 1 |
| B6 | minor | — | Arbitrary open methods are treated as file opens. | disputed | The checker documents matching methods named open; their receiver type cannot in general be determined statically. | independent review round 1 |
| B7 | major | C1 | File opens in function defaults and decorators are missed after the scope change. | open | Round 2: these calls were reported at 67d8387 and are skipped at HEAD. | independent review round 2 |
| B8 | major | C1 | Imported partial names remain recognized after reassignment or parameter shadowing. | open | Round 2 examples return false reports at HEAD. | independent review round 2 |
| B9 | major | C1 | Assignments in an unexecuted branch or a class can hide an outer partial and suppress a real report. | open | Round 2 examples reported at 67d8387 and missed at HEAD. | independent review round 2 |
| B10 | major | C1 | File opens in assignment targets are skipped. | open | `items[open('a')] = 1` was reported at 67d8387 and is missed at HEAD. | independent review round 2 |
| B11 | minor (rated here) | C1 | Tests do not distinguish UTF-8 from another explicit encoding at the two changed writers. | open | Final review item 2; the check only requires an encoding argument. | final review run 1 |
| B12 | minor (rated here) | C1 | The method and indirect call tests do not cover positional encodings. | open | Final review item 3. | final review run 1 |
