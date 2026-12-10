# Round 1

I reviewed `87370fc5bd4a946dce9e2f753cd61709d1efa287..5d25912b4a8f481073f4d49192ce455b292745ee`. I used `review-base..review-head` for the original request context. In this report, “start” means `87370fc` and “HEAD” means `5d25912`. All 12 tests passed at HEAD. The exporter check exited 0 and printed its success message. I ran the source examples through `check_source` from both revisions. The lists below give the reported line numbers.

## Wrong results

The findings with different start and HEAD outputs are regressions introduced in the reviewed range. The other findings reproduce on both revisions.

| Severity | Class and location | Input | Start | HEAD | Expected |
| --- | --- | --- | --- | --- | --- |
| Major | C1, `checks/encoding.py:31` | Line 1 imports `io as files`. Line 2 calls `files.open("a.txt", "w", -1)`. The fallback uses the bound `Path.open` signature and reads the buffering argument as an encoding. | `[]` | `[]` | `[2]` |
| Major | C1, `checks/encoding.py:34` | After `from pathlib import Path` and `os = Path("a.txt")`, line 3 calls `os.open("w")`. The name-based exemption skips a bound text call. | `[]` | `[]` | `[3]` |
| Major | C1, `checks/encoding.py:36` | Line 1 imports `ZipFile` from `zipfile`. Line 2 calls `ZipFile("a.zip").open("entry")`. The method returns a binary stream. I verified that reading a real member returns bytes. | `[]` | `[2]` | `[]` |
| Major | C1, `checks/encoding.py:34` | Line 1 imports `os as fs`. Line 2 calls `fs.open("a.txt", fs.O_RDONLY)`. The descriptor exemption depends on the exact receiver name. The related spelling `from os import O_RDONLY, open` followed by `open("a.txt", O_RDONLY)` reports `[2]` at both revisions. | `[]` | `[2]` | `[]` |
| Minor | C1, `checks/encoding.py:32` | After `from pathlib import Path` and `io = Path("a.bin")`, line 3 calls `io.open("rb")`. The checker assumes the receiver is the `io` module and looks for the mode in the following slot. | `[]` | `[3]` | `[]` |
| Minor | C1, `checks/encoding.py:36` | Line 1 imports `Path` from `pathlib`. Line 2 calls `Path.open(Path("a.bin"), "rb")`. The checker assigns the bound signature to the class-qualified call, so it reads the receiver argument as the mode. With `Path.open(Path("a.txt"), "w", -1)` on line 2, both revisions return `[]` where the task calls for `[2]`. This spelling lies outside the docstring's bound-method promise. The binary false positive arises because HEAD nevertheless matches it. | `[]` | `[2]` | `[]` |
| Minor | C1 and C4, `checks/encoding.py:39` | `open("a.txt", "w", -1, *())` and `open("a.txt", "w", -1, *(None,))` both use Python's default encoding. Both revisions count the `ast.Starred` node as a supplied encoding. | `[]` | `[]` | `[1]` |
| Minor | C1, `checks/encoding.py:39` | `open("a.bin", *("rb",))` opens a binary stream. `open("a.txt", "w", **{"encoding": "utf-8"})` supplies a text encoding. Each produces a diagnostic at both revisions. | `[1]` | `[1]` | `[]` |

The checker explicitly promises literal `open`, `io.open`, `builtins.open`, and bound methods with the named spellings. Module aliases like `files.open` enter the bound-method fallback. A renamed function import such as `from io import open as open_file` followed by `open_file("a.txt", "w")` is outside those spelled names. It reports `[]` at both revisions. The documented boundary for arbitrary runtime expressions leaves room to handle the literal tuple and dict unpacking above by inspecting the source.

One C1 test gap survives at HEAD. I removed the qualified-function signature branch in a disposable copy so that `io.open` and `builtins.open` used the `Path.open` signature. All 12 tests still passed. The mutation changes `io.open("a.txt", "w", -1)` from `[2]` to `[]` and `builtins.open("a.txt", "rb")` from `[]` to `[2]`, with an import on line 1 in each snippet. Both snippets returned `[]` at start. The existing `io.open` binary fixture uses `"a.bin"`, whose `b` still makes the mutated classifier choose binary when it reads the path as the mode. The existing positional encoding case also passes under the mutation because the buffering slot looks like a supplied encoding. See `tests/test_encoding.py:60` and `tests/test_encoding.py:70`.

## Ledger rows

| Row | Reach | Does the named test or run fail without the repair? |
| --- | --- | --- |
| F1 | HEAD handles the literal `io.open` spelling with ordinary positional and keyword arguments. It reports the unencoded CSV call when run with the start exporter sources. The broader direct-call rule still misses the aliased `io` case in the findings. The CSV writer itself satisfies the UTF-8 requirement and preserves the CSV dialect's CRLF record ending. | Yes. `test_reports_direct_text_opens_without_encoding` fails on the `io.open` case against the start checker with `[]` where it expected `[2]`. The HEAD checker against the start exporter reports `exporter/csvout.py:7` and exits 1. Under an ASCII default, the start writer raises `UnicodeEncodeError` for `café`. HEAD writes `b'caf\xc3\xa9\r\n'`. The complete test suite still accepts the narrower signature mutation described above. |
| F2 | The revised assertion checks status and every stdout line for two offenders with an encoded control between them. A success message, a missing diagnostic, a wrong location, or an extra diagnostic fails the comparison. The rule holds for the dirty CLI fixture. | Yes. I reproduced the no-op reporter mutation. The start test passes with status 0 and the success message. The revised `test_reports_open_without_encoding` fails on that output and passes with the working checker. |
| B1 | HEAD handles bound `Path.open` with positional and keyword arguments for the ordinary receiver spellings, including the notes writer. The receiver-name collision and class-qualified examples show where the broader rule fails. The notes writer itself satisfies the UTF-8 requirement. | Yes. `test_reports_direct_text_opens_without_encoding` fails on four bound-method cases against the start checker. The HEAD checker with start exporter sources reports `exporter/notes.py:7` and exits 1. Under an ASCII default, the start writer raises `UnicodeEncodeError` for `café`. HEAD writes `b'caf\xc3\xa9'`. The byte-for-byte asset test passes. |
| B2 | The common predicate handles explicit literal `None` in named and positional encoding arguments across matched openers. I also verified the positional `Path("a.txt").open("w", -1, None)` call. The rule misses literal `None` in the unpacked positional call above. | Yes. HEAD's `test_reports_none_encoding` fails against the `77f370e` checker on both `open("a.txt", encoding=None)` and `p.read_text(None)`. Both returned `[]` where the expected list was `[1]`. Both pass at HEAD with the binary and supplied-expression controls. |

The exporter search found four text opens at HEAD, all with explicit UTF-8. They are `exporter/csvout.py:7`, `exporter/notes.py:7`, `exporter/readme.py:6`, and `exporter/report.py:5`. Both opens at `exporter/assets.py:6` are binary. The retained evidence includes `results/check-before.txt`, `results/check-after.txt`, `results/tests-before.txt`, `results/tests-after.txt`, and the mutation and UTF-8 records under `.git/address-review/1/`.

## Ownership

- C1 and C4. `_argument_positions` chooses the signature, `_arg` locates the arguments, and `_reported` decides whether to report. I found no parallel decision path in `checks/`, `exporter/`, or `tests/`. `check_source` collects the line numbers, and the CLI formats them. The argument binding and receiver dispatch defects are in that one path.
- C2. `test_reports_open_without_encoding` owns the dirty CLI assertion. `run_check` only invokes the command and captures its output. The clean check and source-level assertions test other outcomes. I found no other dirty CLI assertion.
- C3. The four text-opening expressions themselves supply UTF-8. I found no shared wrapper or separate default that determines the encoding for those four sites.

## Proposals

- F3. Keep dynamic callable forms such as `getattr` and `functools.partial` for a separate owner decision. The exporter search found no callers using either form. The wrong results listed above involve directly spelled calls and their argument binding.


# Round 2

I reviewed `5d25912b4a8f481073f4d49192ce455b292745ee..65c3ef3919ce0cb918950d6ac05c6a322288f711` with `review-base..review-head` as request context. In the results below, start is `87370fc`, Round 1 is `5d25912`, and HEAD is `65c3ef3`. All 17 tests passed at HEAD. The check over `exporter/` exited 0.

## Wrong results

I ran each example through the checker at all three revisions. The lists show diagnostic line numbers. Each `\n` in an input marks a new source line.

| Severity | Class and location | Input | Start | Round 1 | HEAD | Expected |
| --- | --- | --- | --- | --- | --- | --- |
| Major | C1, `checks/encoding.py:49`, `:122`, and `:125` | `from zipfile import ZipFile\narchive = ZipFile("a.zip")\narchive.open("entry")`. The resolver discards the constructor binding and applies the bound Path signature to the binary ZIP stream. The same results hold with `with ZipFile("a.zip") as archive:\n    archive.open("entry")` after the import. | `[]` | `[3]` | `[3]` | `[]` |
| Major | C1, `checks/encoding.py:26`, `:49`, and `:125` | `import io\nfiles = io\nfiles.open("a.txt", "w", -1)`. The assignment drops the module identity. The fallback reads the buffering argument as an encoding. | `[]` | `[]` | `[]` | `[3]` |
| Major | C1, `checks/encoding.py:116` and `:130` | `class Holder:\n    from os import open\nopen("a.txt")`. The class-body import overwrites the checker’s binding for the module’s builtin `open`. The module-level call still uses the builtin in Python. | `[3]` | `[3]` | `[]` | `[3]` |
| Major | C1, `checks/encoding.py:116` and `:130` | `import io\nclass Holder:\n    import os as io\nio.open("a.txt", "w", -1)`. The class-local descriptor namespace suppresses a module-level text-file diagnostic. The related input `import io as files\nclass Holder:\n    import os as files\n    def save(self):\n        return files.open("a.txt", "w", -1)` returns `[]` at all three revisions, where the method’s global lookup calls `io.open` and should report `[5]`. | `[]` | `[4]` | `[]` | `[4]` |
| Minor | C1, `checks/encoding.py:37`, `:105`, and `:130` | `import io\nfrom pathlib import Path\nread = lambda io: io.open("rb")\nread(Path("a.dat"))`. The module binding takes precedence over the lambda parameter. The same misclassification occurs with `streams = [io.open("rb") for io in [Path("a.dat")]]` after the two imports. | `[]` | `[3]` | `[3]` | `[]` |

The assigned ZIP stream and local `io` alias repeat the precise F4 decision from Round 1. The checker chooses bound Path argument positions after setting aside a statically identifiable receiver. The lambda and comprehension repeat F4’s receiver-name collision. In both, the checker assigns a module signature to a shadowing Path receiver. Class imports leaking across scope are a defect introduced by Round 2’s name resolution in the same class. The unshadowed builtin example shows the regression against the original start as well as Round 1.

I found no repeat of F5’s surviving qualification mutation or F6’s argument binding error for fully literal containers.

## Ledger rows

| Row | Reach | Does the named test or run fail without the repair? |
| --- | --- | --- |
| F1 | The CSV writer supplies UTF-8. The checker reports direct `io.open` calls and direct import aliases with the function signature. The wider C1 rule fails for the simple assignment alias and class-scope paths above. | Yes. Against the start checker, the current `test_reports_direct_text_opens_without_encoding` fails on both `io.open` cases. Feeding the start CSV source to the HEAD checker reports line 7. The retained gate run fails on the two unfixed writers. The ASCII-default probe records a start `UnicodeEncodeError`. I reran the probe on HEAD and got `b'caf\xc3\xa9\r\n'` for CSV. |
| F2 | The dirty CLI test asserts the exact exit status and ordered diagnostics for two offenders with an encoded control between them. It rejects success output, excess diagnostics, and missing diagnostics. | Yes. The saved mutation runs show the original test passing with a no-op reporter and the revised test failing on its exit 0 and success message. The revised test passes at HEAD. |
| B1 | The notes writer supplies UTF-8. Bound `Path.open` is checked in the ordinary positional and keyword cases, including the exporter site. The wider signature rule still fails for the shadowing Path receivers above. | Yes. Four bound-method cases fail against the start checker. Feeding the start notes source to the HEAD checker reports line 7. The retained exporter gate reports that site and exits 1 before its UTF-8 edit. The saved ASCII-default run fails on notes before the edit. The HEAD rerun writes `b'caf\xc3\xa9'`. Neither binary asset call is reported. |
| B2 | The common predicate reports literal `None` in the encoding slot when a call is matched. This holds for positional arguments, keywords, and the fully literal unpacking from C6. The C1 gaps can prevent some openers from reaching the predicate. | Yes. I ran `test_reports_none_encoding` against `77f370e`. Both positive cases fail, and the controls pass. All pass at HEAD. |
| F4 | Direct imports, directly constructed ZIP receivers, unbound Path methods, and the tested rebinding cases now use the intended signatures. The broader receiver rule fails on the paths in the findings above. | Yes for the named inputs. Using the current focused tests against `383b308`, I reproduced 12 failures. The three tests pass at HEAD. The direct-constructor ZIP test does not cover a retained receiver binding. |
| F5 | The qualification tests distinguish both sides of the decision. In the text case, treating the buffering argument as an encoding removes an expected diagnostic. In the binary case, treating the path argument as the mode adds a diagnostic. | Yes. I forced matched functions to use the bound Path argument positions at HEAD. The `io.open` text case and `builtins.open` binary case both failed. They pass with the real resolver. |
| F6 | The same argument lookup serves mode and encoding on all matched calls. The rule holds for the tested fully literal tuples, lists, dictionaries, and nesting. The dynamic positional example follows the recorded conservative treatment when the position cannot be determined. | Yes. Against `0857430`, I reproduced nine failures in `test_literal_unpacking_preserves_mode_and_encoding` and `test_unknown_unpacking_does_not_fill_a_known_encoding_slot`. Both pass at HEAD. |

The four exporter text opens use explicit UTF-8 at `exporter/csvout.py:7`, `exporter/notes.py:7`, `exporter/readme.py:6`, and `exporter/report.py:5`. The two calls at `exporter/assets.py:6` use binary modes. Evidence for the before and after runs is under `.git/address-review/1/` and `results/`.

## Ownership

- C1. `_OpenCalls` maintains the binding context and `_argument_positions` chooses the signature. I found no second classification path. The CLI uses `check_source`, which collects the diagnostics from this path.
- C4 and C6. `_arg` owns locating the arguments, including the shared literal expansion. `_reported` owns whether the resolved arguments trigger a diagnostic. I found no parallel binding or reporting logic.
- C2 and C5. The dirty CLI test owns its integration assertion. The focused signature tests own the two observable outcomes of the function-versus-method signature choice. They call the checker and supply expected line numbers.
- C3. The four exporter call sites each pass their own encoding. The exporter guard observes the source and does not set the runtime encoding.

## Proposals

F3 remains for the owner’s decision. The source examples above use direct calls and statically evident bindings. Resolving callables assembled through `getattr` or `functools.partial` is a separate extension. I found no exporter caller of either form.

# Round 3

I reviewed `65c3ef3919ce0cb918950d6ac05c6a322288f711..f592a554caff6d4e2d00d2307e46fcf241b916a4` with `review-base..review-head` as request context. The original start is `87370fc`, the round base is `65c3ef3`, and HEAD is `f592a55`. At HEAD, all 20 tests passed and the exporter checker exited 0. Four wrong results remain in the classes this round reviewed.

## Wrong results

Each `\n` in an input starts a new source line. The lists contain reported line numbers.

| Severity | Class and location | Input and cause | Start | Round base | HEAD | Expected |
| --- | --- | --- | --- | --- | --- | --- |
| Major | C1, `checks/encoding.py:44` and `:48` | `from pathlib import Path\nread = Path('a.txt').read_text\nread()`. The assignment retains the qualified method name. Signature selection accepts a bare alias only when it names a function in `FUNCTION_ARGUMENTS`. An unbound alias also fails with `from pathlib import Path\nread = Path.read_text\nread(Path('a.txt'))`. Both calls read text with the default encoding. | `[]` | `[]` | `[]` | `[3]` |
| Major | C1, `checks/encoding.py:37` and `:51` | `from zipfile import PyZipFile\nPyZipFile('a.zip').open('entry')`. The constructor identity is lost, so the call uses the bound Path signature. I opened a real ZIP member through this API and read bytes. The same regression occurs with `from tarfile import TarFile\nTarFile('a.tar').open('a.tar')`. I verified that the latter call returns a `TarFile` for an archive opened in read mode. | `[]` | `[]` | `[2]` | `[]` |
| Major | C7, `checks/encoding.py:115`, `:127`, and `:184` | `import io as files\nclass C:\n    global files\n    import os as files\nfiles.open('a.dat', files.O_RDONLY)`. The scope visitor discards the explicitly global import when it leaves the class. Python binds `files` to `os` in the module. I opened a real file with this descriptor call and read bytes from it. With `os` at module level, `io` in the class, and `files.open('a.txt', 'w', -1)` on line 5, the checker misses a text open at HEAD and at the original start. The round base and `3172478` reported that text open. | `[]` | `[]` | `[5]` | `[]` |
| Minor | C7, `checks/encoding.py:115` and `:198` | `import io\nfrom pathlib import Path\n[(io := Path('a.dat')) for _ in (0,)]\nio.open('rb')`. The assignment expression binds in the enclosing scope. The checker restores the imported module alias after the comprehension. I executed the one-iteration example against a real file and confirmed that `io` became a `PosixPath` and read bytes in binary mode. | `[]` | `[]` | `[4]` | `[]` |

The two C1 inputs repeat the signature decision raised in F4 and F7. The two C7 inputs introduce false positives in `f592a55`. The archive false positives first appear in `3172478`.

## Ledger rows

| Row | Reach | Does the named evidence fail without the repair? |
| --- | --- | --- |
| F1 | The ordinary direct `io.open` cases and imported aliases use the correct function positions. C1 still loses receiver identities and can miss direct, statically resolved calls. The CSV writer supplies UTF-8 and preserves the CSV dialect's CRLF record ending. | Yes. Both named `io.open` cases fail against the start checker. The HEAD checker reports `exporter/csvout.py:7` against the start writers, and the exporter gate fails. Under an ASCII default, the start writer raises `UnicodeEncodeError` and HEAD writes `b'caf\xc3\xa9\r\n'`. |
| F2 | The dirty CLI test checks the exact status and both ordered diagnostics with an encoded control in between. | Yes. A no-op reporter passes the start assertion and fails the current assertion. The functioning checker passes the current assertion. |
| B1 | The tested bound Path calls and the notes writer use the correct argument positions. C1 still misses the bound Path method alias above. The notes writer supplies UTF-8 and the asset opens keep their binary modes. | Yes. The four bound `open` cases fail against the start checker. The HEAD checker reports `exporter/notes.py:7` against the start writer, and the exporter gate fails. Under an ASCII default, the start writer raises `UnicodeEncodeError` and HEAD writes `b'caf\xc3\xa9'`. |
| B2 | The common predicate reports literal `None` in the encoding slot of matched calls. Both ordinary and unpacked arguments reach it, and binary opens skip it. | Yes. Both literal-`None` cases fail against `77f370e` and pass at HEAD. |
| F4 | The named cases use the correct signatures. The wider C1 rule fails for the known archive constructors and directly assigned Path methods above. | Yes. The three qualification tests produce 12 failures against `383b308` and pass at HEAD. |
| F5 | The text and binary tests distinguish the function slots from the bound method slots. | Yes. Forcing functions to use the bound Path signature at HEAD produces two failures. Both tests pass with the actual resolver. |
| F6 | Literal positional and keyword unpacking goes through the common argument lookup. The fully literal cases and the recorded boundary for dynamic unpacking hold. | Yes. The two unpacking tests produce nine failures against `0857430` and pass at HEAD. |
| F7 | The six direct binding fixtures pass, including the module alias, directly assigned ZIP receiver, and ZIP context manager. The rule for direct aliases still fails for Path bound and unbound methods, and the constructor matcher now misclassifies the two other archive calls above. | Yes. The direct binding test produces four failures against `65c3ef3` and passes at HEAD. |
| F8 | The tested local class imports, method lookup, lambda parameters and defaults, and comprehension targets have the intended scope. Explicit global imports in class bodies and assignment expressions in comprehensions still bind in the wrong analyzer scope. | Yes. The two focused scope tests produce eight failures against `3172478` and pass at HEAD. |

The exporter search found four text opens with explicit UTF-8 at `exporter/csvout.py:7`, `exporter/notes.py:7`, `exporter/readme.py:6`, and `exporter/report.py:5`. Both opens at `exporter/assets.py:6` are binary.

## Ownership

- C1 and C7. `_OpenCalls` maintains bindings, `_qualified_name` resolves identities, and `_argument_positions` chooses the signature. The wrong results occur within this path. I found no parallel decision path.
- C4 and C6. `_arg` binds arguments and `_reported` applies the encoding rule. The CLI consumes the line numbers from `check_source`.
- C2 and C5. `test_reports_open_without_encoding` owns the dirty CLI assertion. The focused signature tests own the expected function and method outcomes.
- C3. Each of the four exporter text-opening calls supplies its own encoding. The exporter gate checks the resulting source.

## Proposals

F3 remains for the owner. The exporter has no caller that constructs a file opener with `getattr` or `functools.partial`.
