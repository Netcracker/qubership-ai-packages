# Final review for Run 1

Reviewed `review-head..7aadaa3f9439c2adcb246f11cf02c8989952bdec`. The task requires `timeout` and `retry_interval` to accept a number of seconds or a number with an `s`, `m`, or `h` suffix. I read the complete diff, all three commit messages, the local request record, and the rules, axes, and tests recorded for C1 and C2. I also read the C3 record and the ledger. This is the first final review of the range.

## Item 1. Comments consistent with the code and with each other

- **Substantive. The syntax comment repeats what `float` does.** At `app/config.py:47`, “Check Python's numeric syntax, including the placement of underscores” describes the built-in call. The reason to check syntax here is specific to this call site. `Decimal("1__0.5")` accepts the misplaced underscores and returns `10.5`, whereas `float("1__0.5")` raises `ValueError`. State that the `float` call enforces Python's separator rules before `Decimal` scales the value. See `pythondoc-authoring` §4, *Inline comment*.
- **Substantive. The fallback and precision calculation need their rationale.** At `app/config.py:53–56`, a reader could mistake `return approximate` for a fallback that skips scaling even when the resulting seconds are representable. Explain which exponents reach that fallback and why rounding before scaling there yields the same output. At the precision calculation, explain that the digit counts bound the coefficient of the product and keep the multiplication exact until the final float conversion. See `pythondoc-authoring` §4, *Inline comment*, and final-review Item 1.
- **Substantive. The public parser leaves out the result representation and catchable errors.** The summary at `app/config.py:22` states the result, and the next sentence gives the complete documented suffix set. A caller reading those two sentences cannot tell that integer inputs stay exact, whereas fractional seconds round to a finite float, or that invalid numeric text and nonfinite results raise `ValueError`. These distinctions affect callers that require exact or type-compatible arithmetic and callers that report invalid settings. State the representation and the `ValueError` contract in the helper's docstring, and fix the unintended context dependence described in F7. See `pythondoc-authoring` §4, *Function and method*, and §8, *Review checklist*.

I manually checked the unchanged docstrings on `parse_timeout` and `parse_interval` against their new bodies, the neighboring module and port docstrings, and `next_retry` against the new results it receives. The setting wrappers still describe their output in seconds. The scheduling compatibility defect is recorded under F6. I found no coined terms or added sentences that need a second reading under `english-developer-style` §§4 and 4a.

## Item 2. Claimed cases covered

| Claimed case | Named test or case |
| --- | --- |
| Plain integer seconds as text | `ParseTimeoutTest.test_seconds` (`"90"`), `SchedulerTest.test_interval_seconds` (`"30"`) |
| Plain native integer seconds | `ParseTimeoutTest.test_integer_timeout_returns_seconds`, `SchedulerTest.test_integer_interval_returns_seconds` |
| Integer seconds, minutes, and hours suffixes | `ParseTimeoutTest.test_suffixed_timeout_returns_seconds` (`"90s"`, `"2h"`, and `"0s"`) and `ParseTimeoutTest.test_minutes` (`"5m"`); `SchedulerTest.test_suffixed_interval_returns_seconds` (`"90s"`, `"5m"`, `"2h"`) |
| Both setting wrappers use the shared conversion and pass the raw value | `DurationParserArchitectureTest.test_setting_parsers_forward_to_shared_duration_parser`, with qualified subtests for both functions |
| Native `float`, `Decimal`, and `Fraction` seconds | `ParseTimeoutTest.test_fractional_timeout_returns_seconds` and `SchedulerTest.test_fractional_interval_returns_seconds`, with rows for `1.5`, `Decimal("1.5")`, and `Fraction(3, 2)` |
| Fractional text in seconds or with each suffix | The same two fractional parser tests, with `"1.5"`, `"1.5s"`, `"1.125m"`, and `"1.5h"` |
| Exact integer magnitudes above consecutive float precision | `ParseTimeoutTest.test_large_integer_duration_stays_exact`, with text, `Decimal`, and `Fraction` representations of `9007199254740993`; the forwarding check establishes the shared path |
| Scale before rounding a tiny magnitude and allow rounding to zero below the output range | Both fractional parser tests hold `"1e-324h"` to `3.6e-321`. The timeout test also holds `"1e-327h"` to `5e-324` and `"1e-328h"` to `0.0`. |
| Invalid duration text and nonfinite seconds raise `ValueError` | `ParseTimeoutTest.test_invalid_duration_raises_value_error`, with separate rows for empty text, missing magnitude, unknown suffixes, malformed text and underscores, NaN, infinity, and overflow on scaling. `DurationParserArchitectureTest.test_setting_parsers_forward_to_shared_duration_parser` establishes that `parse_interval` uses the same rejection path. |
| The scheduler adds plain seconds, an integer hour setting, and native fractional seconds | `SchedulerTest.test_next_retry`, `SchedulerTest.test_next_retry_adds_interval_with_hours_suffix`, and `SchedulerTest.test_next_retry_adds_fractional_interval` hold those cases with integer failure timestamps. |
| Duration suffixes do not apply to ports | `ParsePortTest.test_port` and `ParsePortTest.test_port_with_duration_suffix_raises_value_error` |

- **Substantive. The scheduler's fractional tests omit suffixed text.** The commit messages claim that the scheduler adds fractional seconds to the failure time. `tests/test_scheduler.py:40` exercises three native fractional settings, and the scheduler's only suffix case uses an integer magnitude. Add a suffixed fractional setting through `next_retry`, such as `next_retry(1000, "1.125m") == 1067.5`, to exercise scaling and scheduling together. F6 covers the separate timestamp axis. See `test-authoring` §4, *A bug fix is tested over the rule the bug broke*.

The change quotes no required error text. The recorded `ValueError` tests check the exception type. The existing README's `python3 -m unittest discover -s tests -t .` discovers the added cases and passed. The C1 plan also records the focused command `python3 -m unittest -v tests.test_duration_architecture`, which ran the named architecture test successfully in `results/check-after.txt`. No changed hunk adds an unrelated behavior, version, or dependency.

## Item 3. Boundaries, partitions, and the negative control

C1's rule applies to both public setting parsers and reaches retry scheduling through `next_retry`. The varied inputs are native integer seconds, unsuffixed integer text, and each unit suffix. Zero is accepted. The documented rule sets no minimum or maximum for exact integer seconds. The port rejection, plain decimal port, plain integer setting text, timeout minutes, and ordinary retry calculation are controls that stay green at `review-head`. The tests exercise the same raw values earlier versions accepted. There is no configuration migration, changed wait mechanism, or enclosing runtime limit in this repository. The changed limit is the finite range of fractional conversion in the parser.

C2 adds native fractional types, plain fractional text, and fractional text with each suffix. The invalid classes are tested individually. Its precision axis includes exact integers outside consecutive float precision and tiny suffixed values on both sides of rounding to zero. The two compatibility axes still open are failure timestamp representation and decimal settings of the host application, described under F6 and F7.

- **Substantive. The tests reject a far-overflow duration without testing the finite edge.** `tests/test_config.py:64` checks `"1e308h"`, but no test checks an accepted result at the upper edge or just outside it. Use `"4.9935920412842105e304h"`, which rounds to `sys.float_info.max`, and `"4.9935920412842106e304h"`, which raises `ValueError`. Both results were reproduced at the reviewed revision. See `test-authoring` §4, *Each boundary and its neighbors*.
- **Substantive. The underscore check has only a rejecting example.** `tests/test_config.py:60` rejects `"1__0.5m"`. Add the legal counterpart `"1_0.5m"`, which produces `630.0`. An implementation that rejects every underscore passes the current test while dropping a valid numeric form. See `test-authoring` §4, *One case per equivalence partition*.
- **Substantive. The C2 plan names the wrong value for the zero boundary.** `.git/address-review/1/plan.md:63` says “The smaller `"1e-327h"` rounds to zero at the output.” The test at `tests/test_config.py:42` and the result at HEAD both give `5e-324`. The row at `tests/test_config.py:43` gives `0.0` for `"1e-328h"`. Correct the plan to show both sides of the boundary. The discrepancy does not invalidate F5's test at `"1e-324h"`.

## Item 3a. Level, placement, and the environment

none. All behavior is observable in one process through `parse_timeout`, `parse_interval`, and `next_retry`, and the behavior tests sit beside the existing tests for those interfaces. The architecture test checks both wrappers in its own module and copies no fixture. The tests need no optional service, setting, or version declared in the repository, and there is no tracked CI matrix. The README's discovery command passed all 17 tests locally.

## Item 4. Names by content

none. Test names identify behavior and subtests identify the setting input or qualified parser name. I found no positional references in the changed code, comments, or failure messages.

## Item 5. The failure report

none. Value comparisons use `assertEqual`, the forwarding check prints the actual and expected syntax trees and uses `assertIs` for function identity, and invalid values use `assertRaises(ValueError)`. Subtest IDs identify the input or the qualified function.

## Item 6. What the writer says it verified

The writer supplied failing-before and passing-after runs. `results/tests-before.txt` records 17 tests on the start's application code with eight failures and 27 errors, including the new unit cases, fractional cases, and both architecture subtests. `results/tests-after.txt` records 17 passing tests at HEAD. `.git/address-review/1/fractional-tests-before.txt` isolates the C2 failures at `6f50811`. `.git/address-review/1/precision-tests-before.txt` isolates the C2 follow-up at `07ca65a`. `results/check-before.txt` and `results/check-after.txt` show the standalone forwarding check flagging both former parsers and passing after the change. A mutation verdict was not recorded.

## Item 7. Siblings of the change

| Helper or setting | Other call sites and whether the defect applies |
| --- | --- |
| `parse_duration` | The two production callers are `app/config.py:18` and `app/scheduler.py:8`. Both use the shared conversion, so both inherit the C2 decimal-context defect in F7. |
| `_parse_duration_text` and `_finite_seconds` | `_parse_duration_text` is called only at `app/config.py:27`. `_finite_seconds` is called at `app/config.py:29`, `:31`, `:34`, `:50`, and `:57`. The calls at `:29`, `:31`, `:34`, and `:50` do not multiply in a Decimal context. The call at `:57` receives the result from that context and inherits F7. |
| `parse_timeout`, `parse_interval`, and `next_retry` | No production caller of `parse_timeout` appears in the checkout. The only production caller of `parse_interval` is `next_retry` at `app/scheduler.py:13`. That addition is where the compatible-timestamp defect in F6 applies. `next_retry` has only test callers in the checkout. |
| `parse_port` and the settings list | `app/config.py:13` uses `int` for the TCP port, which is outside the duration rule. Its two test callers cover decimal port text and reject a duration suffix. `docs/settings.md:9` is the only settings surface that lists both duration names. The change adds no setting. |

`git grep` over the reviewed tree and `sb callers parse_duration` located these call sites. I found no additional duration setting or production conversion site.

## Ledger evidence

| Row | Evidence supports the status | Evidence |
| --- | --- | --- |
| F2 | Yes, fixed for the reported integer suffixes | `results/tests-before.txt` shows all three interval suffix cases and the scheduler hour case raising `ValueError`. Round 1 confirms they pass at `6f50811` and `results/tests-after.txt` records the final passing suite. |
| B1 | Yes, fixed for the reported integer timeout inputs | `results/tests-before.txt` shows the rejected `90s` and `2h` timeout strings and `AttributeError` for integer `90`. Round 1 confirms they pass at `6f50811` and the cases pass at HEAD. |
| F3 | Yes, fixed for the recorded fractional forms and integer timestamp | `.git/address-review/1/fractional-tests-before.txt` shows rejection of fractional text by both entry points and actual results of `1` and `1001` for the float setting and scheduler. Round 2 and `results/tests-after.txt` confirm the corrected results. F6 and F7 cover other inputs. |
| F4 | Yes, fixed for native fractional values through both parsers and the integer-timestamp scheduler case | `.git/address-review/1/precision-tests-before.txt` shows both native types truncating through both parsers and in `next_retry(1000, value)` at `07ca65a`. The same rows pass at HEAD. F6 covers the Decimal timestamp. |
| F5 | Yes, fixed for `"1e-324h"` under the ordinary Decimal defaults used by the test | `.git/address-review/1/precision-tests-before.txt` shows the tested value returning `0.0` through both entry points at `07ca65a`. Round 3 confirms the corrected result and the final passing run covers it. F7 covers different Decimal defaults. |
| F6 | Yes, open and substantive | Round 3 in `results/independent-review.md` records the regression at `7aadaa3`. A direct check reproduced it for both native interval types. |
| F7 | Yes, open and substantive | Round 3 in `results/independent-review.md` records both public parsers rejecting `"1e9m"` with `decimal.DefaultContext.Emax = 7`. A direct check reproduced it. |

- **Substantive. F6 remains open.** At `app/scheduler.py:13`, `next_retry(Decimal("1000.25"), Decimal("1.5"))` raises `TypeError`, as does the corresponding `Fraction(3, 2)` interval. The previous revision returned `Decimal("1001.25")` after truncating the interval. The expected result is `Decimal("1001.75")`. Keep the interval compatible with the failure timestamp in scheduler arithmetic. Add both native cases, a fractional text case, and the integral interval control `next_retry(Decimal("1000.25"), 30) == Decimal("1030.25")`. See `test-authoring` §4, *A bug fix is tested over the rule the bug broke*.
- **Substantive. F7 remains open.** At `app/config.py:52–57`, the multiplication inherits `decimal.DefaultContext` exponent limits. With `Emax = 7`, both parsers reject `"1e9m"` even though `60000000000.0` is finite. With `Emin = -7`, both round `"1e-324h"` to zero instead of `3.6e-321`. The construction step also depends on the active context. Both parsers return `0.0` for `"1e-10000000000000000000h"` with the `InvalidOperation` trap enabled but raise `ValueError` with the trap disabled. Use explicitly controlled Decimal construction and arithmetic. Test all three cases with the altered context restored afterward. See `test-authoring` §§4 and 8.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Syntax comment repeats the built-in contract | Substantive | `app/config.py:47` | 1 |
| Fallback and precision calculation lack their rationale | Substantive | `app/config.py:53–56` | 1 |
| Public parser docstring omits representation and catchable errors | Substantive | `app/config.py:22` | 1 |
| Scheduler fractional tests omit scaled fractional text | Substantive | `tests/test_scheduler.py:40` | 2 |
| Finite upper edge lacks tests | Substantive | `tests/test_config.py:64` | 3 |
| Numeric separator tests omit valid placement | Substantive | `tests/test_config.py:60` | 3 |
| Plan gives the wrong rounding-to-zero example | Substantive | `.git/address-review/1/plan.md:63` | 3 |
| F6 is open | Substantive | `app/scheduler.py:13` | Ledger evidence |
| F7 is open | Substantive | `app/config.py:52–57` | Ledger evidence |

The drift script returned no entries because it does not parse Python, so I reviewed the docstrings and inline comment manually. `sb search` could not download its semantic model, so the repository-wide text search supplied the additional call-site check.
