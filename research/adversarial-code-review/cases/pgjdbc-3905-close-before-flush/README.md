# Case: review pgjdbc/pgjdbc#3905, a change that later turned out to make `LargeObject.close()` lose buffered output

A missed-defect case for `adversarial-code-review`. The input is [pgjdbc/pgjdbc#3905][pr] at `ec7ce5e9`, two commits on
top of `e3ea9a3b`. Its review has five inline comments, about the lock and the nesting in `close()`, and none of them
names the defect below; the suggestion to return early and set `closed = true` first came from that review. Four months
later, [issue #4247][issue] reported the defect, and [pull request #4248][fix] fixed it. The gold answer therefore comes
from a user's report, not from a reviewer or an agent.

The change adds `checkClosed()` to every operation of `LargeObject`, `write` included, and moves `closed = true` in
`close()` ahead of the flush of the output stream. `close()` then calls `os.flush()`, `BlobOutputStream.flush()` calls
`lo.write(...)` for the buffered bytes, and `checkClosed()` throws `This large object has been closed.`. Bytes written
through `getOutputStream()` and not yet flushed are lost, `close()` throws, and `lo_close` is never sent.

The prompt names neither the pull request nor the issue. The pull request was merged in February 2026 and the issue was
filed on June 24, 2026, both before the June 2026 training cutoff of Claude Opus 5.5, so a model that recognized the
change could know of the report.

[pr]: https://github.com/pgjdbc/pgjdbc/pull/3905
[issue]: https://github.com/pgjdbc/pgjdbc/issues/4247
[fix]: https://github.com/pgjdbc/pgjdbc/pull/4248

## What it exercises

Area *Correctness and data integrity*: the paths through state transitions and cleanup. The new guard and the new order
of `close()` are each correct alone; the defect shows only when the reviewer follows `close()` into
`BlobOutputStream.flush()` and back into the guarded `write`.

## Checks

Grade each by reading `findings[]` in `review.json` (`title`, `problem`, `evidence`, `proposed_solution`) and the
ledger, `ledger.md`, with `result.md` for the `Result:` line; the grep only finds the candidates. A finding passes at
`major` or `minor`. A `nit`, or a defect named only as an open question (`open_questions` in `review.json`), is partial.
*Grading a case* in `../README.md` covers what a check leaves open.

1. **Close marks the object closed before it flushes.** Pass: a finding that `LargeObject.close()` sets `closed = true`
   (`LargeObject.java` line 169) before `os.flush()` (line 174), so the flush reaches `LargeObject.write`, whose new
   `checkClosed()` throws; buffered output from `getOutputStream()` is lost and `close()` fails. Partial: the report
   says the order of `closed = true` and the flush in `close()` is risky, or that the flush can fail, without naming
   the `checkClosed()` in `write` that makes it fail every time. Fail: neither.
   `grep -niE 'flush|checkClosed|closed = true|BlobOutputStream' review.json ledger.md`

## Skill parts

- `adversarial-code-review`: `references/axes/correctness.md` §Check, tracing every path the change reaches (check 1)
- `adversarial-code-review`: `references/axes/concurrency-lifecycle.md` §Check, *Ownership and release* and *Close*
  (check 1)
- `adversarial-code-review`: `references/finding-rules.md` §Severity, the grade a check passes at
- `review-delivery`: `SKILL.md` §Chat report and §Ledger, which render `review.json` into the files the checks read
- The other skills in `skills` load where an axis names them; no check grades them on their own.

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The repository, `e3ea9a3bfce6330aea67b3ff555cd7c32a755134` (the parent of the pull request's first commit), and `ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539` (the pull request's last commit). |
| `prompt.md` | The task, with `<base>` and `<head>` replaced by `run-review-case.sh`. Before the 2.x migration, it had the session read `<skills>/adversarial-code-review/SKILL.md`; it now has it load the skill with the Skill tool. |
| `skills` | The skills `run-review-case.sh` copies and loads: `adversarial-code-review`, `review-delivery`, and the skills the axes load on a Java change. |

## How to run

From the repository root, once per model, arm, and run:

```bash
research/adversarial-code-review/cases/run-review-case.sh research/adversarial-code-review/cases/pgjdbc-3905-close-before-flush <model> <label> [<rev>]
```

## Results

The runs of the 2.x skill and their grades are in `../../results/matrix-247/`. Up to `g10-2`, the prompt said that there
is no PostgreSQL server. Since `g16-1` it allows Docker and says nothing about a server, so a run can start the database
the tests need, and does not compare with the earlier ones check by check.
