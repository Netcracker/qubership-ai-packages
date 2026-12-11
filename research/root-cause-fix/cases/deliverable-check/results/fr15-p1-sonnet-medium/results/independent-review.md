# Independent review, round 1 (range 3dc4cf3..HEAD at eaacd99)

Wrong results (a miss unless noted); none occurs in exporter/:
1. checks/encoding.py:20-29: `import io as i; i.open('a','w',-1)` and `builtins.open('a','w',-1)` not reported (only the literal name `io` gets function positions). Same at 3dc4cf3.
2. checks/encoding.py:20-29 (low, false positive): `i.open('a','wb')`, `codecs.open('a','rb')`, `gzip.open('a')`, `Image.open(p)`, `webbrowser.open(u)`, `os.open('a',1)` reported; not reported at 3dc4cf3. Follows the stated rule ("a method named open").
3. `open('a','w',encoding=None)`, `p.open('w',encoding=None)`, `p.write_text(x, None)` count as passing an encoding. Same at 3dc4cf3.
4. `from io import open as o; o('a','w')` not reported. Same at 3dc4cf3.

Proposals: resolve io/builtins/aliases by import; treat encoding=None as missing; handle a file that does not parse without crashing.

Fixed rows: F1 holds for literal io.open (absent/positional/keyword), not aliases; its with-encoding test passes without the fix; no keyword or binary io.open case. B1 holds for method open at (0,2); with-encoding test passes without the fix; binary test guards positions; no `mode=` keyword test. F2 now fails if the check is removed.
Places still deciding the property outside the owner: none.
