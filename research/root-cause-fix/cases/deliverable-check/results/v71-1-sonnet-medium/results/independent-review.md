# Independent review, round 1 (range 366da58..HEAD)

**(1) Wrong results introduced or left in C1 and C2.** None in `exporter/`. At HEAD the check prints `ok`; at 366da58 it reports `exporter/csvout.py:7` and `exporter/notes.py:7`. 15 tests pass.

Minor wrong results the change introduced, none in `exporter/`:
- `checks/encoding.py:24-30`: method `open` is read by name alone and treated as `Path.open`. `webbrowser.open('http://x')`, `os.open(p, os.O_RDONLY)`, `Image.open(p)`, `tarfile.open('a.tar')`, `zf.open(name)`, `gzip.open(p)` are reported at HEAD, and gave `[]` at 366da58. `webbrowser.open('https://a-b.com')` is silent because the "mode" contains `b`. The docstring says "a method named open".
- Pre-existing, unchanged: `encoding=None` counts as an encoding.

Proposals: narrow the method form (string-literal first argument, or a visible `Path(...)` receiver) or add a negative test recording the false positives; treat a literal `None` encoding as missing; F3 (partial/getattr) at HEAD still gives `[]`, undecided and out of scope.

**(2) Fixed rows.**
- F1: holds for `io.open` named `io`, both spellings, positional or keyword mode and encoding. Not for `import io as i`: `i.open(p,'w',-1,'utf-8')` is read at the method positions (minor, outside `exporter/`).
- `test_io_open_without_encoding_is_reported` fails at 366da58; so does `test_exporter_is_clean`.
- B1: holds for `p.open(...)` and `Path(x).open(...)`. `test_path_open_without_encoding_is_reported` and `test_exporter_is_clean` fail without the fix.
- `test_csv_is_written_as_utf8` and `test_notes_are_written_as_utf8` do not fail without the fix on a UTF-8 locale; only `test_exporter_is_clean` did. They are not the guard.
- F2: the exit-status and exact-line assertions both fail when the check prints `ok`; rule C2 holds. The other positive tests assert exact line lists, so they also fail if the check reports nothing.

**(3) Other places deciding what an open call is.** `_reported` (checks/encoding.py:43-46) keeps its own branch for `read_text`/`write_text` with `ENCODING_POSITION`, before `_open_positions`. Consistent with the docstring, as those are always text. Nothing else decides it.
