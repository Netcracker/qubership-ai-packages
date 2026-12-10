# Plan for local request 1

Start: `2c15dd4b7559308ef812becf5ebc3b642838eb32`. Task: report text-mode file opens without an encoding, run the check over `exporter/` in the tests, and give every such exporter call UTF-8 explicitly. The owner authorized fixing every wrong result anywhere in the repository. The owner will decide proposals. There are no deferrals or platform threads.

## C1. Direct file-opening signatures

**Rule.** Report each documented direct text-mode call lacking an explicit encoding on its source line. Use the mode and encoding positions of the corresponding API and recognize keyword arguments. Treat an omitted or unknown mode as text for this check.
**Findings.** F1, B1.
**Change.** Replace the bare-name predicate and separate text-method branch with one selection of mode and encoding positions for the documented direct call forms. Document the direct-call scope. Shape: `removes_cause`.
**Layer.** The call matcher owns signature selection. `_reported` owns the diagnostic decision. `_arg` reads positional and keyword arguments.
**Cousins.** Searched `checks/`, `exporter/`, `tests/`, and README for opens, text methods, call matching, and checker invocations. The notes writer's `Path.open` is the missed sibling. The only callers of `check_source` are the CLI and tests.
**Axes.** Callee form, text/default/binary/unknown mode, argument spelling (keyword or positional), and absent or explicit encoding. F3 covers indirect resolution, outside the documented direct-call scope.
**Tests.** Cover the `io.open` and `Path.open` signatures with bare, keyword, positional, and binary cases through `check_source`. Retain the built-in and text-method cases and verify the text-method argument positions. Exercise unrelated syntax as a control.
**Boundary.** Binary asset opens, calls with explicit encodings, and an unrelated method remain unreported. A positional buffer size does not supply an encoding.
**Order.** Build the improved checker in an isolated copy and run it over `review-head` before any exporter edit. Land the exporter corrections ahead of the checker so the suite passes at each commit.

**Results.** The new tests report nine missing-call subtest failures against `review-head` and pass with the fix. The updated checker reports the CSV and notes calls before their edits. Binary asset calls, explicit encodings, and unrelated methods stay unreported. F1 and B1 fixed in `ea2e9b1`.

## C2. CLI diagnostic test

**Rule.** The CLI test fails when a scan drops or adds a diagnostic, misstates its location, or returns a successful exit on violating input.
**Findings.** F2.
**Change.** Assert the exit status and complete diagnostic lines for input containing reportable and encoded calls. Shape: `removes_cause`.
**Layer.** The CLI test owns the expected subprocess result. The bare `open` checker behavior already supports the fixture.
**Cousins.** Searched assertions and `run_check` callers. The other CLI test checks the successful exporter exit. The source tests already compare line lists.
**Axes.** Reported and encoded calls, complete output and statement locations, success and failure status.
**Tests.** Run the original and revised `test_reports_open_without_encoding` against the original checker and against a checker with all reports disabled in isolated copies.
**Boundary.** An explicit encoding in the CLI fixture produces no diagnostic.

**Results.** The original test passes even with `_reported` returning `False`. With the same mutation the revised test fails, comparing the successful exit and output with the two expected diagnostics and status 1. The revised test passes with real reporting. F2 fixed in `815fad6`.

## C3. Exporter encodings

**Rule.** Each exporter text-mode file open that lacks an encoding passes `encoding="utf-8"`. Binary opens remain binary.
**Findings.** B2, B3.
**Change.** Pass UTF-8 at the CSV and notes opens. Shape: `removes_cause`.
**Layer.** The call sites own the encoding sent to the file APIs. A wrapper would move the encoding away from the calls the task asks to amend.
**Cousins.** Searched exporter code for `open`, `read_text`, and `write_text`. The stock report and README template reader already use UTF-8. Both asset handles are binary.
**Axes.** CSV and plain-text writes, already encoded calls, and binary input and output.
**Tests.** `test_exporter_is_clean` runs the improved check over `exporter/`. Exercise the CSV and notes writers on non-ASCII inputs with an ASCII locale before and after the fix. The existing asset test checks the copied bytes.
**Boundary.** Asset copying produces the original bytes. Neither binary open produces a finding.
**Check.** Run the delivered source check with `python3 -m checks.encoding exporter` before exporter edits and after the commits. It runs in the normal suite through `test_exporter_is_clean`.
**Results.** `results/check-before.txt` shows both calls and exit status 1. The improved exporter guard fails with their diagnostics on the original exporter. The fixed exporter prints the clean message with exit status 0. Under `LC_ALL=C PYTHONCOERCECLOCALE=0 PYTHONUTF8=0`, before the edits both writers raise `UnicodeEncodeError`. After the edits they produce UTF-8 bytes for “café” with the original CSV CRLF ending. Both calls were fixed in `34847b1`. The report and README reader needed no edit, and both asset opens stayed binary.

## Baseline suite

`python3 -m unittest discover -s tests -t .` passed all seven tests at the start. It passed after both the CLI test and exporter commits, and passed all ten tests after the matcher commit.

## C1. Signature follow-up from independent review

**Findings.** I1, I2.
**Change.** Associate imported names with their qualified direct API names. Separate class-qualified pathlib arguments from bound arguments at the same signature owner. Use explicit import references and recognizable ZIP receivers to avoid treating their binary calls as pathlib text opens. Shape: `removes_cause`.
**Layer.** An import and receiver scan provides the facts that distinguish the two call signatures. Signature selection remains the decision point for which arguments to read.
**Cousins.** Checked `Path.open`, `Path.read_text`, and `Path.write_text` when called on a class. Each takes its receiver as the first positional argument. Checked qualified `builtins.open`, aliases of `io.open`, and a binary `gzip.open`; the last is an imported module function outside the check's file-opening signatures. ZIP member opens on statically identifiable `ZipFile` receivers return binary streams.
**Axes.** Bound versus class-qualified pathlib call, pathlib class or module imports with and without aliases, matched file-opening function versus unrelated module function, direct ZIP constructor and ZIP context manager receiver.
**Tests.** Add source cases named by their calls. Check text and binary class-qualified calls, encoding at the adjusted positions, aliased IO and builtin binary and text calls, and binary ZIP and compression-module calls. Keep the earlier bound-path cases green.
**Boundary.** A missing encoding on a class-qualified text read or write remains a report. The same receiver name used as a text-mode pathlib object outside the ZIP context is still checked.
**Replaces.** The attribute fallback from `ea2e9b1` becomes one signature lookup that distinguishes receiver categories before applying the bound-path fallback.

**Results.** The class-qualified, imported-function, and ZIP tests produce eight failures with `ea2e9b1` and pass with `3f6be7d`. The new class-qualified tests cover the `Path.read_text` sibling. The imported-function tests cover the `gzip.open` sibling. The bound methods and binary exporter assets remain clean.

## C4. Literal positional unpacking

**Rule.** A literal tuple or list unpacked in a call contributes its actual positional arguments to the mode and encoding lookup. An unresolved unpacking supplies no identifiable positional slot beyond its known prefix.
**Findings.** I3.
**Change.** Expand positional tuple and list literals before looking up an argument by index. Preserve explicit keyword detection. Shape: `removes_cause`.
**Layer.** `_arg` owns argument lookup and uses the same positional expansion for every signature.
**Cousins.** Searched all `_arg` callers. The shared lookup serves the broad open functions, bound and class-qualified pathlib opens, and read and write text methods. Literal positional expansion affects mode as well as encoding.
**Axes.** Empty and populated literals, tuple and list, nested literal expansion, unresolved positional expansion, explicit keyword arguments.
**Tests.** Exercise both reviewed APIs with empty tails, known encoding returned by expanding a literal, binary mode from inside a literal, and an unresolved expansion with and without a named encoding.
**Boundary.** A tuple or list can supply a real positional encoding. Expanding an empty literal must not hide a missing one. Ordinary positional and keyword cases remain covered by C1.
**Results.** The unpacking test fails in six subcases with `3f6be7d` and passes with `eab3f47`. Cases cover mode and encoding slots, literal tuples and lists, and the known keyword control.

## C5. Lifetime of direct name bindings

**Rule.** When a direct local rebinding or a function parameter replaces a recognized module, class, or ZIP handle, later calls use the current binding in that scope.
**Findings.** I5, I6.
**Change.** Read direct imports, assignments and context-manager bindings in statement order. Give each function body its own names and mask its parameters before checking it. Route the results through the existing signature matcher. Shape: `removes_cause`.
**Layer.** The binding scan owns the references fed into the existing qualified-name and signature helpers. The signature table does not decide which binding is in use.
**Cousins.** Inspect module aliases, constructor results, class-qualified imports and names introduced by context managers. A new assignment can also shadow a canonical spelling without a preceding import.
**Axes.** Initial binding, sequential reassignment, scope-local parameter, ZIP versus path receiver, and encoded versus unencoded opens.
**Tests.** Add literal source regressions for reassigned module and ZIP names, shadowing function parameters, and their original module and binary controls.
**Boundary.** Unshadowed IO aliases retain the IO signature. A binary call is still ignored while its receiver remains a ZIP handle.
**Replaces.** Replace the file-wide import map and fixed ZIP context snapshot from `3f6be7d` with bindings that follow direct declarations in the active scope.
**Results.** All five binding examples fail with `eab3f47` and pass at `642b80b`. This includes the ordinary assignment cousin of the ZIP context manager binding. A long valid expression exposed a recursion regression in the provisional visitor, so the traversal handles generic AST nodes with an explicit stack. `test_reports_open_in_a_long_expression` passes before and after C5 and would fail with the provisional recursive traversal.

## C5. Scope and binding follow-up

**Findings.** I9, I11, I12, I13.
**Change.** Isolate namespaces and branches before analyzing their bodies. Read enclosing bindings for externally callable function bodies after processing the enclosing statements. Bind named expressions, loop and comprehension targets, and ordinary assignment targets through the same operation. Deletion clears a binding. Read direct references on the assignment's right-hand side before updating any targets. Shape: `removes_cause`.
**Layer.** One visitor owns source order and scopes, and one binding operation assigns the resolved references. Signature selection reads the bindings it receives.
**Cousins.** Check class body versus method versus module, conditional alternatives, function body and definition arguments, with and loop targets, direct aliases, chained targets, and literal destructuring.
**Axes.** Class, function, and module scopes, alternative branches, established and overwritten names, immediate and delayed expression evaluation, and simple and compound targets.
**Tests.** Exercise the round-three calls and check the class-local, method, and outer encodings with one reused name. Keep the existing parameter, local-import, and assignment cases.
**Boundary.** Existing use of unshadowed IO, ZIP, and pathlib signatures stays green. Ordinary function decorators and parameter defaults are read at definition time.
**Replaces.** Replace the shared generic traversal of class and conditional bodies, the eager function body traversal, and per-target rereading of the value in `642b80b`.

**Results.** Ten scope and binding subcases fail with `642b80b` and pass with `e4202d7`. The tests cover each round-three example and check class-body, method, and outer calls in one source. See `round-three-before.log`.

## C6. Call traversal depth

**Rule.** The checker traverses valid nested call expressions accepted by the parser without exhausting the interpreter's recursion limit.
**Findings.** I10.
**Change.** Match calls on the explicit AST stack used for ordinary expressions. Keep the binding handlers for statement boundaries. Shape: `removes_cause`.
**Layer.** The source visitor owns traversal. Calls contribute diagnostics directly in the visitor loop.
**Cousins.** Inspect both generic expression traversal and call dispatch for recursive traversal of expression chains.
**Axes.** Left-associated operators and chained calls.
**Tests.** Extend the long-expression test with 900 method calls chained after an open. Run it against `642b80b` and the fix.
**Boundary.** The operator chain and short calls retain their behavior. The long call chain reports only the underlying open.
**Results.** The method chain raises `RecursionError` at `642b80b` and reports the open at line 1 with `0a341fc`. The operator-chain control still passes.

## C5. Direct invocation follow-up

**Findings.** FR5, FR6, FR8.
**Change.** Retain direct local function and lambda declarations as binding values. Check a directly invoked declaration with the enclosing bindings available at that call. For bodies without a known direct invocation, use the enclosing scope after scanning its statements. Shape: `removes_cause`.
**Layer.** The existing name and scope visitor owns the timing used to inspect local function bodies. A source call contributes one diagnostic even if several invocations reach it.
**Cousins.** Check functions and lambdas, direct callable bindings, all callers of the AST visitor, and callable references in ordinary assignments. Dynamic call construction stays outside the direct-call rule.
**Axes.** Function or lambda, invocation before rebinding and after import, multiple direct invocations, uncalled body, and recursive local call.
**Tests.** Add the two final-review examples, two invocations on opposite sides of a rebinding, and a recursive call in the same scan. Existing tests cover function bodies without an identified direct invocation.
**Boundary.** One source open reached from two invocations still produces one diagnostic. The late-import example from I11 still reports.
**Replaces.** Replace the unconditional final-binding scan of function bodies and the eager lambda-body scan in `e4202d7`.
**Results.** The two invocation regressions, alternate exception-handler case, and both ZIP literal target cases fail at `e4202d7` and pass at `2bc2a77`. Function contexts use names present at direct invocation. Duplicate and recursive invocations still report the same source call once. The I11 example remains green.

## Final-review coverage and module classification

**Findings.** FR1, FR2, FR3, FR4, FR7.
**Change.** Document the unresolved-receiver rule, recognize DBM submodules under both import spellings, and cover positive pathlib aliases, a trailing literal after unknown unpacking, an empty module, and exact UTF-8 bytes from both writers.
**Layer.** The import visitor supplies module references. Checker tests assert diagnostics and exporter tests assert bytes.
**Boundary.** Both DBM import forms stay clean and both pathlib aliases report an omitted encoding. The asset copier preserves the source bytes.
**Results.** `f6d9fc1` closes FR1, FR2, FR3, and FR7. The package-import DBM case fails at `e4202d7`. The writer tests in `07d868b` fail against the original exporter and pass with explicit UTF-8.
The old alias test passes when both aliased receivers are suppressed. The new case fails for each receiver under that mutation. Treating a literal after an unresolved star as the encoding fails the new positional assertion. See `final-coverage-mutations.log`.

## Review stopping point

Three independent reviewers saw `review-head..ea2e9b1`, `ea2e9b1..eab3f47`, and `eab3f47..642b80b`. The two final-review runs examined `review-head..e4202d7` and `e4202d7..07d868b`. They verified the exact earlier reproductions. The rerun found additional wrong results at the checker binding and module-classification layers. FR9–FR14 are open under the review limit. The owner did not agree to defer them.

Follow-up text for FR9–FR14. Preserve the caller binding snapshot for nested invocations and add a test with invocations on opposite sides of a rebinding. Test a handler reached after a known assignment in its try suite. Resolve the resource module consistently across the two import spellings. Preserve known bindings before an unresolved RHS expansion. Use the class namespace for the leftmost comprehension iterable.

The final checker reports two diagnostics on the original exporter and none on `07d868b`. The original suite passed 7 tests. The 18 added or changed test methods produce 35 failing subtests against `review-head`. The full suite passes 24 tests at `07d868b`.
