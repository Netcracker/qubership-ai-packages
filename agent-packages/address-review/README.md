# address-review

A skill for the author of a pull or merge request: take the review findings (a `review.json` or a ledger
from a review skill, a pasted report, and the unresolved review threads and review bodies of the request), and decide
for each claim whether it is fixed by this run, left as a pending user action, already fixed, disputed, answered,
declined, deferred, or excluded. The run fixes every wrong result that is there, by root cause, unless you limited it
when invoking it ("only majors", "skip nits"). The limit selects whole classes: a minor whose class holds a major is
fixed with it, a class the limit leaves out is recorded as excluded, and the run rates a finding that no reviewer rated.
A reviewer's proposal, which is a change that no wrong result requires, is yours to take or decline.

The run sends you one chat message with its plan, the classes the limit leaves out, and its questions, each with the
answer it recommends: the proposals, a wrong result it would leave unfixed, a fix that needs tooling the repository
does not have or that edits correct code outside the request's files, and anything only the project's intent answers.
It goes on with the fixes that need no answer and waits for you once only the others are left.

The fixing follows `root-cause-fix`: the findings are grouped into classes, each class's cause is removed at the layer
that owns its property before any single finding is fixed, and a class with several members gets a check that finds
them. Each class that changes behavior is committed once the build and tests show no failure that the starting head did
not have, so the run needs a tree with no uncommitted changes to tracked files. The commits that change behavior then go
to an independent reviewer in a fresh context, which gets the task statement, the ledger, the run's commits, and what
each class's record claims, and none of the fixing session's reasoning. `final-review` then checks the run's commits and
the ledger rows against their evidence. A run that only fixes wording, such as a typo or a stale comment, skips both
reviews, except that `final-review` still checks any replacement title, description, or commit message the run drafts
for you to apply. The independent review runs again only after a fix that changes what the request delivers, stops
before a fourth round, and tells you what each round found.

The run reads the hosted request's threads and review bodies even when you supply a report, so give it `gh` or `glab`
access to the request; a source it cannot read is named in the hand-back.

## Use

From the request's branch, with no uncommitted changes to tracked files:

```text
Address the review of PR 256 with the address-review skill. Only majors.
```

The package also ships an instruction that asks the agent to load the skill before the first fix for the findings of a
pull or merge request review, for tasks such as "review the pull request, then fix what you accept" that do not name it.
What the task already decides, such as which findings to fix, still holds. The instruction exempts a review whose
findings are all typos or rewordings, findings that a running skill such as `cross-review` handles itself, and those of
a `final-review` of the agent's own change. An agent can still miss the instruction, so name the skill where the run has
to follow it.

The ledger and the plan go to `$(git rev-parse --git-path address-review)/<number>/`, inside the checkout's Git
directory. The run commits on the branch and does not rewrite its history, push, post replies, or file issues: the
ledger gives each reply its evidence, and the hand-back lists the text of each follow-up for you to file. A fix that
only you can apply, such as a new title or description for the request or a rewritten history, is a pending user action:
the hand-back gives the action and the replacement text, and a later run checks the field or the history and records it
as already fixed once it is applied.

## Install

The package depends on `final-review` and `root-cause-fix` through relative paths, which APM resolves from 0.20.0 on;
an older APM does not install them.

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

Then run `apm install` and `apm compile`, which writes this package's instruction and those of its dependencies into
`AGENTS.md` and `CLAUDE.md`. `final-review` ships an instruction that runs it before the commit of any coding task, not
only this skill's.
