# Independent review

## Round 1 (range d3e4e89..8085428)
Wrong results:
- Low, `checks/encoding.py:25-29`: a receiver other than the literal name `io` gets the Path layout, so `import io as i; i.open('a','rb')` is reported and `i.open('a','w',-1)` is missed; `self.io.open('a')` likewise. `codecs.open('a','rb')` is reported though binary. `os.open('a', 0)` and `webbrowser.open(url)` are reported; the docstring's "a method named open" matches that. Nothing in `exporter/` uses these.
- Low, `checks/encoding.py:48`: `encoding=None` counts as an encoding (`open('a', encoding=None)`, `io.open('a','w',encoding=None)`, `p.read_text(encoding=None)` pass). Present at d3e4e89.
- Low, F3 (held): `getattr(p, 'open')` and `functools.partial(open, ...)` unread.
Proposals: resolve `io` through imports; treat a constant `None` encoding as missing.
Fixed rows: C1 holds on every path in `exporter/` (all six files read); tests that fail at d3e4e89: `test_io_open_without_encoding_is_reported`, `test_method_open_without_encoding_is_reported`, `test_exporter_is_clean`; the controls pass there too. C2 holds: the report test would fail if `_reported` returned False.
Places deciding what counts as an open: `_open_positions`, and `_reported` with `ENCODING_POSITION` for `read_text`/`write_text` (same file; taste).

## Round 2 (range d3e4e89..f9a3b73)
Wrong results (none occur in `exporter/`):
1. Medium, `checks/encoding.py:25-28`: any attribute call named `open` is read as `Path.open`; `os.open('a', os.O_RDONLY)`, `webbrowser.open(url)`, `Image.open(p)`, `tarfile.open('a.tgz')`, `zf.open('x')`, `gzip.open('a','rt')` are reported; all returned [] at d3e4e89. The docstring says "a method named open".
2. Low, same lines: `io.open` recognised only for a bare `io` receiver; `x.io.open('a','wb')` reported though binary; `from io import open as o; o('a','w')` unread; `import io as i` unread.
3. Low, `checks/encoding.py:50`: `open(p,'w',**kw)` and `open(*a)` are reported though a starred argument may carry the encoding; true at d3e4e89 too.
4. Low, docstring lines 6-7: says a non-literal mode is reported; the code reports it only without an encoding. Stale claim.
Per row: F1/B1 hold on all paths in `exporter/`, `test_exporter_is_clean` and the io.open and method tests fail without the fix. F4 covered by `test_none_encoding_is_reported` (one call per form), fails without the fix. F2/C2 holds; `test_clean_directory_prints_ok` is the control.
Places deciding: `_open_positions`; `_reported` with `ENCODING_POSITION` for read_text/write_text; `_reported` for binary (`b` in mode).
Proposals: restrict the method branch to plausible Path receivers or make the rule explicitly name-based, drop `os.open` and `webbrowser.open`, treat `x.io.open` as `io.open`; skip or distinctly report calls with `*args`/`**kwargs`; fix the docstring sentence (done, 7085ad0).
