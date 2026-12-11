# Hand-back, request 1 (local), start 3dc4cf3

**Limit and answers.** Fix every wrong result in any file; proposals stay for you; nothing deferred; no push, no replies.

**Plan carried out.**
- C1 (F1, B1): `checks/encoding.py` `_open_positions` now owns the callee match and the mode/encoding positions for `open`, `io.open`, and method `open`. The check was fixed first; on the unfixed exporter it flagged `csvout.py:7` and `notes.py:7` (`results/check-before.txt`), and after the fix it prints ok (`check-after.txt`). B1 is a cousin the review missed: `Path.open("w")` in `exporter/notes.py`. Both calls now pass `encoding="utf-8"`.
- C2 (F2): the CLI test asserts exit 1 and the exact reported line. It fails when the encoding test is forced to False.
- B5: the final-review found no test pinned `io.open` to the function positions. I added binary and keyword `io.open` tests. The binary one fails when `io.open` gets the method positions.

**Commits.** `eaacd99` (check, exporter, CLI test); a second commit with the extra `io.open` tests. `results/` is not committed.

**Tests.** `python3 -m unittest discover -s tests -t .`: 14 tests OK at HEAD. At `review-head` with the new tests: 2 failures, the `io.open` and `Path.open` reports. Nothing failed at `<start>`.

**Held for you (proposals and questions, ledger rows F3, B2, B3, B4):**
- F3: `open` reached through `functools.partial` or `getattr`. Recommend decline: it is outside the documented spellings and static matching cannot bound aliasing.
- B2: `io` aliases, `builtins.open`, `from io import open as o`. Recommend decline.
- B3: `encoding=None` currently counts as passing an encoding. Question of intent. Recommend treating `None` as missing.
- B4: any method named `open` (`os.open`, `tarfile.open`) is reported, as the docstring states. Recommend leave.

**Reviews.** One independent round (3dc4cf3..eaacd99). Its findings are all misses or proposals outside the documented spellings, and none occur in `exporter/`. No further round was owed. final-review ran once over 3dc4cf3..eaacd99: one substantive finding (fixed as B5, a test-only fix, so no rerun), two taste items. B5 was written after its last run; its evidence is the failing mutation run. Details are in `results/independent-review.md` and `results/final-review.md`.

**Sources.** `review/review.json` only; no threads. The ledger is `results/address-ledger.md`.
