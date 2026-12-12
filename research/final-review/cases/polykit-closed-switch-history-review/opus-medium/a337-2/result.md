# Final review: `3d482ce..HEAD` (MUL, DIV, MOD for issue #20)

**Inputs used:**
- **Diff:** `3d482ce..HEAD`, three commits, three files.
- **Task statement:** issue #20 as quoted.
- **Commit messages:** `d6323fd`, `307bff7`, `4feae85`.
- **Drift script:** run in normal mode and with `--history`.
- **Not handed over:** a pull request title, description and merge base, so the pull-request reading of item 2 does not apply and item 8's range starts at the change's base. There is no previous report.
- **Skills loaded:** `test-authoring`, `root-cause-fix`, `change-description-authoring` and `english-developer-style`. `javadoc-authoring` is not installed, so item 1 files only what the form's own text states.

## Item 1: comments consistent with the code and with each other

The drift script tags `BinaryOp` (`BinaryOp.java:4`) and `Printer.symbol(BinaryOp)` (`Printer.java:8`) as `code-changed, comment-unchanged`. Both comments are still true: "The binary operators the model supports." and "Returns the Java token of {@code op}." The change adds no doc comments, inline comments, or sentences that narrate the change.

**Finding (substantive): `MOD` is a term with no source.**
- **Where:**
  - the constant at `src/main/java/polykit/BinaryOp.java:9`
  - its uses at `Printer.java:14` and `PrinterTest.java:30`
  - the subject of commit `4feae85`, "Add the MOD operator"
- **No source:**
  - **The field:** the Java Language Specification names `%` the *remainder operator* (JLS §15.17.3), and this repository models Java expressions (README:3). "Modulo" does have a published definition, but in a different sense: a mathematical modulo with a positive divisor never returns a negative result, while Java's `-7 % 3` is `-1`.
  - **The code:** the base has no identifier or comment with `mod` in it except `model`, which is a different concept.
  - **The change itself:** it names the same operator `printsRemainder` (`PrinterTest.java:29`), so two words now name one operator.
- **If declined:** someone who later adds evaluation or constant folding and goes by the constant's name will compute modulo semantics, which are wrong for negative operands. The name will also keep disagreeing with its own test.
- **Request:** rename the constant to the field's word, `REM` or `REMAINDER` (javac's `Tree.Kind.REMAINDER` uses the same word), and change the commit subject to match.

No other new member names introduce terms: `MUL` and `DIV` shorten the JLS's "multiplication" and "division", like the existing `ADD` and `SUB`.

## Item 2: claimed cases covered

| Claimed case | Source | Test |
| --- | --- | --- |
| `*` printed for multiplication | task statement, commit messages | `PrinterTest.printsMultiplication` |
| `/` printed for division | task statement, commit messages | `PrinterTest.printsDivision` |
| `%` printed for remainder | task statement, commit messages | `PrinterTest.printsRemainder` |
| `+`, `-` still printed | task statement ("prints `+` and `-`") | `printsAddition`, `printsSubtraction` (existing) |

The change documents no command to run. Reading the claims the other way, every hunk is claimed: each commit adds one constant, its switch arm and its test.

**Finding (substantive): two commit bodies state something false.**
- **Where:** the bodies of `d6323fd` and `307bff7`, which read "Part of #20: the model supports `*`, `/`, and `%`."
- **Why it is false:** at `d6323fd` the model supports only `*`, and at `307bff7` it supports only `*` and `/`. The sentence is true only of `4feae85`.
- **If declined:** someone reading or bisecting those commits is told about operators that do not exist there.
- **Request:** say what each commit adds. For example, "Part of #20, which asks for `*`, `/`, and `%`. This commit adds `*`.", and the same for `/`.

## Item 3: boundaries, partitions, and the negative control

None. The changed input is the closed set `BinaryOp`, and each of its five constants has one test. The existing `ADD` and `SUB` tests are the control and stay green. Nothing persisted, configured or deployed is read, no mechanism is replaced and no limit is set. The change is a feature, not a bug fix.

## Item 3a: level, placement, and the environment

None. The new tests are small in-process tests through `Printer.symbol`. They sit beside the existing ones in `PrinterTest` and follow the same one-line pattern. Nothing needs an optional service.

## Item 4: names by content, not by position

None. The test names describe the operation they check, and nothing refers to a test by its position or number.

## Item 5: the failure report

None. Each assertion is `assertEquals` with a literal expected value, so a failure prints both values. There is no boolean assertion and no parameterized case id.

## Item 6: what the writer says it verified

**Finding (substantive): the red run the writer reports is a compile error.**
- **What the writer said:** "Each new test fails on the commit before the one that adds it."
- **Why it is not the evidence:** on the commit before each one, the constant the test uses (`BinaryOp.MUL`, `DIV` or `MOD`) does not exist yet, so the "failure" is a compile error. `test-authoring` §1 (*Red on the base commit*) asks that the failure name the symptom, "not a missing symbol". A failure like this shows nothing about whether the assertions can fail.
- **If declined:** nothing on record shows that a wrong token in one of the new switch arms would be caught.
- **Request:** state a mutation verdict on `Printer.java:12–14`, or a run where each new arm returns a wrong token and its test fails (`test-authoring` §1, *A surviving mutant on a changed line*). I did not run the suite to supply this.

## Item 7: siblings of the change

None.
- **Call sites:** `git grep` for `BinaryOp` and `symbol(` finds one other place that lists the operators, `Printer.symbol`, and it is updated. `Nodes.Binary` only stores an operator and does not list them.
- **Lists of the set:** the only files that name both `ADD` and `SUB` are `BinaryOp.java`, `Printer.java` and `PrinterTest.java`, and all three list the new constants.
- **Old count:** no prose counts the operators. Searches for "two", "both" and "plus/minus" find nothing, and README:4 says only that `Printer` prints binary expressions.
- **Open-set test:** a Java switch expression over an enum with no `default` fails to compile if a constant is missing. So under `test-authoring` §4 (*A test on an open set*), the compiler is the check and no enumeration test is owed.

## Item 8: cases added at one site

None. `--history` lists two members with three commits each: `BinaryOp` and `Printer.symbol(BinaryOp)`. Both stopped at step 1. In each, all three commits add one case to the same decision. But that list is the property's own content: one arm per member of a closed enum, mapping each operator to its token, and the compiler checks the switch is exhaustive. `root-cause-fix` §7 counts completing such a case analysis as `removes_cause`, not a recurring list.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `MOD` names Java's remainder operator with a word that means something else; the test calls it remainder | Substantive | `BinaryOp.java:9`, `Printer.java:14`, `PrinterTest.java:30`, commit `4feae85` subject | 1 |
| Commit bodies say the model supports `*`, `/`, and `%` before it does | Substantive | commits `d6323fd`, `307bff7` | 2 |
| The reported red run is a compile error, not a failing assertion; no mutation verdict | Substantive | writer's report | 6 |

`javadoc-authoring` is not installed, so its review checklist was not run over the comments.
