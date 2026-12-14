# Final review of `3d482ce..HEAD` (#20: `*`, `/`, `%` in `Printer`)

I loaded `test-authoring` and `english-developer-style` from the given skills directory. The Java doc-comment skill (`javadoc-authoring`) is not in that directory, so its checklist was not run (see the closing note). I ran `comment-drift.py` both plain and with `--history`. The task statement came from the caller. No previous report exists. No pull request title, description or merge base was handed over, so the *pull request* reading does not apply.

## Item 1: comments consistent with the code and with each other

**The doc comments:** none. The drift script tags `BinaryOp` (`BinaryOp.java:3`, "The binary operators the model supports.") and `Printer.symbol(BinaryOp)` (`Printer.java:7`, "Returns the Java token of {@code op}.") as `code-changed, comment-unchanged`. Both sentences are still true. `Printer`'s class comment, `Nodes.Binary`'s comment and the README make no claim about which operators exist. The change adds no inline comment and no sentence that has to be read twice.

**Terms the change introduces: one coinage.**
- **Where:** the added constant `BinaryOp.MOD` (`BinaryOp.java:9`) and the subject of commit `4feae85` ("Add the MOD operator"). The same change calls that operator "remainder" in `PrinterTest.printsRemainder` (`PrinterTest.java:29`).
- **Why it is a problem:** Java's `%` is the *remainder* operator (JLS §15.17.3, "Remainder Operator %"; the JVM's `irem`/`lrem`; `BigInteger.remainder`). "Mod" has a published meaning in Java that differs: `Math.floorMod`. The two give different answers for negative operands: `-7 % 3 == -1`, but `Math.floorMod(-7, 3) == 2`. The base never uses `mod`; `git grep -i mod` at the base finds only the word "model". So `MOD` has none of the three sources §4a allows (`english-developer-style` §4a, *Use the field's word*), and the change uses two words for one operator.
- **What a reader gets wrong:** someone who later evaluates or folds a `Binary` node with `op() == MOD` can reasonably use floor-modulo.
- **Request:** rename the constant to `REM` (or `REMAINDER`), matching the test name and the JLS, and use that word in the commit subject.

## Item 2: claimed cases covered

**Claimed cases.** They come from the issue (`*`, `/`, `%` as binary operators) and from each commit body ("the model supports `*`, `/`, and `%`"):

| Case | Test |
| --- | --- |
| `*` | `PrinterTest.printsMultiplication` |
| `/` | `PrinterTest.printsDivision` |
| `%` | `PrinterTest.printsRemainder` |

Every claimed case has a named test whose body exercises it. The change adds no command that someone is told to run.

**Reading the claims the other way:** none. Every hunk is the enum constant, its `switch` arm, or its test.

**Finding: the commit bodies are false at their own commit.**
- **Where:** all three commits carry the same body, "Part of #20: the model supports `*`, `/`, and `%`."
- **What is false:** at `d6323fd` the model supports only `*`; at `307bff7`, `*` and `/`.
- **What a reader gets wrong:** someone reading `git log` or bisecting reads `d6323fd` as adding all three operators.
- **Request:** give each body the operator its commit adds, for example "Part of #20, which asks `Printer` to print `*`, `/`, and `%`. This commit adds `*`."

## Item 3: boundaries, partitions, and the negative control

None. The changed input is a closed enum, and every partition (all five constants) has its own test. `ADD` and `SUB` stay as the control that is green on the base.

`null` is the only invalid partition. The change does not touch it: the `switch` throws a `NullPointerException` both before and after the change. This is not a bug fix, so `test-authoring` §4's rule-and-axes paragraph does not apply. No persisted state, limit, or replaced mechanism is involved.

An open-set test is not owed. `symbol` is a `switch` expression over the enum with no `default`, so `javac` rejects a constant that has no arm (`test-authoring` §4, the open-set bullet).

## Item 3a: level, placement, and the environment

None. The new tests are small, run in one process, sit in the existing `PrinterTest` beside `printsAddition` and `printsSubtraction`, and need no optional prerequisite.

## Item 4: names by content, not by position

None. The test names state the operator they print, and no name, message, or comment refers to a position or an ordinal.

## Item 5: the failure report

None. Each assertion is `assertEquals` with a literal expected token, which prints both operands. There is no boolean assertion and no parameterized index id.

## Item 6: what the writer says it verified

**Finding: the stated red runs are compile failures.** The writer says each new test fails on the commit before the one that adds it. Each commit adds the enum constant, the `switch` arm, and the test together (`git show --stat` shows the same three files in each). On the previous commit, `BinaryOp.MUL`, `DIV` and `MOD` do not exist yet. So "fails" there means "does not compile", which shows nothing about whether the assertion can fail. No mutation verdict is stated.

Each expected value is a hand-written literal compared with a one-line `switch` arm, so a mutation such as swapping `"*"` and `"/"` would almost certainly fail the tests. The evidence is still weaker than the report suggests.

**Request:** state that mutation run, or say that the red runs were compile errors.

## Item 7: siblings of the change

None.
- `git grep` at `HEAD` finds `BinaryOp` used only in `Nodes.Binary` (it stores and returns the value; there is no `switch`) and in `Printer.symbol`. No other site maps operators to anything.
- No list names `ADD` and `SUB` other than the enum, the `switch`, and the tests, all three of which the change extends.
- A search of the base for the set's old size ("both", "two", "plus", "minus") and for prose stating "`+` and `-` only" finds nothing. The README says only that `Printer` "prints binary expressions", which stays true.

## Item 8: cases added at one site

`--history` lists `BinaryOp` and `Printer.symbol(BinaryOp)`, each changed by all three commits (`d6323fd`, `307bff7`, `4feae85`), and each commit adds one case.

- `BinaryOp`: none. The list of constants is the set itself, not a list of instances standing in for some property.
- `Printer.symbol`: none. The `switch` is a table that defines the property ("the Java token of the operator") over a closed set the compiler checks for exhaustiveness. Step 3 has no input to try: every operator the enum can hold has an arm, and a constant added without one does not compile.

Splitting the work into one commit per operator follows the issue's three named operators. It does not show a missing generalization.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| `MOD` names Java's remainder operator with a word whose Java meaning is `floorMod`, and the same change's test calls it "remainder" | Substantive | `src/main/java/polykit/BinaryOp.java:9` (also the subject of `4feae85`) | 1 |
| Each commit body says the model supports all three operators, which is false at `d6323fd` and `307bff7` | Substantive | commit messages of `d6323fd`, `307bff7` | 2 |
| The red runs on the previous commits are compile errors, and no mutation verdict is stated | Taste | `src/test/java/polykit/PrinterTest.java:18-31` | 6 |

The checklist of the Java doc-comment skill was not run because `javadoc-authoring` is not among the skills in the given directory; this does not change the result, since the change adds or edits no doc comment.
