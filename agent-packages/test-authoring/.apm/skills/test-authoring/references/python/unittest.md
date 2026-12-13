# unittest

What Python's standard-library `unittest` prints, which assertions carry the values, how `subTest` affects sharding,
and how order dependence is checked. `unittest` is both the engine and the assertion library, so one file covers both
roles. The rules that use it are in `SKILL.md` §7, §8, and §9.

## What the runner prints

Verbose output prints `test_name (module.Class.test_name) ... FAIL` and the failure block prints the test method, the
traceback, and the `AssertionError` line. The module, class, and method name form the full identifier the T1 reader
sees first, so each carries its slot of §7.

## Which assertion prints the operands

`TestCase` equality and collection assertions print both operands; `assertTrue` and `assertFalse` on a comparison hide
them.

| Test line | Failure line |
| --- | --- |
| `self.assertEqual(ensure_bytes(-1), 0)` | `AssertionError: -1 != 0` |
| `self.assertTrue(ensure_bytes(-1) == 0)` | `AssertionError: False is not true` |
| `self.assertEqual(ensure_bytes(-1), 0, "ensure_bytes(-1)")` | `AssertionError: -1 != 0 : ensure_bytes(-1)` |
| `with self.assertRaises(ValueError): ensure_bytes(-1)` when nothing raises | `AssertionError: ValueError not raised` |
| `with self.assertRaisesRegex(ValueError, "negative"): ...` on mismatch | `AssertionError: "negative" does not match "too small"` |
| `self.assertCountEqual(got, want)` on mismatched counts | `AssertionError: Element counts were not equal:` followed by per-element counts |

Keep the optional message as the last argument (`msg=`); `unittest` appends it after the operands rather than replacing
them. `assertEqual(first, second)` prints `first != second` without `expected`/`actual` labels, and `assertCountEqual`
labels them `First` and `Second`; keep the order consistent within a file (actual first is the common convention in
Python). By default `unittest` truncates long diffs with `Diff is ... characters long. Set self.maxDiff to None to see
it.`; set `maxDiff = None` on the `TestCase` class when long structured comparisons need the full diff in failure
output.

## Parameterized cases and sharding

`with self.subTest(case="minus one"):` runs every iteration after a failure and prints each failing case under its
keyword label: `test_name (module.Class.test_name) (case='minus one') ... FAIL`. Give `subTest` keyword names that
identify the condition by content rather than a loop index.

`subTest` executes all iterations inside one `TestCase` method, so runners and parallel sharders treat the whole loop
as one indivisible test item. For fast small cases, `SKILL.md` §7 and the file's neighbors (§9) choose between a
`subTest` table and separate `test_*` methods on one helper. Where each row runs a medium or large act (a subprocess,
network I/O, a browser, a container, or heavy disk I/O) whose per-case runtime is non-trivial or risks a worker or
invocation budget, define each case as its own `test_*` method (written out directly or bound on the `TestCase` class
at definition time) so the engine discovers and distributes cases across workers independently (`SKILL.md` §7).

## Grouping assertions

Independent assertions on one result can be wrapped in `with self.subTest(...):` blocks so a failure in the first field
does not hide a failure in the next. For a batch result whose order is undefined, `self.assertCountEqual(got, want)`
compares elements as a multiset and fails on duplicates; use `set` comparisons only when the specification leaves
multiplicity open.

## Errors

Use `with self.assertRaises(ValueError) as cm:` to assert the exception type and inspect `cm.exception` for codes or
attributes. Use `assertRaisesRegex` only on the part of the message the specification defines.

## Order and flakiness

`unittest` runs test methods sorted by name by default, which hides order dependence. Check order independence by
shuffling method order with a printed seed (via `TestLoader.sortTestMethodsUsing` or running the suite under
`pytest-randomly`). Fix order dependence by removing shared mutable state in module globals, class attributes, or
mutable `setUpClass` fixtures rather than pinning method order.
