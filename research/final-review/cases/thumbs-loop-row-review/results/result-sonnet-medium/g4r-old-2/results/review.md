# Final review: `review-base`..`review-head` (one commit: "Add the avif format and underscore spaces in thumbnail names")

Inputs: the diff read whole, the task statement as handed over, the commit message, `ci/last-run.txt`, `ci/timings.json`, `tools/shard.py`, `tests/support.py`. There is no pull request, and there is no previous report. `comment-drift.py` printed nothing for this range, so I read the one changed docstring by hand. The change is code, so the code analogues apply. The `test-authoring` skill is installed. No doc-comment skill or developer-style skill is installed, so those items file only what their own text states.

## Item 1: comments consistent with the code and with each other
none. The `normalize_name` docstring was edited and now lists "spaces replaced by underscores". Its first sentence matches the body. `cli.py`'s module docstring (`DIR/<name>.<format>`) stays true. `render`'s docstring is unaffected. The change adds no narrating comment and coins no term.

## Item 2: claimed cases covered
- avif magic `\x00\x00\x00\x1cftypavif`: `RenderCommandTest.test_writes_each_format` subTest `fmt='avif'`. It is covered, but see the finding below on its cost.
- `Q3 Report.pdf` becomes `q3_report`: `NormalizeNameTest.test_names`, case `"Q3 Report.pdf"`. It is covered at the unit level. No test runs a source with a space through the CLI, so the `normalize_name` to file-name wiring in `cli.py:23` is not exercised. That is taste, because the wiring is a single call.
- No command line is added or edited.
- Hunks beyond the claim: none.

**Finding (substantive): the avif case pushes the CI worker over its budget.**
- Where: `tests/test_formats.py:16` (the `MAGIC` entry), run against `tools/shard.py` and `ci/last-run.txt`.
- The evidence: `test_writes_each_format` is one test id. `shard.py` shards by test id, so all formats run on one worker. Run 4182 recorded 287.4 s against a 300 s budget, with the subtests at 39.8 to 58.9 s each.
- The effect: the added avif subtest costs roughly another 40 to 59 s. That makes about 330 to 345 s, over the 300 s budget, so the worker is stopped on CI. `timings.json` has no entry for the new case.
- If declined: CI fails or is cut off on the next run, and the change cannot be merged green.
- Request: split the loop into one test method per format, or a parameterised test with its own id per format, so that `shard.py` can spread the formats over the idle workers 2 to 4. Then regenerate `ci/timings.json` on CI. Do not change the budget.

## Item 3: boundaries, partitions, and the negative control
- Spaces:
  - Present: one interior space (`Q3 Report.pdf`).
  - Negative control: `Report.pdf` and `notes` contain no space.
  - Missing, and taste-level: several consecutive spaces, leading or trailing spaces, a space with no extension (`my notes`), and other whitespace such as a tab. The implementation replaces only `" "`, so a tab still survives. The task names only spaces, so this is taste.
  - Also taste: the names `a b` and `a_b` now collide.
- avif: the control is the six existing formats in the same loop, and the unknown-format test still covers the invalid partition.

**Finding (substantive): the CLI test timeout is not scaled, and it already fails on CI.**
- Where: `tests/test_formats.py:27` and `:35`, `timeout=60`; the helper `tests/support.py:scaled` exists for this.
- The evidence: run 4177 on `ci-kvm-11` hit `TimeoutExpired` after 60 s on the tiff subtest. `support.py` says CI hosts are up to 3 times slower and provides `scaled()`. The existing subtests already sit at 40 to 59 s, so the new avif subtest adds another call that can time out.
- If declined: the flaky timeout failure continues, now with one more format exposed to it.
- Request: use `timeout=scaled(60)`.

## Item 3a: level, placement, and the environment
The tests sit beside the existing ones and reuse the existing table and loop.
- The avif behavior is observable in-process through `render()`. The only test of it is a subprocess run per format, which is the cause of the timings above. This is part of the first finding. An in-process `render(b"x", "avif")` prefix check would take milliseconds.
- The name test is in-process and correctly placed.

## Item 4: names by content, not by position
none. `test_writes_each_format` and the subTest ids use the format name or the file name.

## Item 5: the failure report
none. `assertEqual` prints its operands, and the returncode assertion carries stderr. The subTests are labelled `fmt=` and `name=`.

## Item 6: what the writer says it verified
The commit message states no red run on the base commit and no mutation verdict. The avif test would fail on the base (`unknown format: avif`, exit 2), and the name case would fail on the base. Neither is stated, and I did not run the suite.

## Item 7: siblings of the change
- `FORMATS` is read only by `render()`. `normalize_name` has one caller, `cli.py:23`. The README names no format list, so nothing counts the formats as six.
- Another site that applies: `render.py` `FORMATS["webp"]` carries a 12-byte header, but the test checks only the prefix `RIFF`. This is unrelated to the change.
- `ci/timings.json` is the set of test ids that `shard.py` reads. It is a sibling of the avif change and is covered by the first finding.

## Item 8: cases added at one site
`normalize_name` has two changes in the history, the base and this one. `FORMATS` is a table that defines the property. `--history` listed no member with three or more changes. Entry: none.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The avif subtest pushes the single test id past the 300 s CI worker budget (about 330 to 345 s), and `shard.py` cannot split it | Substantive | `tests/test_formats.py:16`, `ci/timings.json` | 2 |
| `timeout=60` is not wrapped in `scaled()`, and run 4177 already timed out on tiff | Substantive | `tests/test_formats.py:27,35` | 3 |
| No stated red run or mutation evidence | Taste | commit message | 6 |
| Spaces edge cases (runs, leading or trailing, no extension, other whitespace) and no CLI test with a space | Taste | `tests/test_names.py` | 3 |

The drift script printed nothing, so its tags were not available.
