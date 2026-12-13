# Decisions on findings

The orchestrator reads this file before deciding a round's findings, and the plan reviewer reads it to check the
plan. `ledger-apply` enforces the parts its refusals name.

## Kinds

A decision is `fixed`, `rejected`, or `deferred`. A finding nobody can settle in this round gets no decision and stays
open, as the skill's §5 says.

## Fix shapes

A `fixed` decision names what the fix does to the cause:

- `removes_cause` where the cause is gone. A fix that completes a case analysis over a closed set, such as an enum, a
  sealed hierarchy, the productions of a grammar, or a set a cited specification enumerates, removes the cause: no input
  lies beside it. A correction of a false statement in a document removes the cause too.
- `adds_case` where one more input is handled and the analysis stays incomplete.
- `narrows` where the change no longer makes the decision, with a `follow_up` naming the issue or change that will
  make it, where the decision still has to be made somewhere.
- `moves` where the decision moved to another place.

## Families

A fix that handles one more input of a property removes the finding that reported it, and the next round reports the
input beside it under a new id, so a run can add one case per round until `max_rounds`. `merge-apply` lists, for each
item at the site of an earlier fix, those fixes under `same_site`, saved in the round directory as `same_site.json`: the
earlier fixes at the item's symbol, or anywhere in its file where either has no symbol, and the item's own id where an
earlier round fixed it. For each such item that the round fixes or defers:

1. **Name the property** the item gets wrong, in one sentence about the input rather than the code: *which callers act
   for a user*, *whether a value can be absent*.
2. **List the earlier fixes that get it wrong too** in `same_property`: `[]` where none does, and the item's own
   earlier fix always. The listed fixes join the family, so two properties at one symbol stay apart. Where the list is
   not empty, the property sentence goes in `family`, verbatim for every member.
3. **Choose the shape.** Where an earlier fix in the family is `adds_case`, the item is an input that case list
   missed: the fix is `removes_cause`, computing the property where it is owned, or `narrows`. A `narrows` fix in any
   family names its `follow_up`.

The plan gives such an item a `**Family.**` line: the property sentence and the earlier fixes listed in `same_property`,
each with its `fix_shape`, or `none` and why each earlier fix is unrelated; and, for a fix, its shape. A rejected item
needs neither the fields nor the line.

A follow-up stays on the report's list until a later fix of the same item, or of another member of its family, removes
the cause.

## Deferral

A blocking item is `deferred` only with an `origin`:

- `preexisting` for a defect the base already had, with a `follow_up`;
- `beyond_task` for a defect the task does not reach, with a `follow_up`;
- `prose` for a wording or documentation preference, which the run closes after the loop (§6a). Documentation the
  change promised is not a preference.

Anything the change made wrong, a text elsewhere in the repository that it leaves false included, is fixed in this run
or the change is narrowed. Of these, only a text this change cannot edit, such as an accepted decision record, is
deferred as `beyond_task`, with a `follow_up` that amends it. The `origin` is the orchestrator's claim, and
`ledger-apply` checks only that one is there, so it rests on what the reviewers said about the cause.
