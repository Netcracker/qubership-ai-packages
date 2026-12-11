# Round 1 (0bfa20b..9086fe8)

## Findings

- **Major — conditional reassignment hides a missing encoding.** In checks/encoding.py:73, the visitor treats assignments inside a conditional as unconditional. For `opener = functools.partial(open, 'a', 'w')`, followed by `if flag: opener = other` and `opener()`, the check returns `[]`. When `flag` is false, that call opens text without an encoding.
- **Major — nested partials are missed.** In checks/encoding.py:65, `opener = functools.partial(open, 'a')`, `writer = functools.partial(opener, mode='w')`, then `writer()` returns `[]` instead of reporting line 3. The resolved inner partial remains a tuple that the call classifier cannot recognize.
- **Minor — a parameter shadowing a partial produces a false report.** checks/encoding.py:95 copies outer bindings into a function without removing its parameter names. Given an outer `opener = functools.partial(open, 'a', 'w')` and `def f(opener): opener()`, it reports the inner call even when the argument is a non-file callable.
- **Minor — a path named `io` uses the wrong argument positions.** checks/encoding.py:42 treats every receiver named `io` as the module. `io = Path('x'); io.open('w', -1, 'utf-8')` is reported even though it supplies an encoding.

None of these examples occurs in the current `exporter/` files. The suite passes all nine tests.

## Ledger assessments

- **F1 — C1:** The CSV call now specifies UTF-8, and the direct test detects the original missing `io.open` case. The rule does not hold across all direct calls because of the `io` receiver example above. The named direct test fails against the pre-fix checker: it returns `[]` for `io.open('a', 'w')` instead of `[1]`. Beyond `_reported`, `_is_open` and `_arg` also decide classification; `exporter/csvout.py` owns its encoding.
- **B1 — C1:** The notes call now specifies UTF-8. The same direct-call reach limitation applies. The named direct test fails against the pre-fix checker: it returns `[]` for `p.open('w')` instead of `[1]`. The exporter check also detects the unfixed notes call when using the corrected checker. The classification helpers above share the decision; `exporter/notes.py` owns its encoding.
- **F2 — C2:** The rule holds for the stated diagnostic and status: the test checks both exact output and exit code. It fails if `_reported` always returns false because the CLI returns zero and prints the success message. The CLI’s `main` also decides the status and diagnostic, while the test owns the assertions.
- **F3 — C3:** The two reported `getattr` and single-partial examples now work, but the rule does not hold throughout the stated partial reach because of conditional bindings, nested partials, and parameter shadowing above. The named indirect test fails against the pre-fix checker: both reported examples return `[]`. `_resolve_func`, `_partial`, `_CallFinder`, `_reported`, and `_arg` jointly decide the outcome.

## Proposals

Handle partial bindings and scope conservatively, including conditional assignments and shadowing, and combine nested partial arguments before classification. Resolve whether an `open` receiver is the `io` module before choosing its argument positions. Add regression cases for each reproduced result.

# Round 2 (9086fe8..867153e)

Findings:

- **Major — [checks/encoding.py:128](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-f_saxrw9/session/checks/encoding.py:128):** The scope walk includes assignments in nested functions. For `opener = functools.partial(open, 'a', 'w')` followed by an `outer` function that calls `opener()` and contains an `inner` function assigning `opener = other`, the check returns `[]`. The outer call can open text without an encoding and should be reported. This is a regression introduced by the C4 fix.

- **Major — [checks/encoding.py:89](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-f_saxrw9/session/checks/encoding.py:89):** Receiver classification leaks between branches. For `import io; if flag: io = Path('x'); else: io.open('x', 'w', -1)`, the check returns `[]`, although the `else` call opens text without an encoding. The first branch marks `io` as a path while the second branch is analyzed. This is a regression introduced by the C4 fix.

- **Minor — [checks/encoding.py:133](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-f_saxrw9/session/checks/encoding.py:133):** For `def f(io): io.open('rb')`, where the argument is a `Path`, the check reports line 2 even though the call is binary. The parameter’s receiver classification remains that of the module.

- **Major — [checks/encoding.py:81](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-f_saxrw9/session/checks/encoding.py:81):** Loop assignments erase a binding even when the loop does not execute. `opener = functools.partial(open, 'a', 'w'); for x in []: opener = other; opener()` returns `[]` rather than `[4]`. This is another place in C4’s reach that decides which bindings can reach a call.

- **Major — [checks/encoding.py:42](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-f_saxrw9/session/checks/encoding.py:42):** `import io as files; files.open('x', 'w', -1)` returns `[]`, although the call opens text without an encoding. The alias is classified as a path method, so the buffering argument is mistaken for an encoding. This leaves C1’s direct-call rule incomplete.

Per-row assessment:

- **F1 and B1:** The named direct-call tests detect their individual regressions: against `0bfa20b`, both `io.open('a', 'w')` and `p.open('w')` return `[]`; at HEAD they return `[1]`. The exporter calls have explicit UTF-8 encodings. C1 does not hold across its stated direct-call reach because of the `io` alias finding. Receiver classification at `_reported` is the other decision point.
- **F2:** The CLI test asserts both the diagnostic and exit status, and the clean exporter is a control. The ledger records that returning `False` from `_reported` makes the test fail; I did not repeat that mutation. The rule holds for the named scenario.
- **F3:** Against `8a5fd13`, the named `getattr` and partial examples return `[]`; at HEAD they return `[1]` and `[2]`, respectively. Those reported forms work, but binding flow limits the broader indirect-call rule as described above. `_resolve_func`, `_partial`, and the scope and assignment visitors all participate in the decision.
- **R1, R2, R3, and R4:** I ran all five named examples against `9086fe8` and HEAD. They fail before the fix and produce the expected results at HEAD. C4 nevertheless does not hold across its stated binding and receiver reach because of the nested scope, loop, branch, and parameter findings.
- **R5:** The integration test covers non-ASCII README input and notes, report, and CSV output; the ledger records an ASCII CSV mutation failing. I did not independently repeat that mutation for each operation. The exporter currently names UTF-8 at each text operation, and the binary asset has a separate byte-for-byte control.

The full suite passed: 11 tests. No additional proposals beyond the findings above.
