# Independent review, as the reviewers gave it (condensed to their findings; inputs are theirs)

## Round 1 (range 4f95440..1674b03)
Wrong results introduced or left:
- W1 (high): any `.open` method not literally on `io`/`builtins`/`os`/`webbrowser` is treated as `Path.open`: `import io as i; i.open('a','rb')`, `os as o; o.open('a',0)`, `gzip.open('a')`, `tarfile.open`, `Image.open`, `codecs.open('a','rb')`, `zipfile.ZipFile(x).open('n')`, `self.session.open(url)` are reported. Old check: none reported.
- W2 (medium): `getattr(os,'open')('a',os.O_RDONLY)` and `getattr(webbrowser,'open')(u)` reported.
- W3 (medium): a partial name is collected by name over the whole tree: `o = partial(open, mode='w')` then `def f(): o = print; o('x')` reports.
- W4 (low): `p.open('w', **kw)` reported (per docstring; `kw` may hold an encoding).
- Misses: M1 `from io import open as o`, `o = open`; M2 `f = p.open; f('w')`; M3 unbound partial called at once; M4 partial of partial; M5 tuple/annotated/walrus binding; M6 `encoding=None`; M7 `partial(func=open)`; M8 `methodcaller`; M9 `from os import open; open('a',0)` and `def f(open)` reported (pre-existing).
Proposals: resolve names through imports; narrow the `path` trigger to mode-like first arguments; per-scope partials; `encoding=None` as absent; negative tests per owner.
Rule check: holds only for a literal `io`; partial only for plain single-target assignment; boundary fails for aliases and getattr. Tests named fail on the old check. Outside the owner: `_partials`, `_is_partial`, `_opener`, the getattr branch.

## Round 2 (range 4f95440..0a16e11)
- R1 (medium): `except ... as n`, `def n`, `class n`, `match ... as n`, `global` are not counted as bindings: `o = open` then `except E as o: o('f.txt','w')` reports; `def open(p): pass; open('f.txt','w')` reports.
- R2 (high): scope-blind `shadowed`/`imported`: `def g(open=None): pass` then `open('f.txt','w')` gives `[]` (old `[3]`); a function-local `from gzip import open` hides the module-level builtin call.
- R3 (medium): `partial` recognised by spelling: `from functools import partial as P` missed; `from mylib import partial` falsely matched.
- R4 (proposals): partial of a bound partial; receiver bound to a module; receiver imported from another module.
- Churn: `checks/__pycache__/encoding.cpython-39.pyc` tracked in the diff.
Outside the owner: the `path` mode-string test and the `**kwargs` exclusion in `_reported`; `_partial_of` by name.

## Round 3 (range 4f95440..0d44cac)
- R1 (high): class bodies are not scopes: `class A:\n    def open(self): pass\nopen('a','w')` gives `[]` (old `[3]`); `class A: open = print` with a method calling `open('a','w')` gives `[]`.
- R2 (high): `from functools import partial\nopen = partial(open, mode='w')\nopen('a')` gives `[]` (old `[3]`).
- R3 (high, crash): `open = open\nopen('a','w')` and `a = b\nb = a\na('x','w')` raise `RecursionError`.
- R4 (medium): `[1 for open in x]\nopen('a','w')` gives `[]`.
- R5 (medium): `def f(open=print, x=open('a','w')): pass` gives `[]` (old `[1]`); decorators and annotations likewise.
- R6 (low): `global o` rebinding not seen from the module scope: false report.
- Inside the rule, not in the docstring limits: `o: object = open`, `(o := open)`, `a, o = 1, open` give `[]`.
- Proposals: partial of a partial; receiver from `cfg`/`pathlib` import; a name bound twice (`io = foo`); `getattr(p,'open',None)('w')`; `**kw`.
- Rule check: fails on every path of the shapes above; no test covers them.
- Outside the owner: `_reported` path-mode test; `.read_text`/`.write_text` by name only; `_is_partial` and `_open_attribute` decide imports separately.

Stopped after round 3 (a fourth round is not allowed).
