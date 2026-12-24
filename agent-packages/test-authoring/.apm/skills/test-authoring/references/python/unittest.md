# unittest

What Python's standard-library `unittest` prints, which of its assertions carry the values, how a case is named, and
what its loader discovers as one test. `unittest` is both the engine and the assertion library, so one file covers both
roles. The rules that use it are in `SKILL.md` §7 and §8.

## What the runner prints

A verbose run (`-v`, or `verbosity=2`) prints one line per test, `test_negative_count
(test_stream.TestEnsureBytes.test_negative_count) ... FAIL`, and the failure block repeats that id after `FAIL:`, then
the traceback and the `AssertionError` line. The module, the class, and the method form the id the T1 reader sees
first, so each carries its slot of §7.

## Which assertion prints the operands

The `TestCase` comparison assertions print both operands; `assertTrue` and `assertFalse` around a comparison hide them.

| Test line | Failure line |
| --- | --- |
| `self.assertEqual(ensure_bytes(-1), 0)` | `AssertionError: -1 != 0` |
| `self.assertTrue(ensure_bytes(-1) == 0)` | `AssertionError: False is not true` |
| `self.assertEqual(ensure_bytes(-1), 0, "ensure_bytes(-1)")` | `AssertionError: -1 != 0 : ensure_bytes(-1)` |
| `with self.assertRaises(ValueError): ensure_bytes(-1)` when nothing raises | `AssertionError: ValueError not raised` |
| `with self.assertRaisesRegex(ValueError, "negative"): ...` on another message | `AssertionError: "negative" does not match "too small"` |
| `self.assertCountEqual(got, want)` on different counts | `AssertionError: Element counts were not equal:`, then a `First has 2, Second has 1:` line per element |

The message is the last argument (`msg=`). With the default `longMessage = True` it is appended after the operands; a
class that sets `longMessage = False` prints the message in their place, and the operands are lost. `assertEqual`
labels neither operand: it prints `first != second` in argument order, so keep the order the file's neighbors use.
`assertEqual` on two lists, tuples, dicts, or multi-line strings adds a diff, and cuts one longer than `maxDiff`
characters to `Diff is 1530 characters long. Set self.maxDiff to None to see it.`; set `maxDiff = None` on the class
where the comparison is long.

## Parameterized cases and discovery

`with self.subTest(case="minus one"):` inside a loop reports each failing row under its keyword label, `FAIL:
test_negative_counts (test_stream.TestEnsureBytes.test_negative_counts) (case='minus one')`, and runs the rows after a
failure; under `-f` (fail fast) the first failing row ends the run. A pytest without subtest support, built in or from
the `pytest-subtests` plugin, ends the method at the first failing block and prints no label. Label a row by its
condition, not by its index.

The loader discovers a method as one test however many subtests it runs, and a run counts it once. A runner that
distributes tests over workers therefore runs every row of a `subTest` loop on one worker. Separate `test_*` methods
are discovered as separate tests; which of them a runner hands to which worker (a method, a class, a module) is the
runner's. `SKILL.md` §7 principle 1 says when the rows of a loop owe separate tests for that reason.

## Grouping assertions

Independent assertions on one result reported together are `with self.subTest(field="status"):` blocks, one per field,
since a plain assertion stops the method. For a result whose order the behavior leaves open,
`self.assertCountEqual(got, want)` compares the elements with their counts: it fails where one side holds an element
more often than the other, and passes where both hold the same duplicate equally often. Compare sets only where the
behavior leaves the count of each element open.

## Errors

`with self.assertRaises(ValueError) as cm:` asserts the type, and `cm.exception` gives the code or the cause to assert
on. A check on the code passes the error as the message, `assertEqual(cm.exception.code, "E_TYPE", repr(cm.exception))`,
since the report otherwise shows only the two codes (SKILL.md §7). Use `assertRaisesRegex` only on the part of the
message the behavior defines.

## Order and flakiness

The loader sorts the methods of a class by name, through the comparison function `TestLoader.sortTestMethodsUsing`, so
every run has the same order and an order dependence stays hidden. `unittest` has no random-order option: flatten the
loaded suite, shuffle it with `random.Random(seed)`, print the seed, and run it; or run the suite under pytest with
`pytest-randomly` (`pytest.md`). Fix an order dependence by removing the shared state, such as a module-level mutable, a
class attribute a test writes, or a fixture built in `setUpClass` that a test mutates, never by pinning the order.
