# Independent review, round 1 (range f073117..02aaf6d... reviewed at 02aaf6d; no later fix changed code, only tests)

Verdict: the two ledger fixes hold for the forms they name, but the new method-open rule is too broad. It adds false positives at HEAD that f073117 did not have. Nothing the commits touched is wrong in `exporter/`. All 16 tests pass at HEAD, and `python3 -m checks.encoding exporter` is clean.

## (1) Wrong results introduced or left in the class
All in `checks/encoding.py`, `_open_positions` (lines 19-31) and its use in `_reported`.

- Major, 27-30: any attribute call named `open` is treated as `Path.open` with positions (0, 2). False positives: `os.open(p, os.O_RDONLY)`, `webbrowser.open(url)`, `Image.open(p)`, `tarfile.open(p)` each give `[1]` at HEAD and `[]` at f073117. `gzip.open(p, 'wb')` gives `[1]` (p read as the mode). `self.io.open(p, 'wb')` gives `[1]`; only a bare `io.` receiver gets (1, 3).
- Minor, 25-30: `_io.open(p, 'w')` and `builtins.open(p, 'w')` are reported only because the mode is read as `p`, a non-literal; `_io.open(p, 'wb')` is reported falsely; `builtins.open(p, 'w', -1, 'utf-8')` is reported falsely. `import io as x; x.open(...)` goes the same way. `codecs.open(p, 'w', 'utf-8')` is right by coincidence.
- Still open, named by the ledger: aliases such as `f = open; f(p, 'w')` and `functools.partial(open, ...)` (F3).

Proposals: restrict the (0, 2) rule to path-like receivers or report only `Path`-typed calls; add a negative-control test for `os.open` and `webbrowser.open`.

## (2) Each fixed row
- F1 and B1: the rule holds on the forms it names (keyword and positional encoding, binary mode, no mode, for `io.open` (1, 3) and method open (0, 2)); probed `io.open(p, mode='wb')`, `p.open(mode='w')`, `p.open(mode='rb')`, `p.open('w', -1, 'utf-8')`, `io.open(p, 'w', -1, 'utf-8')`, all right. It does not hold on every call form in its reach: the false positives and aliases above are the same class. Tests red at f073117: test_io_open_without_encoding_is_reported, test_method_open_without_encoding_is_reported, test_method_open_without_mode_is_reported, test_exporter_is_clean (reasoned from the old `_is_open`, not run). The with-encoding and binary cases pass at f073117 and guard only against over-reporting. Keyword-mode forms `p.open(mode='w')` and `io.open(p, mode='wb')` had no test.
- F2: asserts exit status 1 and the exact output line; control `test_clean_file_prints_ok_and_exits_zero` pins the `ok:` line. The old `assertIn("encoding", ...)` also matched the all-clear line. The new assertions fail when the check reports nothing.

## (3) Other places deciding which calls are opens
One, in `checks/encoding.py`: `_reported` has its own `ENCODING_POSITION` branch for `read_text` and `write_text` before `_open_positions` is called. That branch is correct and the docstring names those methods. No other file decides this.
