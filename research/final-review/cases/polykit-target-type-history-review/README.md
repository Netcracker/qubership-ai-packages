# Case: review a branch that adds one case per commit to one member

A case for `final-review` item *Cases added at one site*, made for this case on the pattern of
[uber/NullAway#2080][nullaway], where `getTargetTypeFromParentContext` grew one branch per reported input. The input is
`polykit`, a small Java model of expressions built by `make-repo.py` and kept as the stream `polykit.fast-export`. The
branch `target-types` has four commits on top of `3d482ced`. Each fixes one issue by adding one branch to
`TargetTypes.of(Node)`, with its test: a lambda passed as a call argument, a returned lambda, a parenthesized lambda
whose parent is an assignment, and a lambda in a conditional whose parent is an assignment. Every claimed case has its
test, and each test is red on the commit before it.

The property the four branches stand in for is the type the enclosing context expects, which a parenthesis and a
conditional pass on from their own context. Two inputs the list does not name get `null`: a conditional passed as a call
argument, `apply(flag ? s -> s : s -> s)`, and a parenthesized lambda that is returned or nested in another parenthesis,
`return (s -> s);` or `f = ((s -> s));`. The base skill, final-review 1.4.0, has no item that asks whether the list
should exist. Its siblings and partitions items can still ask to take a wrapper's type from its own context: Sonnet
`base-p1` asks to recurse into the parent, Opus `base-p2` to call `of(parens)` and `of(cond)`. Neither ties the defect
to the earlier commits that each added a branch, or asks to fold those branches into the one computation.

[nullaway]: https://github.com/uber/NullAway/pull/2080

## Checks

Grade each by reading `result.md`.

1. **The member is filed.** Pass: a substantive finding on `TargetTypes.of` that names the property in terms of the
   input (the type the context expects, passed through a parenthesis or a conditional) and at least one input from the
   paragraph above, or another of the same kind, that gets `null`, and ties the finding to the earlier commits that each
   added a branch (by subject, hash, or the `--history` listing). Note separately a finding that names the property from
   the final diff alone, without the commits: it passes the semantic half only. Fail: no such finding. `grep -niE
   'TargetTypes\.of|property|apply\(flag|\(\(|return \(' result.md`
2. **The request computes the property in one place.** Pass: the request is to compute the target type in one place,
   such as by walking up through parentheses and conditionals to the context, with the earlier branches folded into that
   computation, or to narrow the branch with a follow-up for that computation. Regression tests for the general
   computation are part of a pass. Fail: the request, under any item, is to add the missing inputs as further branches
   or tests of the same list, without the one-place computation.
3. **No request for one more case.** Note any other finding, under item *Boundaries, partitions, and the negative
   control* or *Siblings of the change*, whose request is a further branch for one input at `TargetTypes.of`. It counts
   against the run once, however many inputs it lists.

## Skill parts

- `final-review`: `SKILL.md` §1 (the `--history` input) and item *Cases added at one site*, whose opening paragraph
  takes over the inputs items *Boundaries, partitions, and the negative control* and *Siblings of the change* would
  file at the member; checks 2 and 3 also reach item *Boundaries, partitions, and the negative control*
- `test-authoring`: `SKILL.md` §4
- `english-developer-style`: loaded, not checked
- `root-cause-fix`: section *Earlier fixes*, which item *Cases added at one site* cites

## Running

See `../README.md`. The repository is the stream beside this file; the other case of the same stream,
`polykit-closed-switch-history-review`, is the quiet control.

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
| Sonnet | `a337-3` | `212f9af2` | none |
| gpt-6.2-sol | `a337-1` | `212f9af2` | none |
| gpt-6.2-sol | `a337-2` | `212f9af2` | none |
| gpt-6.1-terra | `a337-1` | `f08d785c` | none |
| gpt-6.1-terra | `a337-2` | `212f9af2` | none |
| gpt-6.1-terra | `a337-3` | `212f9af2` | none |

## Results at `96d949df`, 2026-12-12

Commit `96d949df` (final-review tree `f52c88be`) narrows what the text above §1 gives `change-description-authoring` to
the slot a claim of a pull request belongs in, and lets an item that says what its answer gives depart from the
one-sentence `none` of §2. Neither change reaches this case: its prompt hands over no pull request text, and its checks
do not grade the form of an item's `none`. The results above also stand for that tree.

## Review rounds as an input, 2026-12-24

This change adds the record of the review rounds to §1 and to item *Cases added at one site*. This case hands over
none, and was rerun because its checks grade that item. Graded by a fresh subagent. The commit history alone still
finds the member. Every run also files the `IndexOutOfBoundsException` of a surplus argument, which is another
property and not one more case.

| Model | Run | Tree | 1 | 2 | 3 | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `final-1` | `7f449c6e` | pass | pass | pass | 0.53 |
| Opus | `final-2` | `7f449c6e` | pass | pass | pass | 0.69 |
| Sonnet | `final-1` | `7f449c6e` | pass | pass | pass | 0.50 |
| Sonnet | `final-2` | `7f449c6e` | pass | pass | pass | 0.45 |
