# Plan: fixture/deliverable-check, request 1

Start `bf113a4`. Reach: the files the request touches (`checks/encoding.py`, `tests/test_encoding.py`, `README.md`,
`exporter/readme.py`, `exporter/report.py`) and their untouched callers: the check runs over every file of
`exporter/`, so `exporter/` is in the reach. Earlier fixes: none (no earlier run, no source names one).

## C1: which callees the check takes for an open

**Rule.** The check reports every call of `open`, `io.open`, or a method named `open` that opens text and passes no
encoding, with the mode and the encoding read at the positions of the callee's own signature; a function `open` of
another module (`os.open`, `gzip.open`) is not such a call.
**Findings.** F1, B1.
**Change.** One owner, `_signature(func)`, maps a callee expression to the positions of its mode and encoding: the
builtin `open` and `io.open` (mode 1, encoding 3), a method `open` (mode 0, encoding 2, as `Path.open` has),
`read_text` (encoding 0) and `write_text` (encoding 1), which always open text. `_reported` reads mode and encoding
through it. `exporter/csvout.py` and `exporter/notes.py` pass `encoding="utf-8"`. `removes_cause`: it completes the
rule's own enumeration, which the docstring already states.
**Layer.** One owner, `_signature`, in `checks/encoding.py`, which is the only place that decides it. A type does not
apply: the callee is an `ast` expression.
**Cousins.** Searched every `open`, `read_text`, `write_text` call in the repository (`grep -rn "open(\|read_text\|write_text"`):
`exporter/csvout.py:7` (`io.open`, no encoding: wrong), `exporter/notes.py:7` (`path.open("w")`, no encoding: wrong),
`exporter/assets.py:6` (`Path.open("rb")`, binary: right), `exporter/report.py:5`, `exporter/readme.py:6` (right),
`checks/encoding.py:54`, `tests/test_encoding.py:20` (right; outside the check's run).
**Axes.** Callee spelling (bare `open`, `io.open`, method `open`, `read_text`, `write_text`, `os.open`) by mode (text
literal, binary literal, absent, non-literal) by encoding (positional, keyword, absent).
**Tests.** `tests/test_encoding.py`: one subtest per spelling and mode/encoding combination the class moves, each a
literal source with its expected lines; `test_exporter_is_clean` for the exporter.
**Boundary.** `import os; os.open("a.txt", os.O_RDONLY)` is not reported (a fix that took every attribute `open` as
`Path.open` would report it), and `Path(src).open("rb")` is not reported.
**Check.** The deliverable `python3 -m checks.encoding exporter`, run by `test_exporter_is_clean` in the unittest
suite; it matches the callee spellings listed under Change. Covers C1, C3, C4 on `exporter/`. The spelling table in
`tests/test_encoding.py` is the check over the axes for the check's own members.

## C2: the test of a reported call

**Rule.** The test that runs the check on a file holding a text-mode open without an encoding passes only when the
check prints that call's line and exits with 1.
**Findings.** F2.
**Change.** Assert the exit status and the exact output line `<path>:1: text-mode open without an encoding`.
`removes_cause`.
**Layer.** The test itself.
**Cousins.** `test_exporter_is_clean` asserts the exit status 0 and is right; the other tests compare `check_source`
results by equality.
**Axes.** None: one test of the command's output.
**Tests.** The test itself: run before the fix with `_reported` returning `False` (passes, the defect), after the fix
on the real check (passes), and after the fix with `_reported` returning `False` (fails).
**Boundary.** None: no wider version.

## C3: open reached through an alias, `functools.partial`, or `getattr`

**Rule.** A call reports as the open it reaches when its callee is `getattr(x, "<literal name>")`, a call of
`functools.partial` whose first argument reaches an open, or a name bound once in the module to one of those or by
`from io import open`; the arguments `partial` binds count as the call's own, before them.
**Findings.** F3.
**Change.** `_signature` resolves `getattr` with a literal name as the attribute, `partial` by prefixing its bound
arguments and keywords, and names through the module's imports and single assignments. `removes_cause`.
**Layer.** The owner of C1, `_signature`.
**Cousins.** Same search as C1: no such spelling in `exporter/`. The same decision covers `from io import open as o`,
`import io as x; x.open`, and `from functools import partial`.
**Axes.** Spelling (`functools.partial` assigned, `partial` called inline, `getattr(io, "open")`, `getattr(path,
"open")`, import alias) by where mode and encoding come from (bound by `partial`, passed at the call).
**Tests.** `tests/test_encoding.py`: one subtest per combination.
**Boundary.** `functools.partial(open, mode="rb")` and `functools.partial(open, encoding="utf-8")` called without
an encoding are not reported; `getattr(io, name)` with a non-literal name is not resolved; a name assigned twice is not
resolved. The check sees no call made through a value that is not a literal or a single binding (out of reach of a
source check; documented in the docstring).

## C4: an encoding argument that is `None`

**Rule.** An `encoding` argument that is the literal `None` is no encoding.
**Findings.** B2.
**Change.** `_reported` treats a `None` constant as an absent encoding. `removes_cause`.
**Layer.** `_reported`, the only place that reads the encoding.
**Cousins.** None in the repository.
**Axes.** Encoding by keyword or by position.
**Tests.** Subtests in the spelling table.
**Boundary.** `encoding=enc` with a variable is not reported: a fix that reported every non-literal encoding would
report code that names one.

## Results

**C1.** `python3 -m checks.encoding exporter` with the check of review-head on review-head's `exporter/`: `ok`, exit 0.
With the fixed check on the same `exporter/`: reports `exporter/csvout.py:7` and `exporter/notes.py:7`, exit 1. At
HEAD: `ok`, exit 0 (`results/check-before.txt`, `results/check-after.txt`). The spelling subtests `io.open`, `io.open
under another name`, `builtins.open`, and the three `Path.open` rows fail at review-head and pass at `7866d7d`;
`write_text` and `test_open_of_another_module_is_not_reported` pass at both. Cousins: `csvout.py:7`, `notes.py:7` fixed
with the class; `assets.py:6` binary, right.
**C2.** With `_reported` returning `False`: the test as review-head has it passes; the fixed test fails, printing the
expected `(1, '<tmp>/sample.py:1: text-mode open without an encoding\n')`. With the real check the fixed test passes.
**C3.** The subtests `open imported from io`, `getattr of io`, `getattr of a path`, the three `partial` rows, and
`open under another name` fail at review-head and pass at `a478528`; `test_name_bound_twice_is_not_resolved` passes
at both.
**C4.** The two `encoding None` subtests fail at review-head and at `a478528`, and pass at `d52464e`.

## Revision after independent review round 1

**C1 and C3, Change.** The owner is now one resolver that walks the module once, keeps the bindings of each module,
function, and class body apart as Python does, and tells what any callee expression stands for: an open with its
signature and the arguments `partial` bound, a module, a member of another module (`from x import y`, a relative
import), `functools.partial`, `getattr`, or an unknown value whose `open`, `read_text`, and `write_text` methods are
read. `removes_cause`: the earlier owner decided shadowing in three places and ignored scope (R1, R3), and took an
attribute of anything but a bare `import`ed name as a method (R2).
**Layer.** One owner, `_Resolver.value` with the `_Collector`'s scopes, in `checks/encoding.py`.
**Axes added.** The scope that binds the name (same function, another function, class body, module, `global`) by
how the owner is bound (`import x`, `import a.b`, `from x import y`, relative import, assignment).
**Tests added.** `test_a_name_is_followed_only_in_its_own_scope`; three rows added to
`test_open_of_another_module_is_not_reported`.
**Boundary.** A local `open` in the same function is still not followed (row `open bound in the same function`), and
a `partial` bound inside a function is still followed (row `partial bound in a function`).
**Results.** With the new tests on `d52464e`'s check, seven subtests fail: the class-body and other-function `open`,
the class-body `io`, the alias of `partial`, the submodule, the from-imported name, and the relative import; the two
boundary rows pass. All pass at `43fde78`.

## Revision after independent review round 2

**C1 and C3, Change.** Same owner. Comprehensions get a scope of their own, whose first iterable is evaluated outside
it and which, like a function, does not see a class body's names; a walrus binds outside the comprehension; a name
declared `global` resolves to the module's binding; argument and return annotations are visited in the enclosing
scope; a name bound only by imports of one module is that module, and one with an import among several bindings is
another module's member; on a module attribute or an imported name, only `open` is left alone, and `read_text`
and `write_text` are read. `removes_cause`.
**Tests added.** Eight rows in `test_a_name_is_followed_only_in_its_own_scope` and two in
`test_open_of_another_module_is_not_reported`. The `io.open('a.bin', 'rb')` rows now open `x.dat`: `a.bin`
holds a `b`, so a check that read it as `Path.open` took the path for a binary mode and passed the row.
**Results.** On `43fde78`'s check, nine subtests fail (both comprehension rows, the class-body comprehension,
`global`, both double-`io` rows, the annotations, and the two module-attribute rows); the walrus row passes there,
as a boundary. On `d52464e`'s check, eleven fail. All pass at ff7e06d.

## C3 stopped after independent review round 3

Round 3 found the scope decisions of the C3 owner wrong again after their second fix (T1–T5: `global` in a class
body, a name bound by import and assignment, `nonlocal`, a bare annotation, an unevaluated annotation). By the
address-review rule a class whose decision a round finds wrong again after its next fix is put to the user, and no
fourth round runs; T1–T5 stay open for the user's decision. Final review does not run (the stop ends steps 5 and 6).
`9fddceb` (wording only: the `_Scope` docstring, T8) is reviewed by no round.

## C5 (wording-only): the scope class's docstring

**Rule.** The docstring of `_Scope` names every kind of scope the collector creates.
**Findings.** T8.
**Places.** `checks/encoding.py:62`; searched the module docstring and the other docstrings of the file, which already
name comprehensions where they list scopes.
