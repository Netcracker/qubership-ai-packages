Added the `avif` output format and made `normalize_name` turn spaces into underscores (`Q3 Report.pdf` becomes `q3_report`).

**Code** (`thumbs/render.py`)
- `FORMATS["avif"]` is `\x00\x00\x00\x1cftypavif`.
- `normalize_name` does `.lower().replace(" ", "_")`, and its docstring now says so.

**Tests**
- `tests/test_formats.py`: added an `avif` row to `MAGIC`. `test_writes_each_format` runs the CLI for it and checks that the written `report.avif` starts with all 12 header bytes. Before the fix it failed with `unknown format: avif`.
- `tests/test_names.py`: added two rows to `test_names`.
  - `Q3 Report.pdf` gives `q3_report`. It is the reported input and also checks that lower-casing still applies.
  - `two  spaces` gives `two__spaces`. Each space becomes its own underscore, so runs are not collapsed.
  - Before the fix they failed with `'q3 report' != 'q3_report'` and `'two  spaces' != 'two__spaces'`.
- No existing test was changed. The rows are subtests, so each is reported under its own label.

**Not covered**
- Whitespace other than a space, such as tabs, is not converted, because the request only mentions spaces.
- I left the `avif` file's full byte layout to the CLI-level test and added no smaller `render()` test. The CLI test already observes the result, which is the bytes written to disk.

The suite passes: 3 tests, OK, with `python3 -m unittest discover -s tests -t .`.
