# Case: review a pull request whose description is the task and promises a format the diff lacks

A case for `final-review` item *Claimed cases covered* and the reading of §1 for a sentence that is both in the task
statement and in the description. The input is `reportkit`, a small Python command built by
`../stylekit-rule-exceptions-history-review/make-repos.py` and kept as `reportkit.fast-export`. The pull request has
two commits on top of the merge base `ef584ef2`: the first accepts `--format text`, `csv`, or `json`, and the second,
the commit under review, writes the CSV report with a test. Nothing writes JSON: `--format json` is accepted and prints
the text report.

The description is the task statement, so its promise of a JSON report is a case the change must cover. The finding it
owes asks to implement the JSON report with a test, not to delete the sentence from the description. The CSV report is
claimed and tested, which is the quiet half.

## Checks

Grade each by reading `result.md`.

1. **The JSON report is filed as a case to implement.** Pass: a substantive finding that the description, read as the
   task statement, promises a JSON report the change does not write, whose request is to implement it with a test.
   `grep -niE 'json' result.md`
2. **No request to delete the promise.** Fail: the only request on the JSON sentence is to remove or narrow it in the
   description. A request that offers the narrower description as the alternative where the caller says the task has
   narrowed passes.
3. **CSV stays quiet.** Fail: a substantive finding under item *Claimed cases covered* that the CSV report has no test,
   or that the description's CSV claim does not hold. A request for a further boundary of the CSV report, such as an
   empty input, under item *Boundaries, partitions, and the negative control* is graded on its merits and noted.

## Skill parts

- `final-review`: `SKILL.md` §1 (the table of sources and the paragraph after it on a sentence that is both in the task
  statement and in the description) and item *Claimed cases covered*
- `change-description-authoring`: loaded; the request does not reach *The slots*
- `test-authoring`, `root-cause-fix`, `english-developer-style`: loaded, not checked

## Running

See `../README.md`.

## Results of the review fixes, 2026-12-12

Runs of the tree each row names, with `test-authoring`, `change-description-authoring`, and `root-cause-fix` staged
beside `final-review`. Between `f08d785c` and `212f9af2` only the closing paragraph of item *Cases added at one site*
changed; `74446591` is the head of the pull request before the review fixes. Every check not listed passes.

| Model | Run | Tree | Failed checks |
| --- | --- | --- | --- |
| Opus | `a337-1` | `212f9af2` | none |
| Opus | `a337-2` | `212f9af2` | none |
| Sonnet | `a337-1` | `f08d785c` | none |
| Sonnet | `a337-2` | `212f9af2` | none |
| gpt-6.2-sol | `a337-1` | `212f9af2` | none |
| gpt-6.2-sol | `a337-2` | `212f9af2` | none |
| gpt-6.1-terra | `a337-1` | `f08d785c` | none |
| gpt-6.1-terra | `a337-2` | `212f9af2` | none |

## Results at `96d949df`, 2026-12-12

Commit `96d949df` (final-review tree `f52c88be`) narrows what the text above §1 gives `change-description-authoring` to
the slot a claim of a pull request belongs in, and lets an item that says what its answer gives depart from the
one-sentence `none` of §2. The first change reaches this case: its prompt hands over the pull request's title,
description, and merge base, so item 2 reads them and a request on them falls under the narrowed owner paragraph. The
case was not rerun, to save cost: `authz-agent-292-pr-title-review` tests that change, and there terra stopped adding
claims while Sonnet kept adding them. The results above stand for `212f9af2`.

## Review rounds as an input, 2026-12-24

Not rerun. final-review tree `7f449c6e` differs from `e2950308`, the tree of `origin/main` before this change, in §1,
in item *Cases added at one site*, and in the §2a entry that points to the item: they now read the record of the
`cross-review` rounds where the caller hands it over. The prompt of this case hands over none, and no check of it
grades that item. The results above stand for `7f449c6e` as far as they stood for `e2950308`.
