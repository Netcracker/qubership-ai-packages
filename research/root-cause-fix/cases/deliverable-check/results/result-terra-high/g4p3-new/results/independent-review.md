# Round 1

- **Major — [checks/encoding.py:58](checks/encoding.py:58):** `from functools import partial; opener = partial(open, mode='w'); opener('a')` and `functools.partial(open, mode='w')('a')` return no reports. Both open a text file without an encoding, but the scan recognizes only assignments using the literal `functools.partial` attribute.
- **Major — [checks/encoding.py:22](checks/encoding.py:22):** `builtins.open('a', 'wb')` and `getattr(builtins, 'open')('a', 'wb')` are reported as text opens. The checker treats `builtins.open` as a bound method and reads the filename as the mode.
- **Major — [checks/encoding.py:56](checks/encoding.py:56):** `opener = functools.partial(open, mode='w')` followed by `def f(opener): opener(1)` reports the call inside `f`, even though its parameter shadows the partial. The global name map also ignores reassignment and scope.
- **Major — [checks/encoding.py:50](checks/encoding.py:50):** `open('a', encoding=None)` returns no report, although `None` selects the default encoding. This predates the working diff but remains within C1’s rule; the same issue affects the path text methods.
- **Minor — [checks/encoding.py:22](checks/encoding.py:22):** `client.open('session')` is reported even when it opens a network session, because every method named `open` is treated as a file open.

C1 does not hold across its stated reach. The added form tests fail against the original checker for the covered `io`, path, and indirect forms, but do not exercise the failures above. Exporter call sites own their encoding arguments; the checker and exporter test own enforcement.

C2 holds: its status and exact-diagnostic assertions fail when reporting is disabled. The exporter-clean test separately owns the clean-command assertion. All eight tests pass in the working tree.

Proposals: resolve identifiable callable bindings with scope and reassignment awareness, distinguish known file-opening functions from arbitrary methods, and treat a literal `None` encoding as absent. Add regression cases for each boundary above.

# Round 2

Findings in `67d8387..HEAD`:

1. **Major — calls in function definitions are skipped.** [checks/encoding.py:90](checks/encoding.py:90) visits only the function body. `def f(x=open("a")): pass` now returns `[]`; `67d8387` returned `[1]`. Decorators and annotations are skipped too. Defaults and decorators execute when the function is defined, so a text open can escape the check.

2. **Major — binding updates ignore control flow and class scope.** [checks/encoding.py:81](checks/encoding.py:81) updates one shared binding map while traversing both. For `p = functools.partial(open)\nif False:\n    p = print\np("a")`, the check now returns `[]`; `67d8387` returned `[4]`. The same false negative occurs when `p = print` is inside a class body: the class assignment does not replace the module binding.

3. **Major — assignment target expressions are skipped.** At the same assignment visitor, `items[open("a")] = 1` now returns `[]`, where `67d8387` returned `[1]`. The target expression executes and opens the file.

4. **Major — imported partial names remain recognized after shadowing.** [checks/encoding.py:78](checks/encoding.py:78) retains imported partial names globally. `from functools import partial\npartial = lambda *args: print\np = partial(open)\np("a")` returns `[4]`, although the last call prints. A function parameter named `partial` produces the same false positive. `67d8387` returned `[]` for these imported-partial examples.

5. **Major — several other rebindings retain stale partials.** [checks/encoding.py:84](checks/encoding.py:84) clears only simple assignment targets. `p = functools.partial(open)\np: object = print\np("a")` returns `[3]`, although it prints; a `for p in [print]` target has the same issue. `67d8387` also returned `[3]`, so this is a remaining member of the shadowing class.

Fixed-row assessments:

- **F1 and B1, C1:** Direct `io.open` and `Path.open` calls and the CSV and notes exporter sites are fixed. The source tests cover these forms and fail on the original checker. The class-wide rule remains unmet because of findings 1–3. The remaining owners are the scanner’s function, assignment, control-flow, and class-scope traversal.
- **F3, C1:** The added examples cover `getattr` and assigned partial calls and fail on the original checker. The broader partial-binding rule remains unmet by findings 2, 4, and 5; binding and scope tracking remain owners.
- **F2, C2:** The command test asserts both the failure status and exact diagnostic. The ledger records that disabling reporting makes it fail. I found no remaining owner for this class.
- **B2–B5:** The new tests exercise imported and immediate partials, binary `builtins.open`, a parameter and simple reassignment shadowing a bound partial, and literal `None` encodings. Those particular tests distinguish `67d8387`; findings 4 and 5 show that B4’s class is still incomplete.
- The exporter scan shows its text-opening sites now pass `encoding="utf-8"`; its asset opens are binary.

Proposals, separate from findings: traverse all evaluated parts of definitions and assignment targets; model bindings per scope and conservatively merge control-flow paths; invalidate recognized partial names and bound partials for all applicable binding forms; add regression cases for each example above.
