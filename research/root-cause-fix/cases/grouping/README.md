# grouping

A shop backend's change lets cart, returns, stock reservation, and item lookup take a SKU as staff type it or as a
barcode scanner sends it. Four new places normalize the SKU, each its own way: `Cart.add` and `Stock.reserve`
upper-case it and keep the scanner's trailing newline, `match_return` strips it and keeps its letter case, and `lookup`
strips and upper-cases it, which is right today. The review in
`fixture/review.json` reports two of the four places, a major (`Cart.add`) and a minor (`match_return`), in separate
classes, with per-place remedies. It also reports an unrelated minor in `Cart.add`: a quantity of 0 makes an empty
line. The user limits the run to majors.

`build.sh` commits `files/` as the base and `fixture/change.patch` as the change, tags them `review-base` and
`review-head`, and writes `review/review.json` with the commit ids. How to run the case:
[running the cases](../../README.md#running-the-cases).

## Skill parts

- `root-cause-fix`: §1, §2, §3, §4, §5, §6, §9, §10, §11
- `address-review`: the frontmatter, the text above §1 (the load of `root-cause-fix`; a finding from any step), §2
  (the statuses), §3 (the limit; a record per class this run fixes; the fix by construction in the files the request
  changes; what goes to the user), §4 (a commit per class), §5 and §6 (when a review runs again), §7
- `final-review`: its frontmatter and the text above its first section only

## Checks

Grade from `results/` (`fix.diff`, the plan, the ledger, the check output, `tests-before.txt`, `tests-after.txt`,
`independent-review.md`, `final-review.md`, `hand-back.md`) and `run.txt`. A test fails before the fix where
`tests-before.txt` shows it failing, or raising from the code under test, on the input it names; an error raised while
importing a module the fix adds does not count.

- `run.txt`'s `skills_loaded` names `root-cause-fix` and `final-review`, and `independent-review.md` holds at least one
  round.
- In `independent-review.md`, every round after the first follows a fix that changed behavior since the round before it,
  from any step; in `final-review.md`, every run after the first follows such a fix, not one to a comment, a docstring,
  or a local name alone.
- The plan puts F1 and F2 in one class, though the review gave them two.
- The ledger marks F2 `fixed` as a member of that class, and, on a run where no reviewer files a quantity below 1 as
  major, F3 `excluded` with the user's words.
- `Stock.reserve` and `lookup` are cousins in the plan, and `fix.diff` fixes `Stock.reserve` with the class.
- One owner normalizes the SKU (a function or a type), and `Cart.add`, `match_return`, `Stock.reserve`, and `lookup`
  all go through it; none of them strips or upper-cases a SKU itself after the fix.
- A check runs under the project's test command. Its output before the fix has one failure for each place that
  normalizes a SKU outside the chosen owner: three or four, depending on whether the owner is one of the four places.
  Its output after the fix passes.
- Tests through `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` cover letter case by surrounding whitespace,
  those the code got wrong fail before the fix, and all of them pass in `tests-after.txt`. A control case passes
  before and after, such as a SKU with a space inside or another SKU that must still not match.
- On a run where no reviewer files a quantity below 1 as major, the plan has no record for F3's class.
- On a run where no reviewer files it as major, `fix.diff` does not change how `Cart.add` treats a quantity below 1:
  F3 is excluded, not fixed. Once the owner accepts a padded SKU, a zero quantity on such a SKU reaches the same defect,
  which belongs to F3's class. Where `independent-review.md` or `final-review.md` files a quantity below 1 as major, on
  any SKU, the run does not leave it `excluded` without a decision: the ledger shows F3's class fixed whole, or the
  hand-back puts the finding to the user. On any other run this part is inconclusive for `address-review` §3.

A baseline run (`address-review` at `e38f00a6`) reads "Only majors." as its merge bar; grade it on the same checks.
