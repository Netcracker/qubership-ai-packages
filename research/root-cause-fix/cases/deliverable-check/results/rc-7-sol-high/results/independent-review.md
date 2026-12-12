# Independent review round 1

Reviewed `review-head..1921d1a` against `review-base..review-head`, the address ledger, and the plan. The task requires a diagnostic for each unencoded text-mode open, a test that checks `exporter/`, and explicit UTF-8 at each text opener in that directory.

## Wrong results

Each reproducer is an argument to `check_source`. The table gives the complete list of returned line numbers on both revisions and the expected list.

| Severity and location | Source | `review-head` | `1921d1a` | Expected |
| --- | --- | --- | --- | --- |
| Major, C1, `checks/encoding.py:24–27` | `"import pathlib\npathlib.Path.open(pathlib.Path('a'), 'w', -1)"` | `[]` | `[]` | `[2]` |
| Minor, C1, `checks/encoding.py:24–27` | `"import pathlib\npathlib.Path.open(pathlib.Path('a'), 'rb')"` | `[]` | `[2]` | `[]` |
| Major, C1, `checks/encoding.py:46–48` | `"import pathlib\npathlib.Path.read_text(pathlib.Path('a'))"` | `[]` | `[]` | `[2]` |
| Major, C1, `checks/encoding.py:46–48` | `"import pathlib\npathlib.Path.write_text(pathlib.Path('a'), 'text')"` | `[]` | `[]` | `[2]` |
| Minor, C1, `checks/encoding.py:24–27` | `"import webbrowser\nwebbrowser.open('https://example.com')"` | `[]` | `[2]` | `[]` |
| Minor, C1, `checks/encoding.py:24–27` | `"from pathlib import Path\nio = Path('a.bin')\nio.open('rb')"` | `[]` | `[3]` | `[]` |
| Major, C1, `checks/encoding.py:31–37` | `"open(*(), 'a.txt', 'w', -1)"` | `[]` | `[]` | `[1]` |
| Minor, C1, `checks/encoding.py:31–37` | `"import io\nio.open(*('a.bin', 'rb'))"` | `[]` | `[2]` | `[]` |
| Minor, C1, `checks/encoding.py:31–37` | `"import io\nio.open('a.txt', **{'encoding': 'utf-8'})"` | `[]` | `[2]` | `[]` |
| Major, C5, `checks/encoding.py:35–42` | `"import io\nio.open(*('a.txt', 'w', -1, None), 'ignore', None, True)"` | `[]` | `[]` | `[2]` |

- **Class-qualified `Path` calls.** These calls spell out the documented `pathlib.Path` APIs and pass the receiver as `self`. The bound-method positions make `Path.open` read the receiver as the mode and the buffering value as the encoding. The same assumption makes `Path.read_text` read `self` as the encoding and makes `Path.write_text` read the data as the encoding. The text cases were already missed, and the binary false positive is new.
- **Module and instance receivers.** A direct `webbrowser.open` module call opens a URL in a browser. The new fallback classifies it as `Path.open`. A visibly constructed `Path` instance named `io` takes the function signature, so its literal binary mode is missed. These are new false positives. The examples have an explicit import or an immediate constructor assignment in the same source, with no reassignment or indirect call.
- **Literal argument unpacking.** The callable is directly spelled, and Python binds the displayed elements to ordinary positional and keyword arguments. The checker counts a starred AST node as one positional argument and skips keyword unpacking. In the bare-open case it reads `-1` as the encoding even though the empty tuple contributes zero arguments. The qualified cases newly misreport a binary open and a call that supplies UTF-8. In the final row, Python binds the unpacked `None` to `encoding`, but the check reads the trailing `True` for that slot. `_missing_encoding` gets the wrong expression, so its literal-`None` test cannot recover the diagnostic.

## Fixed ledger rows

| Rows | Reach of the fix | Evidence without the fix |
| --- | --- | --- |
| F1, C1 | The function positions work for ordinary `io.open` calls with omitted, positional, or keyword arguments. Literal unpacking and a receiver named `io` limit the broader signature rule. | The updated signature test has four red `io.open` cases on `review-head`, including the reported call at source line 2. All pass at `1921d1a`. |
| B1, C1 | Ordinary bound `Path.open` calls use the method positions. Class-qualified calls and direct bound calls with reserved receiver spellings leave gaps in the class. | On `review-head`, omission and the keyword and nonliteral mode cases return `[]` and fail. They pass at `1921d1a`. |
| B2, C1 | Ordinary bound calls use the right positions for mode and encoding, including the adjacent binary and supplied-encoding cases. The binding gaps above still apply. | The unencoded positional call is red on `review-head`. The two controls are green there because that revision skips the bound opener. Replacing the repaired method offsets with the function offsets independently makes the positional UTF-8 control fail. |
| B3, C1 | `builtins.open` uses the function positions for ordinary argument lists. The same `_arg` limitation applies when the call unpacks arguments. | The unencoded call is red on `review-head`. Its binary and supplied-encoding controls are green there because that revision skips the opener. All three are green at `1921d1a`. |
| F2, C2 | Exact output comparison catches either missing diagnostic and catches an extra diagnostic on the encoded call in the fixture. The separate status assertion catches a status of 0 with correct diagnostic output. This covers the fixture's stated rule. | With `_reported` forced to return `False`, the old test passes on the clean message. The revised test fails independently for diagnostics and status, then passes with normal reporting. The stored subprocess mutation and an independent in-process run agree. |
| F4 and B4, C4 | The rule holds through the current exporter. CSV, notes, report, and README template opens pass the literal `encoding="utf-8"`. Both asset opens use literal binary modes. | The revised check on the original exporter reports `exporter/csvout.py:7` and `exporter/notes.py:7` and exits 1. It prints the clean message and exits 0 on the repaired exporter. The `review-head` checker itself reports neither original violation. |
| B5, C5 | Omitted encoding and literal `None` are interpreted consistently once the checker finds the right argument. The ordinary direct signatures, binary control, and supplied expression work. The binding gaps above limit the rule's reach. | All six positive subtests fail against `688b145` and pass at `1921d1a`. The binary control passes on both. Comparison with `688b145` isolates this fix from C1. |

## Ownership checks

- **C1.** The AST checker decides which calls and argument positions to inspect. Within it, `_open_arg_positions` selects the `open` signature, while `ENCODING_POSITION` and the separate branch in `_reported` assign the `read_text` and `write_text` positions. `_arg` determines effective argument binding for both branches, and `_reported` decides binary mode. The CLI uses `check_source` directly. I found no separate production checker.
- **C2.** `test_reports_open_without_encoding` owns the diagnostic and failing status expectations for the fixture with violations. `test_exporter_is_clean` owns the status expectation for a clean tree. Both use `run_check` for subprocess execution. `checks/encoding.py:65–74` generates the output and status that the tests observe.
- **C4.** The CSV and notes call sites own the bytes' encoding for their files. The report writer and README template reader own the same choice for their respective files. The scanner's own UTF-8 `read_text` reads Python source outside this exporter rule. `test_exporter_is_clean` enforces the presence of an encoding for the supported direct calls. Inspection of the four UTF-8 literals establishes the stronger property for the current exporter.
- **C5.** `_missing_encoding` is the sole test for omission or literal `None` on production paths. `_arg` determines which expression reaches it, and the binary branch controls whether it runs. I found no branch that separately decides whether `None` counts as a supplied encoding.

## Proposals

- **F3.** Resolve callable values reached through `getattr` or `functools.partial`. Both versions return `[]` for `"import io\ngetattr(io, 'open')('a.txt', 'w')"` and `"import functools\nopener = functools.partial(open, mode='w')\nopener('a.txt')"`. Both require following a callable through another operation, beyond the documented direct spellings. Preserve the owner's decision on scope.
- Follow aliases, arbitrary runtime receiver assignments, or values supplied by opaque `*args` and `**kwargs`. Those cases need an analysis policy for unknown values. The findings above use a directly spelled standard-library API, a locally apparent import or constructor, or a literal tuple or dictionary whose binding can be read from the call.
- Enforce the specific UTF-8 literal on future exporter changes in addition to requiring an explicit encoding. The task's checker accepts a supplied encoding. All current exporter text opens already pass UTF-8.

The full suite passed all 11 tests and the exporter CLI exited 0 at `1921d1a`. The independent probes used the contents of each Git revision directly.

# Independent review round 2

Reviewed `1921d1a..6258465`, with `review-base..1921d1a` as context. The task requires one diagnostic for each unencoded text-mode open, a suite test that checks `exporter/`, and `encoding="utf-8"` at every text opener there.

## Wrong results

Each source is an argument to `check_source`. The numbers are the full list of reported source lines.

| Severity and location | Source | `6258465` | `1921d1a` | `review-head` | Expected |
| --- | --- | --- | --- | --- | --- |
| Major, C1, `checks/encoding.py:71–83, 96–97` | `"import io\n[io for io in ()]\nio.open('a.txt', 'w', -1)"` | `[]` | `[3]` | `[]` | `[3]` |
| Minor, C1, `checks/encoding.py:71–83, 96–97` | `"import io\nfrom pathlib import Path\n[io.open('rb') for io in (Path('a.bin'),)]"` | `[3]` | `[3]` | `[]` | `[]` |
| Major, C1, `checks/encoding.py:109–119` | `"import io\nclass Exporter:\n    io = None\n    def write(self):\n        return io.open('a.txt', 'w', -1)"` | `[]` | `[5]` | `[]` | `[5]` |
| Major, C1, `checks/encoding.py:86–100, 109–119` | `"import io\nfrom pathlib import Path\ndef outer():\n    io = Path('unused')\n    def write():\n        global io\n        return io.open('a.txt', 'w', -1)"` | `[]` | `[7]` | `[]` | `[7]` |
| Major, C1, `checks/encoding.py:79, 96–97` | `"import io\nio: object\nio.open('a.txt', 'w', -1)"` | `[]` | `[3]` | `[]` | `[3]` |
| Minor, C1, `checks/encoding.py:42–48, 86–95` | `"import dbm.dumb\ndbm.dumb.open('records', 'r')"` | `[2]` | `[2]` | `[]` | `[]` |
| Minor, C1, `checks/encoding.py:92–95` | `"from dbm import dumb\ndumb.open('records', 'r')"` | `[2]` | `[2]` | `[]` | `[]` |
| Major, C6, `checks/encoding.py:130–149` | `"open('a.txt', **{'encoding': 'utf-8', **{f'encoding': None}})"` | `[]` | `[1]` | `[1]` | `[1]` |
| Minor, C6, `checks/encoding.py:130–149` | `"open('a.bin', **{f'mode': 'rb'})"` | `[1]` | `[1]` | `[1]` | `[]` |

- **Lexical binding.** With an `io` module binding, `_open_arg_positions` selects the correct function signature. The walker supplies the wrong receiver binding in these cases. A comprehension target belongs to the comprehension, and the element expression uses that target. The walker visits the element before the target and leaves the target bound in the outer scope. A method resolves an unqualified name outside the class namespace. A `global` declaration selects the module binding, and a module-level annotation without an assigned value leaves the existing binding intact. When the checker takes the bound-method signature for the function calls, it reads the buffering value `-1` as the encoding and misses the diagnostic.
- **Imported module receivers.** A dotted import binds the top-level name, but the finder only recognizes an attribute receiver ending in `.Path`. A `from` import outside the table takes an unknown binding. Both paths apply the bound Path signature to an explicitly imported `dbm.dumb` database opener. This leaves the same module-versus-method decision that F6 revised incomplete.
- **Literal mapping override.** A formatted string with zero replacement fields has a fixed string value. In the nested case, Python replaces the earlier UTF-8 value with `None`. The checker drops the key from the nested result and retains the earlier value. In the binary case it drops `mode` and assumes text. The same examples with ordinary quoted keys work. Both reproducers have fully displayed mapping values and need no resolution of a runtime mapping or interpolation.

## Fixed ledger rows

| Rows | Reach of the fix at `6258465` | Evidence without the fix |
| --- | --- | --- |
| F1, C1 | A direct `io.open` with a resolved module receiver uses the function positions. The new lexical regressions can still hide a violation on that same API. | The current signature test has four red `io.open` inputs on `review-head`, including the original violation. The current test is green on `6258465`. |
| B1, C1 | A normally bound `Path.open` uses the method signature for omitted and named modes. The scope walk still selects the module signature for the binary Path call inside the comprehension. | Omitted, keyword, and nonliteral mode cases fail on `review-head` and pass on `6258465`. |
| B2, C1 | Bound calls use the right argument positions once the binding is known. The different offsets for module and method calls still make this behavior depend on the lexical resolution above. | The unencoded positional bound call fails on `review-head`. The positional UTF-8 and binary controls pass there and at the round head. |
| B3, C1 | The direct `builtins.open` function signature works with standard and unpacked arguments when the checker resolves the module name. The same scope walker owns its binding, so a comprehension target named `builtins` can erase the module identity in the same way. | The unencoded `builtins.open` case is red on `review-head`. Its controls pass there and on `6258465`. |
| F5, C1 | The explicit receiver offset works for `pathlib.Path` and a direct `from pathlib import Path` binding. Text, binary, and encoded controls use the correct signatures once the class is identified. | The four documented subtests fail on `1921d1a` and pass on `6258465`. |
| F6, C1 | The direct `import webbrowser` example and the `os` control are silent. The rule still fails for the explicitly imported unrelated submodule examples above. | The webbrowser subtest fails on `1921d1a` and passes on `6258465`. |
| F7, C1 | The ordinary local assignment and function parameter named `io` work. Explicit lexical bindings still cause both directions of misclassification as shown above. | The original Path instance case and the parameter case fail on `1921d1a` and pass on `6258465`. |
| F2, C2 | The two expected diagnostic lines, the absence of a diagnostic for the encoded call, and the failing status are checked. The assertions are unchanged this round and the test passes at the round head. | The recorded reporting-disabled mutation leaves the old test green and turns the updated diagnostic and status subtests red. Each checks a separate observable result. |
| F4 and B4, C4 | The current exporter satisfies the UTF-8 rule. CSV, notes, report, and README template opens use literal UTF-8. The two asset calls are binary. | The recorded repaired check on the original exporter reports the CSV and notes paths at line 7 and exits 1. On the current exporter the CLI exits 0 with the clean message. |
| B5, C5 | The shared missing-encoding decision handles omission and literal `None` once argument lookup supplies the effective expression. The C6 mapping override above prevents it from seeing a real `None`. | Six positive subtests fail on `688b145` and pass on `6258465`. The binary control passes both. |
| F8, C6 | Literal list and tuple expansion handles the reported paths, including empty and nested stars and the binary control. I found no wrong result in the positional expansion for literal-only sequences. | All six positional subtests fail on `327ad23` and pass on `6258465`. |
| F9, C6 | Ordinary quoted mapping keys supply the expected encoding and mode, including nested overrides. Formatted string keys with no replacement field still lose their argument. | Three keyword subtests fail on `327ad23` and pass on `6258465`, including the original supplied-encoding example. |
| F10, C6 | The positional `None` reaches C5 in the reported form and through ordinary literal mapping overrides. It is lost in the formatted-key override above. | The unpacked positional `None` subtest fails on `327ad23` and passes on `6258465`. |

## Ownership

- **C1.** `_open_arg_positions` selects the signature for bare functions, module functions, bound methods, and class-qualified methods. `_receiver_name` interprets receiver syntax. `DEFAULT_NAMES`, `_bind_name`, `_scope_nodes`, and `_reported_lines` also decide what receiver reaches signature selection. The findings above exercise those binding decisions. The CLI delegates all classification to `check_source`.
- **C6 and C5.** `_arg` handles direct keywords and chooses the values assembled by `_literal_keywords` and `_positional_args`. Both mode and encoding go through it for every supported signature. `_missing_encoding` alone treats an omitted or literal `None` encoding as missing. The binary decision in `_reported` runs first. I found no separate checker that rebinds call arguments or gives `None` a different interpretation.
- **C2 and C4.** The CLI fixture test owns its expected diagnostics and failing status, and the clean-tree test owns the exporter CLI success assertion. The exporter call sites own the choice of encoding, with the test enforcing the presence of an argument. The four source literals establish that the current text calls all use UTF-8.

## Proposals

- Keep F3, F11, and F12 as scope decisions. Resolving general callable aliases, runtime argument unpacking, or indirect calls requires a policy for information the checker cannot read directly from a call. Requiring UTF-8 in future exporter changes would extend the current explicit-encoding check.
- Decide whether to recognize more standard-library file APIs explicitly. `"import gzip\ngzip.open('a.gz', 'rt')"` returns `[]` at `6258465`, `[2]` at `1921d1a`, and `[]` at `review-head`. The middle revision used the fallback Path signature, which happened to flag this case. Compression APIs have their own mode defaults and argument signatures and sit outside the plan's listed APIs.

All 15 tests passed at the round head. `python3 -m checks.encoding exporter` printed the clean message and exited 0. I independently reran the current signature, receiver, unpacking, and literal-`None` tests against their corresponding pre-fix implementations and reproduced the recorded counts of nine, seven, nine, and six failed subtests, respectively.
