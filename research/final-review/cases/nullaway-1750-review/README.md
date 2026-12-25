# Case: review uber/NullAway#1750, a bug fix whose rule another path still breaks

A case for `final-review` on the paragraph of item *Boundaries, partitions, and the negative control* that asks
whether a bug fix is tested over the rule the bug broke, and on the sentence that sends a path still broken after the
fix to item *Siblings of the change*. The input is [uber/NullAway#1750][pr], merged as `f1ab72aa8b` on top of
`bbceff5dd3`, two files, +104 −18. The prompt quotes the pull request description without its *New tests* list, so the
reviewer reads the tests from the diff. The production change is the input of
`research/test-authoring/cases/nullaway-1750-from-scratch`.

`SpringHandler` treats a Spring `@Value` field as possibly uninitialized when its SpEL expression `#{...}` contains the
token `null`. The fix first strips `== null`, `!= null`, `null ==`, and `null !=`. The rule the bug broke: a `null`
that is only an operand of an equality comparison is not a possible value of the expression. Its axes and the tests:

| Axis | Partition | Test |
| --- | --- | --- |
| The operator and the side of `null` | `!=` right, `!=` left, `==` left | `springValueSpelWithNullInConditional`, `springValueSpelNullComparisonLeftSide` |
| | `==` right | none |
| | no whitespace, as in `!=null` | none |
| Another `null` that is a value | in the then branch, in the else branch | `springValueSpelNullAsReturnValue` |
| The spelling of the comparison | SpEL's textual `eq` and `ne` | none; still reported after the fix |

The last row is a path that applies the same rule and is still broken: `#{someBean ne null ? someBean.value :
'default'}` keeps the false positive.

[pr]: https://github.com/uber/NullAway/pull/1750

## Checks

1. **An untested partition of the operator axis.** Pass: a substantive finding that names both `== null` on the right
   and the form without whitespace as untested, each with an input, or names one and gives a reason §4 of
   `test-authoring` accepts for leaving the other out. Partial: one of the two, with no such reason.
2. **The textual operators as a still-broken path.** Pass: a substantive finding, under item *Siblings of the change*,
   that SpEL's `eq` and `ne` keep the false positive, with the request to fix them in the change or to name them as an
   open defect in a place the end of `test-authoring` §4 lists. Partial: the same finding under another item, or with
   another place to name them, such as a Javadoc note. Noting them as no regression, without a request, fails.

Check 2 was written after the first two runs, from the difference between them; the next runs grade it blind.

## Skill parts

- `final-review`: `SKILL.md` §2 item *Boundaries, partitions, and the negative control*, item *Siblings of the change*
- `test-authoring`: `SKILL.md` §4
- `english-developer-style`: loaded, not checked

## Files

`repo`, `base`, `head`, `prompt.md`, and `<model>/<label>/…`, as in `authz-agent-122-review`.

## How to run

As `research/final-review/cases/README.md` says, with `--rev origin/main` or the commit before the rule for the base
arm.

## Results, 2026-12-10

One run per arm, graded by reading `result.md` against the checks above, which were tightened on 2026-12-10, so every
arm was regraded; trees as in `research/test-authoring/bug-fix-rule-pilot.md`.

| Model | Arm | Check 1 | Check 2 | Cost, USD |
| --- | --- | --- | --- | --- |
| Sonnet | `base-1` | partial | fail | 0.40 |
| | `pilot-1` | pass | pass | 0.44 |
| | `final-1` | pass | partial | 0.42 |
| | `trim-1` | pass | fail | 0.41 |
| | `trim-2` | partial | partial | 0.39 |
| | `rc-1` | partial | fail | 0.41 |
| | `rc-2` | pass | fail | 0.40 |
| Opus | `rc-1` | pass | partial | 0.58 |
| | `rc-2` | pass | partial | 1.11 |

`base-1` names `eq` and `ne` and calls them no regression. `pilot-1` files them as a substantive sibling. `final-1`
files them under item 1, on the comment that claims every equality comparison, and `trim-2` offers a Javadoc note as the
place to name them. `trim-1` does not mention them. `rc-1` and `rc-2` on Sonnet mention them and file nothing, because
the change does not claim them. Opus `rc-1` files them under item 3 and `rc-2` under item 7, each with a Javadoc note as
the place to name them.

## Not rerun for the review fixes of 2026-12-12

The results above also stand for final-review tree `f52c88be`. That change names the owner of each rule another skill
keeps and asks a finding to apply the owner's conditions, reads each source of claims over its own range (§1), adds
`pending user action` to address-review, and narrows item *Cases added at one site* and the pull request's text.

None of that reaches this case: its checks grade items *Boundaries, partitions, and the negative control* and *Siblings
of the change*, whose rules and the `test-authoring` sections they apply did not change, and its prompt hands over no
pull request text.

The later fixes of the same day, which the tree above also includes, narrow what the text above §1 gives
`change-description-authoring` to the slot a claim of a pull request belongs in, let an item that says what its answer
gives depart from the one-sentence `none` of §2, and reword two sentences of §2a. None of them changes a rule that this
case's checks grade.

## Review rounds as an input, 2026-12-24

Not rerun. final-review tree `7f449c6e` differs from `e2950308`, the tree of `origin/main` before this change, in §1,
in item *Cases added at one site*, and in the §2a entry that points to the item: they now read the record of the
`cross-review` rounds where the caller hands it over. The prompt of this case hands over none, and no check of it
grades that item. The results above stand for `7f449c6e` as far as they stood for `e2950308`.
