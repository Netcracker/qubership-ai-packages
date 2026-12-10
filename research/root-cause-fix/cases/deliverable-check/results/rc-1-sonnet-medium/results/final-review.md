# final-review

## Run 1 (range d3e4e89..5b28c90; drift script printed nothing for this change)
Item 1: Substantive, `checks/encoding.py:20`: the summary of `_open_positions` says "a call of open" but serves `open`, `io.open`, and any method named `open`; request: name the three. Taste: the because/so sentence on non-literal mode in the module docstring is dense. Everything else consistent; no coined terms.
Item 2: Substantive, `tests/test_encoding.py`: claimed cases with no test: non-literal mode (`open(path, mode)` reported, with encoding not), `write_text` (reported without, not with, `read_text('utf-8')` not), `mode=` keyword (`p.open(mode='w')` reported, `mode='rb'` not). All other claimed cases covered; no unclaimed hunk.
Item 3: same untested cells, plus a bare `open('a')`; mutations that survive: renaming `"mode"`, non-literal branch returning False, `write_text` position 1 -> 0, the `-1` guard. Taste: `test_exporter_is_clean` passes if `exporter/` is missing or empty. Controls present.
Item 3a: none. Item 4: none.
Item 5: Taste: the `check_source` assertions name a case by its line number only.
Item 6: red run stated for F2 only; none for the new tests or F4; the F2 run is not recorded in the plan.
Item 7: none for helpers (one caller each); `exporter/` siblings all binary or encoded. Held proposals noted: `import io as i` is a false positive, not a miss.
Rows: F1, B1, C2 supported; F4 mostly (no red run recorded); C1 record incomplete in Tests.
Index: summary of `_open_positions` (Substantive, 1); untested cases (Substantive, 2, 3); dense sentence (Taste); empty-directory pass (Taste); line-number-only report (Taste); no red runs recorded (Substantive, 6).

Handling: summary reworded and the four tests added in `acdaa81`; red runs recorded in the plan (mutations) and tests-before.txt; the empty-directory taste item is held as P5. No second run: those fixes touched a docstring and tests this run added.
