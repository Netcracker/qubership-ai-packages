# Round 1 (range 0a27131..639839a)
- Medium: `encoding=None` (keyword or position, any callee form) passes the check (`checks/encoding.py:46`). Same at 0a27131 for bare open.
- Proposal: any method named `open` is read as `Path.open` (os.open, gzip.open, zf.open, webbrowser.open, tarfile.open reported).
- Proposal: `open(*a)` reported.
- Docstring says a non-literal mode is always reported; it is reported only without an encoding.
- Rule holds on all listed callee forms; new tests fail at 0a27131. Untested: encoding=None, positional encoding of read_text/write_text, `p.open(mode=m)`, `open(mode='rb')`.
- No other place decides the property.

# Round 2 (range 639839a..eddb173)
- No wrong result introduced. `open(f, **kw)` reported (low, pre-existing false positive, same as open(*a)).
- Only test_encoding_none_is_reported fails without the fix; the three other added tests pin already-correct behavior.
- Gap: no binary open with encoding=None control. Docstring line over 120 columns.
- Proposals: add the binary control; `**kw` handling; rewrap.
