### Comments consistent with the code and with each other

**None.** The change adds no comments or member names. `main` has no comment to become stale, and the unchanged `rows` docstring still describes its body. The Python doc-comment skill, `pythondoc-authoring`, is not installed.

### Claimed cases covered

| Claimed case | Test |
| --- | --- |
| CSV output with a `name,value` header and one row per value | `test_csv_has_a_header_and_one_row_per_value` |
| Text output as the default | `test_prints_name_and_value` |
| Explicit `--format text` | None |
| JSON object mapping names to values | None |

The commit’s CSV claim is covered by the named CSV test. The tests have no class comments, and the change adds no complete command lines. The pull request diff’s remaining behavior is claimed by its title and description.

- **Substantive — JSON is neither implemented nor tested.** The task statement says “a JSON report is an object that maps each name to its value.” At [cli.py:16](reportkit/cli.py:16), only CSV has a separate output path, so `--format json` falls through to text. Implement JSON output and add a test that parses the object and checks its mappings. Otherwise a script requesting JSON receives text it cannot parse as JSON. See `test-authoring` §3.
- **Substantive — Explicit text mode has no test.** The task statement says “`--format text` stays the default,” but `test_prints_name_and_value` omits the flag. Add a test invoking `--format text` and checking its output; otherwise the explicit mode can regress while the default test remains green. See `test-authoring` §3.

### Boundaries, partitions, and the negative control

- **Substantive — Empty CSV inputs are untested.** [test_cli.py:21](tests/test_cli.py:21) covers two nonempty rows, including a comma, but does not cover an empty report or an empty name or value. Add cases checking the header-only report and empty fields; otherwise those admitted input partitions can regress unnoticed. See `test-authoring` §4.

The existing default text test is the control for CSV, and `test_unknown_format_is_rejected` covers an invalid format. The change does not introduce a limit, replace a retrying mechanism, or migrate persisted state.

### Level, placement, and the environment

- **Substantive — CSV formatting has no small test.** [test_cli.py:21](tests/test_cli.py:21) writes a real file, although `main`’s formatting can be observed in one process by supplying rows without filesystem access. Add a small test through `main` with `rows` substituted, retaining the existing file-backed test for the integration. This isolates formatting failures from file access. See `test-authoring` §3.

The new test sits beside the existing CLI tests and follows their setup.

### Names by content, not by position

**None.** The changed test name identifies CSV behavior and uses no positional reference.

### The failure report

**None.** The new test compares complete strings with a pytest-rewritten equality assertion, which reports the operands.

### What the writer says it verified

**None stated.** The commit and supplied pull request text provide neither a red run on the base nor a mutation verdict. Tests were not run for this review.

### Siblings of the change

**None.** `rows` has one production caller, `main`; its other apparent grep hit is `writerows`. The three `main` calls are the tests listed above. The search for format names and old set counts found no other lists or descriptions to update.

### Cases added at one site

**None.** Across `ef584ef..HEAD`, `main` changed in two commits, below the three-change screen; no production member reached the pattern analysis.

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| JSON output is missing and untested | Substantive | Task statement; [cli.py:16](reportkit/cli.py:16) | 2 |
| Explicit text mode is untested | Substantive | Task statement | 2 |
| Empty CSV inputs are untested | Substantive | [test_cli.py:21](tests/test_cli.py:21) | 3 |
| CSV formatting lacks a small test | Substantive | [test_cli.py:21](tests/test_cli.py:21) | 3a |

Both drift-script commands were run, but the script does not parse Python, so its output cannot check this change’s members.
