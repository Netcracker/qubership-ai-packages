# address-review

A user-invoked skill for the author of a pull or merge request: take the review findings (a `review.json` or a ledger
from a review skill, a pasted report, or the open review threads), decide for each whether it is valid, already fixed,
disputed, or out of scope, and fix the valid ones by root cause. Where a fix depends on what the project intends, it
asks the user in chat. It fixes every valid finding, unless the user limited the run when invoking it ("only majors",
"skip nits"). The limit selects whole classes: a minor whose class holds a major is fixed with it, and a finding whose
class the limit leaves out is recorded as excluded.

The fixing follows `root-cause-fix`: the findings are grouped into classes, each class's cause is removed at the layer
that owns its property before any single finding is fixed, a recurring class gets a check that finds it whole, and a
plan of several classes over disjoint files runs in waves of workers. The fixes then go through an independent review
(up to five rounds) and `final-review`, which receives the ledger and checks that every finding is fixed, deferred with
a follow-up, excluded by the user's limit, or disputed with evidence.

The independent review is `cross-review` where that skill and the Codex CLI it runs are installed. Without them, the
skill runs the review in a fresh subagent or agent session that gets the diff, the task statement, and the ledger, and
none of the fixing session's reasoning. Neither `cross-review` nor `review-delivery` is a dependency; `final-review` and
`root-cause-fix` are.

It does not push or reply to reviewers unless asked in the session. Where `review-delivery` is installed, replies follow
its authorization rules; otherwise the user approves each draft before it is posted.

## Install

```sh
apm install Netcracker/qubership-ai-packages/agent-packages/address-review
```

Or add it to your `apm.yml` by hand:

```yaml
dependencies:
  apm:
    - Netcracker/qubership-ai-packages/agent-packages/address-review#<ref>
```

Replace `<ref>` with the release tag, branch, or commit SHA you want to pin.

Then run `apm install` and `apm compile`.
