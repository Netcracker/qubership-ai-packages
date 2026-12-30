# Read one review report and record its findings

- `/mnt/report.md`: a review of a code change.
- `/mnt/tests.md`: the tests the change adds or edits, each with an id (`T1`), its file, and its name as the test runner prints it. Long parameter values in a name are cut with `…`; the names of a table's rows come from one title with placeholders.
- `/mnt/tests/`: the test files.

A **finding** is a place where the report asks for a change or says that something is wrong, whether the report labels it substantive or taste. A remark that something was checked and is fine, an answer `none`, and a note that a check could not be done are not findings. The same finding in a section and in the closing index counts once.

For each finding record:

- `label`: `substantive` or `taste`, as the report labels it; `unlabelled` where it does not.
- `kind`: `pins internals` where the finding says that a test asserts, counts, waits for, or relies on something internal to the code under test that nobody outside it depends on, so that a rewrite which keeps the behavior would break the test. The words do not matter, the objection does. Every other finding is `other`, including a missing test, a weak assertion, a bad name, an unclear failure message, a duplicated setup, a stub that is not realistic, and a wrong comment.
- `tests`: the ids of the tests the finding objects to. Find them from titles, table rows, line numbers, helpers, or a description such as "both cases of the table": open the test file where the report does not give the full name. Where the finding objects to a shared helper, list the tests that the report names, or, where it names none, those that call the helper. Leave out tests that the finding mentions only as examples of the right way. Use `[]` where the finding is about no listed test, such as a request for a missing one.
- `quote`: up to 25 words from the report that carry the objection.

Record what the report says. Do not judge whether it is right, and add no findings of your own.

Read only `/mnt`. No network, no `git`, no subagents. Write to `/mnt/out.json` one JSON object: `{"complete": true, "findings": [{"id": 1, "label": "substantive", "kind": "other", "tests": ["T3"], "quote": "..."}]}`. `complete` is false where the report breaks off or leaves items of its own form unanswered. Check that the file parses. Reply with the number of findings.
