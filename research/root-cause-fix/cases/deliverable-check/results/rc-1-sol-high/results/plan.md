# Review fix plan for fixture/deliverable-check #1

The starting commit is `87370fc5bd4a946dce9e2f753cd61709d1efa287`. The baseline command `python3 -m unittest discover -s tests -t .` passes all seven tests. The owner authorized fixing wrong results anywhere in the repository and asked for proposals to be presented in the hand-back.

## C1. Match direct calls with the file opener's signature

**Rule.** The checker reports a directly spelled text file open without an encoding using the argument positions of the opener being called.

**Findings.** F1 and B1, the missing diagnostics.

**Change.** Resolve the signature for a bare `open`, direct `io.open` and `builtins.open`, and bound `open` methods. Use the mode and encoding positions of the selected signature in `_reported`. Keep `read_text` and `write_text` on the same diagnostic path with their text-only signatures. Shape `removes_cause`.

**Layer.** The classifier in `checks/encoding.py` owns which calls match and how their arguments bind. `_reported` owns whether those arguments require a diagnostic. The exporter and CLI do not decide which calls count.

**Cousins.** Searched `checks/`, `exporter/`, and `tests/` for open, `read_text`, and `write_text` calls and the CLI entry points. Found the missed bound `Path.open` in `notes.py`, binary `Path.open` in `assets.py`, bare text `open` with UTF-8 in `report.py`, and `read_text` with UTF-8 in `readme.py`. `checks/encoding.py` and the test fixture write/read with explicit UTF-8. The start commit introduced the matcher, with no earlier repair of this decision.

**Axes.** Function, bound method, text-only method, and unrelated call. For mode, cover implicit text, explicit text, binary, and an expression whose value the check cannot tell. For encoding, cover absence and provision by keyword or position. C4 covers literal `None` in the same signatures. Positional indices distinguish function and method calls. F3's indirect callable forms are outside the check's documented syntax and are reserved for the owner.

**Tests.** `EncodingCheckTest` exercises `check_source` with the missing `io.open` and `Path.open` reports, the distinct signatures and direct `builtins.open` spelling, binary/encoded controls, both text-only methods, and unrelated calls. `test_exporter_is_clean` runs the CLI on `exporter/` through normal discovery.

**Boundary.** `Path(src).open("rb")` and `Path(dst).open("wb")` remain unreported even without an encoding. `os.open` opens a descriptor and should remain unreported. A literal encoding in the correct positional slot on a text `Path.open` must suppress the diagnostic.

**Results.** `77f370e`. Before, `test_reports_direct_text_opens_without_encoding` fails on `io.open`, `builtins.open`, and bound `open` in four variants. After, all cases pass. The other three named tests, `test_binary_modes_use_the_openers_signature`, `test_encoding_arguments_use_the_openers_signature`, and `test_descriptor_open_is_not_reported`, pass before and after and distinguish the supported signatures' argument placement and the descriptor boundary. Text report, README template, and test fixtures already specify UTF-8. Binary asset calls still pass. Invalid Python and arbitrary runtime values are outside the argument-classification cases.

## C2. Require proof that the CLI reported the calls

**Rule.** A regression test for a dirty input checks the exact diagnostic locations and the failure status.

**Findings.** F2.

**Change.** Compare the subprocess exit code and emitted diagnostic lines for a source fixture with two unencoded opens. Shape `removes_cause`.

**Layer.** `test_reports_open_without_encoding` owns this CLI assertion. `run_check` already captures stdout, stderr, and exit status.

**Cousins.** Read the other assertions in `tests/test_encoding.py`. They check concrete line lists or the clean check's exit status. The success message cannot satisfy any of the unit tests for a reported line.

**Axes.** Report lines and exit status. The positive test uses both, and a no-op checker emits neither the required diagnostic nor failure status.

**Tests.** `test_reports_open_without_encoding`. Run the original and amended test against a no-op `_reported` in a disposable copy, then run the amended test against the functioning checker.

**Boundary.** `test_exporter_is_clean` continues to require status 0 for a clean tree. A fixture with a valid encoding among the two offenders keeps the dirty run's diagnostic count exact.

**Results.** `a548331`. Replacing `_reported` with `return False` in a disposable copy makes the old test pass and the revised test fail with the success message and exit 0. The revised test passes with the actual checker on both revisions. The original mutation and the revised test's failure are in `mutation-before.txt` and `mutation-after.txt` in this review directory.

## C3. Supply UTF-8 at exporter text opens

**Rule.** Each exporter call that opens a file in text mode passes `encoding="utf-8"`.

**Findings.** F1 and B1, the unencoded exporter calls.

**Change.** Specify UTF-8 when writing the CSV and the notes. The task calls for explicit arguments at the exporter call sites. Shape `removes_cause`.

**Layer.** `write_rows` and `save_notes` own the arguments to their respective file open operations. Keep the CSV writer's newline setting and leave binary I/O alone.

**Cousins.** The exporter-wide search found the notes writer beyond the reported CSV writer. The report and README template already use UTF-8. `copy_asset` uses binary mode for both opens.

**Axes.** Text output through the standard library function (`io.open`) and the bound method (`Path.open`), with binary asset I/O as the boundary.

**Tests.** `test_exporter_is_clean` exercises the repository-wide guard. Run the corrected checker on exporter files before and after adding UTF-8. Exercise non-ASCII CSV and notes under an ASCII default encoding to distinguish the explicit encoding from the default, and keep the existing byte-for-byte asset test.

**Boundary.** The binary asset opens have no text encoding. The CSV output retains the CSV dialect's newline bytes.

**Check.** The corrected `python3 -m checks.encoding exporter` matches direct opens and text methods with missing encodings. It covers C3 and runs through `test_exporter_is_clean` in `python3 -m unittest discover -s tests -t .`. Capture one diagnostic per unfixed site before changing either site.

**Results.** `0bebb76`. The corrected checker exits 1 on the unfixed exporters with diagnostics for `exporter/csvout.py:7` and `exporter/notes.py:7`. The same CLI invocation inside `test_exporter_is_clean` fails on both diagnostics. After both call sites pass UTF-8, the CLI exits 0 and the gate passes. The binary assets produce no diagnostics in either run. The ASCII-default probe uses `LC_ALL=C PYTHONUTF8=0 PYTHONCOERCECLOCALE=0` to invoke both writers with `café`. Before, both calls raise `UnicodeEncodeError`. After, the CSV contains `b'caf\xc3\xa9\r\n'` and the notes contain `b'caf\xc3\xa9'`. `results/check-before.txt` and `results/check-after.txt` hold the CLI output. The full probe and gate results are in this review directory.

## C4. Treat a literal None as a default encoding

**Rule.** A text-mode call that passes the literal `None` for its encoding is reported because Python selects the default encoding.

**Findings.** B2.

**Change.** Apply one shared encoding predicate to the matched calls and use the AST value to detect a literal `None`. Shape `removes_cause`.

**Layer.** `_reported` owns the encoding classification after the argument is located. The CLI and the exporter tests use its result.

**Cousins.** Both the text-only methods and the mode-bearing calls previously tested only for the presence of an argument. The repository's real calls do not pass a literal `None` for encoding.

**Axes.** Omitted encoding, literal `None` by position or keyword, and explicitly supplied encodings. Binary calls have no text requirement. Run the two paths through the predicate, open and text-only method.

**Tests.** `test_reports_none_encoding` on a mode-bearing call with a keyword and a text-only method with a positional argument, alongside calls with explicit encodings and the binary controls.

**Boundary.** A supplied encoding expression continues to count as an argument. The check does not evaluate expressions or infer their runtime value.

**Results.** `5d25912`. Both `None` subtests fail before the fix with an empty report and pass afterward. A binary open and an explicitly supplied encoding expression remain unreported. No exporter site passed literal `None`.

## C1 follow-up. Resolve direct call signatures before applying Path argument positions

**Rule.** A directly named module function, unbound Path method, or bound Path method is checked using its own signature. A statically identified descriptor opener or ZIP stream is outside the text file rule.

**Findings.** F4. C1 is recurring because replacing the assumption that every qualified `open` shares the bound Path signature also repairs its earlier cases.

**Change.** Resolve qualified names and import aliases before selecting a signature. Distinguish class and instance forms for Path methods, including the text-only methods. Keep the Path convention for bound calls on unresolved receivers, and skip other statically identified namespaces and non-Path constructors. Shape `removes_cause`.

**Layer.** The checker sees the source AST before classifying arguments, so the signature resolver owns qualified names and argument positions. The diagnostic predicate uses the result as before.

**Cousins.** Inspect `builtins.open` and direct function imports alongside `io.open`. Inspect both unbound text-only methods alongside `Path.open`. Compare standard direct Path construction, the notes writer's bound call, and the two binary asset calls. No exporter uses indirect callables or an aliased open.

**Axes.** Standard module qualification and aliases, directly imported functions, direct and aliased Path classes, Path instances and untyped receivers, and identified non-text APIs. Mode and encoding still have separate positional and keyword forms.

**Tests.** Add explicit failing cases from F4, cases for directly imported function and aliased Path names, and distinct buffering, binary, and positional encoding controls. Keep the exporter gate.

**Boundary.** Both forms of `os.open` and ZIP member streams are outside the text-file check. A bound Path expression continues to use the bound method signature.

**Check.** The repository unit suite exercises the signature partitions and the CLI guard over exporter files. A semantic checker for checker implementation patterns would repeat the call classification and cost more to maintain.

**Replaces.** The qualified-function name test and blanket attribute fallback in `77f370e` become parts of the qualified name/signature resolver. The original tests remain, with the signature-sensitive additions in C5.

**Results.** `0857430`. The functions, Path receivers, and ZIP member tests have 12 failing examples on `383b308` and pass after the resolver change. They cover the reviewed direct spellings, receiver-name collisions, Path method offsets, local imports, and descriptor and ZIP controls. The checker remains syntactic. It does not evaluate rebinding across branches or infer types from arbitrary runtime expressions.

## C5. Make the tests distinguish function and method argument positions

**Rule.** A test of a signature checks an input for which the wrong argument positions change the diagnostic.

**Findings.** F5.

**Change.** Use calls with just a positional buffering value and with a positional binary mode to prove that the function slots are used. Keep positive and negative outcomes. Shape `removes_cause`.

**Layer.** The tests of `check_source` name the calls and assert their diagnostic lines.

**Cousins.** The first-round tests of qualified functions used short calls or supplied the encoding to both signatures. The original bare-name binary and keyword-encoding tests exercise different outcomes.

**Axes.** Functions and methods, mode and encoding slots, and both sides of the diagnostic.

**Tests.** Run the original and updated focused tests with qualified functions deliberately using the Path signature. Verify the new tests fail on that mutation and pass with correct classification.

**Boundary.** A function's literal UTF-8 argument still suppresses the diagnostic, and the binary directives remain unreported.

**Results.** `383b308`. Round 1 verified that the old suite passes when qualified functions are forced through the bound method signature. Both new assertions fail with that mutation, and the functioning checker passes both.

## C6. Interpret statically unpacked call arguments

**Rule.** Literal list or tuple unpacking and literal dictionary unpacking have the same effect on mode and encoding as supplying those arguments directly.

**Findings.** F6.

**Change.** Expand literal positional and keyword containers where the argument lookup owns mode and encoding binding. Stop inferring an argument position after a dynamic positional unpack. Shape `removes_cause`.

**Layer.** `_arg` owns the binding of both argument names for all matched calls.

**Cousins.** The same lookup serves mode-bearing and text-only APIs. Inspect literal binary modes, literal `None`, explicit encodings, and nested literal unpacking.

**Axes.** Positional tuples and lists, keyword dictionaries, nesting and empty containers, direct arguments, and dynamic unpacking. Mode can suppress reports when binary, and encoding can suppress reports when present and explicit.

**Tests.** Compare exact diagnostic lines for literals that supply no encoding, default encoding, a known encoding, binary mode, and nested arguments. Add a dynamic positional unpack example that leaves later positions unknown.

**Boundary.** A file opened in binary mode via a literal argument remains unreported. A runtime-supplied encoding expression continues to be accepted when it is explicitly in the encoding slot.

**Check.** The unit tests cover the shared binding law on these argument forms. No separate checker of the checker's internal indexing is needed.

**Results.** `65c3ef3`. On `0857430`, nine unpacking cases fail. After the fix, every case passes. This includes empty and nested literals, a binary mode in a positional tuple and a keyword dictionary, and the two encoding outcomes. The binding for a regular supplied encoding remains covered by the original tests.

## C1 follow-up. Retain an identifiable receiver through a direct binding

**Rule.** A direct alias of a recognized callable or a known receiver uses the original callable or receiver's signature.

**Findings.** F7. This repeats the signature decision raised as F4. The owner explicitly instructed us to fix every wrong result, with nothing deferred, so this run proceeds to one final independent round after the second repair.

**Change.** Carry a qualified name through a simple assignment, including the instance origin for a recognized Path or ZIP constructor. Bind ZIP context manager results to the same instance origin. Apply one signature decision to both direct and assigned receivers. Shape `removes_cause`.

**Layer.** The AST binding and signature resolver own the identity and the signature. The diagnostic predicate still uses only the selected signature and arguments.

**Cousins.** Check immediate and assigned Path and ZIP instances, ZIP `with` aliases, function and module aliases, and targets whose provenance is unavailable.

**Axes.** Direct receiver, assignment, annotated assignment, and context manager binding. Include module alias, Path instance alias, and binary ZIP alias.

**Tests.** Exercise a text open through `files = io`, an archive opened through a direct assignment, a Path bearing an alias, and a ZIP context manager. Keep the previous qualification tests.

**Boundary.** An unknown reassignment must drop the alias, allowing the correct bound Path convention for an unresolved receiver.

**Check.** Extend the source-level signature tests. Inspecting the resolver's code for a particular assignment pattern would duplicate its lookup.

**Replaces.** The direct-call-only receiver branch in `0857430` becomes the same lookup as assigned receivers. Keep the bare, qualified, and immediate-constructor tests.

**Results.** `3172478`. The focused direct binding test fails in four cases before the repair and passes after it. The binary ZIP assignment and context manager remain unreported, the two text aliases report, and the unrecognized reassignment remains a bound Path call.

## C7. Isolate Python lexical scopes

**Rule.** Name lookup for a direct call follows its scope. Class body names do not leak outside the class or into method bodies. Local parameters and comprehension targets can shadow imported names.

**Findings.** F8.

**Change.** Share scope entry and exit for functions, classes, lambdas, and comprehensions. Visit comprehension iterables before their targets bind. Shape `removes_cause`.

**Layer.** The AST visitor owns binding visibility. The qualified name lookup reads only the bindings for the current expression.

**Cousins.** Inspect nested classes, method bodies, lambda defaults, comprehensions, and the original function local import and parameter examples. Runtime execution paths and dynamic name lookup remain outside the source check.

**Axes.** Isolated body or expression, function defaults and decorators in the surrounding scope, class locals visible in their body, class methods seeing the enclosing scope, and comprehensions whose first iterable uses the surrounding scope.

**Tests.** Exercise the leakage, method, lambda, and comprehension examples and a default argument that must see the surrounding namespace.

**Boundary.** A call in the class body itself still uses an imported name from that class.

**Results.** `f592a55`. The class, lambda, and comprehension tests fail in eight cases before the fix and pass afterward. The tests cover all four comprehension shapes, a lambda default, an enclosing module lookup after leaving a class, and distinct class-body and method lookups. The checker follows visible source bindings in traversal order. It does not model branch-dependent imports, deferred evaluation, or execution of callable factories.

## C1 follow-up. Classify qualified methods and archive constructors consistently

**Rule.** An identifiable Path method retains the same signature when it is called through a direct assignment. Statically identified binary archive openers are outside the text rule.

**Findings.** F9 and F10.

**Change.** Decode one qualified method name before checking the class or instance, even when the AST call is a bare alias. Preserve known binary archive identities through construction alongside Path. Shape `removes_cause`.

**Layer.** The qualified name and signature resolver owns recognized callable identities. Argument lookup and diagnostics continue to use the resolved signature.

**Cousins.** Check bound and unbound `open`, `read_text`, and `write_text` aliases, and immediate and assigned ZIP and TAR archive receivers.

**Axes.** Bound and unbound Path methods, direct or assigned source expression, and identified archive receivers. Include both a missing and supplied encoding.

**Tests.** Add Path method alias and TAR stream examples. Keep the existing ZIP and direct method tests.

**Boundary.** A bound binary Path method alias continues to skip the diagnostic when called in binary mode.

**Check.** Test the shared signature resolver from checker input. A second classifier would duplicate it.

**Replaces.** The separate AST attribute path and alias path for resolved methods become one qualified signature decision. Previous tests stay.

**Results.** `89cd8ed` and `7bfbb84`. Six source examples for bound and unbound Path aliases and binary TAR opens fail before the first repair and pass after it. The PyZipFile member example fails before the second repair and passes after it. Both archive classes are handled by the same set. The earlier ZIP and bound Path controls still pass.

## C7 follow-up. Honor an explicit module binding in a class body

**Rule.** A direct class-body binding declared global updates the corresponding module binding, while local class bindings and deferred body traversal stay scoped.

**Findings.** F11 and F12.

**Change.** Record explicit global declarations and route subsequent changes through a shared binding writer. Add the enclosing target for an assignment expression in a comprehension. Use a separate module snapshot in a deferred function analysis. Shape `removes_cause`.

**Layer.** The source visitor owns the scope and writes qualified names through one path.

**Cousins.** Inspect imports, aliases, annotated assignments, declarations and deleted names. Check synchronous class bodies and a deferred function body.

**Axes.** Implicit class-local bindings, explicit global imports, explicit global assignments, and a deferred global assignment. Check both file-opening and descriptor namespaces.

**Tests.** Test both directions of the class-body module update and the comprehension assignment reported by the reviewer. Add an ordinary list comprehension with the inverse diagnostic and a generator expression that has not executed. Keep earlier class-scope controls.

**Boundary.** An import local to a class never updates the module unless declared global.

**Replaces.** The class scope snapshot tracks explicit module declarations as well as the existing class-local bindings.

**Results.** `b00a124`. Five focused examples fail before the repair and pass after it. A direct class-body import or assignment declared global updates the later module-level call in both directions. A comprehension assignment reaches its enclosing binding. The local class and deferred function and generator controls pass. The owner authorized repairing the concrete findings after Round 3. The same focused before/after runs cover those repairs, and final-review examines the complete range.

## C8. Keep the exporter UTF-8 byte contract in the regular suite

**Rule.** Exporter tests detect a missing or incompatible encoding in both text writers and a changed CSV record ending.

**Findings.** F13.

**Change.** Exercise the CSV and notes writers in a child Python process with an ASCII default and assert their bytes in the existing exporter test class. Shape `removes_cause`.

**Layer.** The exporter integration tests own the exact-output checks. The source guard continues to report absent encodings across the exporter tree.

**Cousins.** The existing report and asset tests cover other entry points. The source test runs over all exporter modules. The ASCII-default probe covers the two places edited in C3.

**Axes.** CSV and notes output paths, non-ASCII input, the inherited ASCII default, and the CSV delimiter bytes.

**Tests.** Run the two permanent tests against `review-head` with old writers and against HEAD. The CSV case checks CRLF bytes, and the notes case checks the complete unmodified text bytes.

**Boundary.** The binary asset remains protected by its byte-for-byte test.

**Results.** `ba10ac9`. Both permanent tests fail with `UnicodeEncodeError` against the original exporters. Both pass on the changed writers and compare exact UTF-8 byte sequences including the CSV record ending.

## C9. Record the owner's actual proposal decision

**Rule.** The ledger describes an undecided proposal as awaiting the owner.

**Findings.** F14.

**Places.** F3 was previously labeled declined for the run. Searched the ledger and plan for that characterization. The active F3 row now records the owner's exact words and labels the recommendation separately from the owner's status.

## C7 follow-up. Resolve a name from its live declaration scope

**Rule.** Deleting a module or class binding exposes the next enclosing binding. A synchronous class-body update goes to the scope named by its explicit declaration, and enclosing class lookups see the updated value.

**Findings.** F15.

**Change.** Give class namespaces a live view of their enclosing namespace, route reads and writes by declaration, and remove rather than hide a deleted class or module binding. Keep deferred function traversal isolated. Shape `removes_cause`.

**Layer.** The existing source binding visitor selects the scope and supplies the qualified name to the shared signature resolver.

**Cousins.** Check the module's builtins as fallback, class locals and enclosing names, nested class global imports, and class nonlocal imports into the enclosing function.

**Axes.** Module vs. class vs. deferred code, local vs. declared global vs. declared nonlocal binding, and binding creation vs. deletion.

**Tests.** Add observable fixtures for all reported outcomes, retaining the earlier local-class isolation and deferred-scope controls.

**Boundary.** A local class import still shadows a module name until the local name is deleted.

**Replaces.** A copied class lookup becomes a live lookup. Previous scope tests stay.

**Results.** `125294b`. Both deletion cases and both enclosing scope update cases report no lines without the repair. Afterward each reports its expected line. The original class-local and deferred controls remain green.

## C10. Exercise the remaining observable checker cases

**Rule.** Each claimed path has an input that changes its observable result when its implementation is wrong.

**Findings.** F16.

**Change.** Put the CLI's dirty input in a second directory and a subdirectory. Add source inputs whose diagnostic depends on annotated receiver identity, evaluation scope for function defaults and decorators, and unknown starred positions before a literal argument. Shape `removes_cause`.

**Layer.** The existing CLI and source test suites own the checks.

**Cousins.** Keep the existing dirty and clean CLI paths, lambda default test, direct alias tests, and literal unpacking cases.

**Axes.** CLI directory and recursion, annotated versus ordinary assignment, definition-site expression vs. body, known vs. unknown argument positions, and no calls.

**Tests.** Add focused cases to `EncodingCheckTest` and verify selective mutations of iteration, receiver binding, expression lookup, and argument unpacking.

**Boundary.** The expected relative CLI locations and the encoded file remain controls for a broad match.

**Results.** `907dc99` and `ad79328`. Seven selective mutations each fail the named test in `final-mutations.txt`. They cover skipping the second directory, flattening traversal, removing annotated identity, skipping a decorator or a function default, retaining a position after a dynamic unpack, and adding a diagnostic to empty source. The working check passes every case.

## C6 follow-up. Keep dictionary overwrite order when unpacking

**Rule.** A known key in an unpacked dictionary has an unknown value if a later unknown entry could replace it. A later literal assignment establishes the value.

**Findings.** F17.

**Change.** Resolve dictionary unpacking from right to left. Track whether an unresolved later entry can shadow a known value, and retain whether the key is definitely present. Shape `removes_cause`.

**Layer.** The dictionary argument lookup owns key order and returns one result to the existing mode and encoding predicate.

**Cousins.** Inspect nested literal spreads, dynamic keys, direct mode keywords, and the encoding path that uses the same function.

**Axes.** Known vs. unknown dictionary entry, earlier vs. later override, and a literal keyword outside the unpacked dictionary.

**Tests.** Put an unknown mapping before and after a binary mode. Retain literal dictionary overwrite behavior and verify a direct binary mode alongside an unknown mapping.

**Boundary.** A final known binary mode stays unreported.

**Replaces.** Dictionary expansion records a possible overwrite in addition to the existing definite match.

**Results.** `9d3a734`. Two examples with a later dynamic dict entry fail before the fix and pass after it. A final binary literal and a direct binary keyword alongside an unknown mapping continue to suppress a diagnostic.
