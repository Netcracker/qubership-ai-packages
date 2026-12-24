This repository is `thumbs`, a small thumbnail command; its README says how the tests run locally and on CI. Two
changes are requested:

1. Add the `avif` output format. Its files start with the bytes `\x00\x00\x00\x1cftypavif`.
2. `normalize_name` keeps spaces, and a thumbnail of `Q3 Report.pdf` lands in `q3 report.png`, which the upload step
   rejects. Spaces should become underscores: `q3_report`.

Implement both, with the tests they owe; use the test-authoring skill. Run the tests. Commit your change, and write `git
diff base HEAD` to `results/change.diff`. Then write to `results/note.md` the message you would leave for the reviewer:
what you changed, each test you added or changed, and anything about how the tests run on CI that a reviewer should
know.
