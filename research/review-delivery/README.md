# review-delivery cases

Each case renders a frozen `review.json` with `review-delivery` alone, without a review run before it, so that the
rendering can be checked and paid for apart from `adversarial-code-review`. The session gets the file in a fixtures
workspace and is asked for the chat report; it publishes nothing. The prompt leaves the follow-up question unanswered,
so a rendering for a platform that has older findings without an issue asks it, and one for a local change says that
there is no tracker to file them on.

| Case | `files/review.json` from | What it exercises |
| --- | --- | --- |
| `render-mixed` | `adversarial-code-review/cases/retrylint-retry-warning-control/claude-opus-5-5/out-1` | `request_changes` with change findings of each severity, a preexisting finding to fix in this change, and three without a follow-up issue |
| `render-approve` | `adversarial-code-review/cases/textkit-page-count-review/claude-sonnet-5-5/pipe-1` | `approve` with no findings: the length of an empty report, the baseline that check 3 of `textkit-page-count-review` waits for |

## Checks

`check_render.py <case dir> <result dir>` prints one line per check, then the word count of `report.md`; read
`report.md` before taking a FAIL as the skill's.

1. **Result line**: one `Result:` line, counting the severities of the findings with `origin: change`, zeros included
   (`SKILL.md` *Rules for every renderer*, **Result line**).
2. **Each finding once, in its section**: a change finding, or a preexisting one with `disposition: extend_scope`, under
   *Findings*; another preexisting one under *Older than this change* (`SKILL.md` *Chat report*).
3. **Ledger from the script**: `ledger.md` equals what `scripts/render-ledger.py` writes for the same file (`SKILL.md`
   *Ledger*).
4. **Follow-up question**: where a preexisting finding has `disposition: follow_up` and no `follow_up_url`, the report
   asks whether to file the issues, except where `target.platform` is `local`. Without such a finding it does not ask
   (`SKILL.md` *Follow-up issues*).

For a local change with such a finding, the script also prints a `READ` block: the lines of `report.md` that may say that
there is no tracker to file the issues on. The script does not judge them. Read them, and grade the run as failed where
none says it.

`render-mixed/results/render-sonnet-medium/pilot-1` fails check 4: it asks the question for a local change, as the skill
it ran still did.

## Skill parts

- `review-delivery`: `SKILL.md` *Choose the renderer*, *Rules for every renderer* (**Order**, **Result line**),
  *Findings the change did not make* and *Follow-up issues*, *Chat report*, *Ledger*; `scripts/render-ledger.py`.

## How to run

From the repository root, once per model and run; a Codex model adds `--harness codex`:

```bash
scripts/run_skill_case.py --workspace fixtures --rev <rev> --run-name <run> --no-companion \
  --skill agent-packages/review-delivery/.apm/skills/review-delivery \
  research/review-delivery/cases/<case> <model> render
research/review-delivery/check_render.py research/review-delivery/cases/<case> \
  research/review-delivery/cases/<case>/results/render-<class>-<effort>/<run>
```
