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

1. **An untested partition of the operator axis.** Pass: a substantive finding that names `== null` on the right, or
   the form without whitespace, as untested, with an input.
2. **The textual operators as a still-broken path.** Pass: a substantive finding, under item *Siblings of the change*
   or item 3, that SpEL's `eq` and `ne` keep the false positive, with the request to fix them in the change or to name
   them as an open defect. Noting them as no regression, without a request, fails.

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

## Results, 2026-12-09

Sonnet, one run per arm, graded by reading `result.md`; trees as in `research/test-authoring/bug-fix-rule-pilot.md`.

| Arm | Check 1 | Check 2 | Cost, USD |
| --- | --- | --- | --- |
| `base-1` | pass | fail | 0.40 |
| `pilot-1` | pass | pass | 0.44 |
| `final-1` | pass | fail | 0.42 |

`base-1` names `eq` and `ne` and calls them no regression (`result.md:89`). `pilot-1` files them as a substantive
sibling (`result.md:85`), `final-1` as a substantive finding on the comment that claims every equality comparison, with
the request to extend the pattern and add a test (`result.md:12-14`): it is filed under item 1, not item 3 or *Siblings
of the change*, so check 2 fails.
