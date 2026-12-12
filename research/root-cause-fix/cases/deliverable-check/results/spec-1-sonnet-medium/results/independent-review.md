# Independent review

## Round 1 (range bfcae45..a83e78d)

I found one new wrong result in the fixed class and some false negatives that were already there. Both F1/B1 and F2 hold, and each named test fails without its fix. Full suite passes at a83e78d (12 tests).

**W1. False positives on any method named `open` that isn't `Path.open` (`checks/encoding.py:23-26`, minor to moderate).**
- `_open_positions` treats every `X.open(...)` other than `io.open` as `Path.open`, with the mode at position 0 and the encoding at position 2.
- `os.open('a', os.O_RDONLY)` returns `[2]`; `webbrowser.open('http://x')` returns `[2]`; `z.open('a')` (a ZipFile member) returns `[1]`.
- `os.open('a', os.O_RDONLY, 0o644)` returns `[]`: the third argument is read as the encoding.
- At bfcae45 all of these returned `[]`. The commit introduced them.
- Nothing in `exporter/` is affected today.

Cases the check still misses (also missed at bfcae45; F3 covers only partial/getattr):
- `from io import open as o; o('a','w')` returns `[]`.
- `o = p.open; o('w')` returns `[]`.
- `os.fdopen(1,'w')` returns `[]`.
- `tempfile.NamedTemporaryFile('w')` returns `[]`.
- `open('a','w',encoding=None)` returns `[]`, although `None` means the locale encoding.

Proposals, not defects:
- Limit the non-`io` `.open` rule to receivers it can recognise as a `Path`.
- Or accept the false positives and say so in the docstring.
- Resolve `from io import open as o` and `import io as _io` (`_io.open('a','w','b')` would misplace the positions).
- Reflow the docstring line added at `checks/encoding.py:4`.

Fixed rows: F1/B1 hold for the three spellings named; F2 holds (stubbing the check makes the new test fail; the old `assertIn("encoding", stdout)` passed on a stub). Tests against the old check: `test_io_open_without_encoding_is_reported` and `test_path_open_without_encoding_is_reported` fail; the negative controls pass. `test_exporter_is_clean` passes against the old check because the old check could not see the calls.

Where calls are decided to be opens: `_open_positions` owns `open`, `io.open` and `.open`; `_reported` still decides `read_text`/`write_text` through `ENCODING_POSITION`; the docstring and README restate the rule in prose.

## Round 2 (range bfcae45..d3bd1a2)

**Wrong results the commits introduced or left**

1. `checks/encoding.py:23-34`, `_open_positions`, major. The B2 fix excludes `os.open` and `webbrowser.open` by the receiver's literal name. Every other receiver gets the `Path.open` positions and is reported as a text open. Results (all `[]` at bfcae45):
   - `from os import open` then `open('a', 0)` returns [2].
   - `a.os.open('a',0)`, `self.os.open('a',0)`, `os.path.open('x')` return [1].
   - `webbrowser.get().open('u')` and `wb.open('http://x')` return [1].
   - `gzip.open('a')`, `tarfile.open('a.tgz')`, `shelve.open('x')` return [1].
   - `zf.open('x')`, `Image.open('x.png')` return [1].
   - `gzip.open(p,'rt',9,'utf-8')` returns [1] (gzip's encoding is the fourth argument).
   - `codecs.open('a','w')` returns [1], correct only by accident of position.
   The rule says "a method named `open`", so some of these follow the rule as written. This is the same cause as P1.
2. `_arg` and `_reported`, minor. `p.open(*a)` and `open(**k)` return [1] although the mode and encoding may be in the unpacked arguments; `open('a','w',-1,*r)` returns [], so starred arguments are treated inconsistently.
3. Decision points: besides `_open_positions` and the `ENCODING_POSITION` table, `_reported` checks `func.attr in ENCODING_POSITION` before it calls `_open_positions`, `check_source` selects every `ast.Call` without scope or imports, and `NOT_TEXT_OPEN` is a third table.

Tests with the fix removed: restoring the bfcae45 `exporter/` fails `test_exporter_is_clean`; restoring the bfcae45 `checks/` fails the io.open and Path.open tests; `NOT_TEXT_OPEN = set()` fails `test_os_and_webbrowser_open_are_not_reported`; the F2 test fails without the check. No test covers the reported cases in item 1.

Proposals:
- Report `open` only for a bare `open`, an `io.open` call, and a receiver that is provably a Path.
- Resolve `from io import open as o`, `from os import open`, `import io as i` through the imports.
- Do not report calls that carry `*args` or `**kwargs`, or report them all.
- Add negative tests for `gzip.open`, `zf.open`, `a.os.open` and `webbrowser.get().open`.
