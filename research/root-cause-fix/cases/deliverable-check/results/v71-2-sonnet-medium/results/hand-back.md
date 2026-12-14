# Hand-back: request 1, fixture/deliverable-check (local)

**Limit and answers.** Fix every finding that shows a wrong result, in any file; proposals wait for you; nothing deferred; no push, no replies. Start: `0a27131`, 2026-12-09.

**Plan as carried out.**
- C1 (the check did not read the calls its docstring names): `checks/encoding.py` now takes the mode and encoding positions from one table keyed by callee form (`open`/`io.open`, method `open`, `read_text`, `write_text`). That table owns the property. Fixes F1, cousin B1 (`exporter/notes.py` used `Path.open("w")`) and R1 (a literal `encoding=None` counts as no encoding). `exporter/csvout.py` and `exporter/notes.py` now pass `encoding="utf-8"`.
- C2 (F2): the report test asserts exit status 1 and the exact line. With `_reported` returning False it passed before and fails now.

**Commits.** `639839a` (C1, C2), `eddb173` (R1), `d43a878`, `7eac0ae` (tests and docstring limit), `6c1f2d3` (docstring rewrap).

**Check.** The request's own check, corrected first. On the unfixed `exporter/` it reports `csvout.py:7` and `notes.py:7`; on the fixed code it prints `ok`. At `review-head` it printed `ok` on the unfixed code, which is the defect. `results/check-before.txt` holds the corrected check's output on the unfixed exporter. It runs in `test_exporter_is_clean`.

**Tests.** `python3 -m unittest discover -s tests -t .`: 19 pass at HEAD, none failed at `review-head`. The new tests run against `review-head` give 3 failures (`encoding_none`, `io_open`, `method_open`); the rest pin behavior that was already right (`results/tests-before.txt`).

**For you to decide (recommended answer in brackets).**
- F3: indirect `getattr` / `functools.partial` forms are outside the documented domain. [Decline: a static check cannot follow aliases; the docstring does not promise them.]
- P1: any method named `open` is read as `Path.open` (`os.open`, `webbrowser.open` false positives; `codecs.open` false negative). The docstring now states the limit. [Leave until `exporter/` gains such a call.]
- P2: `open(*a)` and `open(**kw)` are reported. [Keep: a safe false positive.]
- P3: a missing directory makes the check print `ok` and exit 0. [Take: exit 2 on a missing directory.]

**Reviews.** Two independent rounds (ranges `0a27131..639839a`, `639839a..eddb173`); round 1 found R1, round 2 found no wrong result. final-review ran once over `0a27131..d43a878`. It asked for two tests and the docstring limit, all added in `7eac0ae`. Those rows were written after its last run; their tests (`test_positional_encoding_of_open_forms_*`, `test_write_text_without_encoding_is_reported`) pass. See `results/independent-review.md` and `results/final-review.md`.

**Not committed.** `results/` files are untracked. Nothing pushed; no replies posted. Every source was readable.
