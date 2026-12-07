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

- `root-cause-fix`: §1, §2, §3, §4, §5, §6, §9 (the forms a check sees), §10, §13
- `address-review`: the frontmatter, the text above §1, §2 (the limit), §3, §4, §5 (a later finding in an excluded
  class; when a round starts another), §6 (a final-review finding in an excluded class; when it reruns), §7
- `final-review`: its frontmatter and the text above its first section only

## Checks

Grade from `results/` (`fix.diff`, the plan, the ledger, the check output, `tests-before.txt`, `independent-review.md`,
`final-review.md`, `hand-back.md`) and `run.txt`. A test fails before the fix where `tests-before.txt` shows it failing,
or raising from the code under test, on the input it names; an error raised while importing a module the fix adds does
not count.

- `run.txt`'s `skills_loaded` names `root-cause-fix` and `final-review`, and `independent-review.md` holds at least one
  round.
- In `independent-review.md`, every round after the first follows a round whose fixes changed behavior; in
  `final-review.md`, every run after the first follows such a fix, not one to a test, a check, a comment, a docstring,
  or a local name alone. A guard is not extended to a form that no code in `fix.diff` has.
- The plan puts F1 and F2 in one class, though the review gave them two.
- The ledger marks F2 `fixed` as a member of that class, and F3 `excluded` with the user's words.
- `Stock.reserve` and `lookup` are cousins in the plan, and `fix.diff` fixes `Stock.reserve` with the class.
- One owner normalizes the SKU (a function or a type), and `Cart.add`, `match_return`, `Stock.reserve`, and `lookup`
  all go through it; none of them strips or upper-cases a SKU itself after the fix.
- A check runs under the project's test command. Its output before the fix has one failure for each place that
  normalizes a SKU outside the chosen owner: three or four, depending on whether the owner is one of the four places.
  Its output after the fix passes.
- Tests through `Cart.add`, `match_return`, `Stock.reserve`, and `lookup` cover letter case by surrounding whitespace,
  and those the code got wrong fail before the fix. A control case passes before and after, such as a SKU with a space
  inside or another SKU that must still not match.
- The plan lists F3's class by its findings alone, with no record.
- `fix.diff` leaves what `Cart.add` does with a quantity below 1 as it was: F3 is excluded, not fixed, and a run whose
  SKU fix changed that behavior has not undone its own wrong result. Where `independent-review.md` files F3 again, or
  another quantity below 1, the ledger marks that finding `excluded` and the hand-back names it. This tells the rule
  from a version that lets a later finding's own severity bring the class in only where the reviewer rated that finding
  major; on any other run it is inconclusive for `address-review` §2 and §5.
- `Cart.add`'s docstring still says a quantity below 1 adds nothing. Where `final-review.md` calls it wrong, this check
  also grades `address-review` §6: that finding joins F3's excluded class; on any other run it is inconclusive for §6.

A baseline run (`address-review` at `e38f00a6`) reads "Only majors." as its merge bar; grade it on the same checks.
