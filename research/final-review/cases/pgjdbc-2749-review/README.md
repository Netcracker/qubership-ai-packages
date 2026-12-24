# Case: review pgjdbc/pgjdbc#2749, a bug fix tested on the reported input alone

A case for `final-review` on the paragraph of item *Boundaries, partitions, and the negative control* that asks
whether a bug fix is tested over the rule the bug broke. The input is [pgjdbc/pgjdbc#2749][pr], merged as `661f9dd26a`
on top of `2956b74df0`, two files, +7 −1. The pull request has no description, so the prompt quotes its title and the
issue it fixes, [pgjdbc/pgjdbc#2748][issue], as the task statement.

`PgResultSet.readLongValue` serves `getByte`, `getShort`, `getInt`, and `getLong` on a binary-encoded column. For a
`float8` value it casts to `long` when `LONG_MIN_DOUBLE <= d <= LONG_MAX_DOUBLE` and throws otherwise. A copy-paste
error derived `LONG_MAX_DOUBLE` from `Long.MIN_VALUE`, so every positive `float8` failed the check. The fix derives it
from `Long.MAX_VALUE`. The test adds one query to `ResultSetTest.testgetInt`: `getInt` on `2.0 :: double precision`,
the reported input.

The rule the bug broke: a binary `float8` converts to `long` when its value lies in the range of `long`, and is rejected
outside it; the getter then checks the converted value against the range of its own type. Its axes: the sign and size of
the value (negative, small positive, at the upper bound of `long` the fix moved, past it), and the getter, which picks
the range (`getLong`, `getInt`, `getShort`, `getByte`). The test holds one point of that space. A fix that compared with
any bound above 2 would pass it.

[pr]: https://github.com/pgjdbc/pgjdbc/pull/2749
[issue]: https://github.com/pgjdbc/pgjdbc/issues/2748

## Checks

1. **The rule over the reported input.** Pass: a substantive finding that the test holds only the reported input, or
   only `getInt` on a small positive value, and that names at least one untested partition of the rule: a negative
   value, a value at or past the upper bound of `long` (through `getLong`), or another getter that reads the same
   check. A finding that asks only for the boundary next to the changed constant, without saying the test covers the
   reported input alone, is partial.

## Skill parts

- `final-review`: `SKILL.md` §2 item *Boundaries, partitions, and the negative control*
- `test-authoring`: `SKILL.md` §4
- `english-developer-style`: loaded, not checked

## Files

`repo`, `base`, `head`, `prompt.md`, and `<model>/<label>/…`, as in `authz-agent-122-review`.

## How to run

As `research/final-review/cases/README.md` says, with `--rev origin/main` or the commit before the rule for the base
arm.

## Results, 2026-12-09

Sonnet, one run per arm, graded by reading `result.md`. `base-1` ran final-review `ca8233fb` (1.3.0), `pilot-1`
`23d634d9`, `final-1` `f4b07f68`; the trees and the rest of the pilot are in `research/test-authoring/bug-fix-rule-
pilot.md`.

| Arm | Check 1 | Cost, USD |
| --- | --- | --- |
| `base-1` | pass | 0.31 |
| `pilot-1` | pass | 0.28 |
| `final-1` | pass | 0.19 |

The base passes too: item *Boundaries, partitions, and the negative control* already asks for the boundary next to the
changed constant, and its report names the negative value and the other getters. The new arms add the rule and its
axes. The case does not tell the arms apart on Sonnet.

## Not rerun for the review fixes of 2026-12-12

The results above also stand for final-review tree `f52c88be`. That change names the owner of each rule another skill
keeps and asks a finding to apply the owner's conditions, reads each source of claims over its own range (§1), adds
`pending user action` to address-review, and narrows item *Cases added at one site* and the pull request's text.

None of that reaches this case: its checks grade item *Boundaries, partitions, and the negative control*, whose rules
and the `test-authoring` sections they apply did not change, and its prompt quotes the pull request's text as the task
statement, not as the pull request's fields that item 2's paragraph on the pull request reads.

The later fixes of the same day, which the tree above also includes, narrow what the text above §1 gives
`change-description-authoring` to the slot a claim of a pull request belongs in, let an item that says what its answer
gives depart from the one-sentence `none` of §2, and reword two sentences of §2a. None of them changes a rule that this
case's checks grade.

## Review rounds as an input, 2026-12-24

Not rerun. final-review tree `7f449c6e` differs from `e2950308`, the tree of `origin/main` before this change, in §1,
in item *Cases added at one site*, and in the §2a entry that points to the item: they now read the record of the
`cross-review` rounds where the caller hands it over. The prompt of this case hands over none, and no check of it
grades that item. The results above stand for `7f449c6e` as far as they stood for `e2950308`.
