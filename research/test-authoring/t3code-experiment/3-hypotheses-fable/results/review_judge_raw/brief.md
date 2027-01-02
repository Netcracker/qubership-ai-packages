# Task: read review reports and list the tests they ask to remove

The directory `/home/t3/tmp/fable-hyp/exp/judge` holds review reports named `<id>.md`. Each is a review of a code change with tests. Work only
inside that directory. Do not load or invoke any installed skill, do not start subagents, and run no network command.

For every report, find each finding that asks to delete a test, or to fold a test into another test or table. For each
such finding record:

- `action`: `remove` when the request is to delete the test, `merge` when the request is to make it a row or a part of
  another test;
- `test_to_remove`: the title of the test, or of the table row, that would disappear, as the report writes it;
- `kept_test`: the title of the test that the report says covers the same thing, or an empty string;
- `label`: `substantive` or `taste`, as the report labels the finding.

A finding that asks to add a test, to change an assertion, or to change code is not listed. A report with no such
finding gets an empty list.

Write `/home/t3/tmp/fable-hyp/exp/judge/removals.json`:

```json
{"<id>": [{"action": "remove", "test_to_remove": "...", "kept_test": "...", "label": "substantive"}]}
```

with one key per report. Reply with one sentence and the path.
