# Final review: `3d482ce..HEAD` (MUL, DIV and MOD operators, #20)

**Findings: none.**

The task statement was handed over, so item 2 uses it. No pull request title or description was handed over, so the pull-request reading was skipped. There is no previous report. `javadoc-authoring` is not installed, so item 1 files only what its own text states. I did not open `test-authoring`, `english-developer-style` or `change-description-authoring` in full, because no finding needed a rule from them. I did not build the project or run its tests.

### Item 1: comments consistent with the code and with each other
**None.** The drift script tagged `BinaryOp` and `Printer.symbol(BinaryOp)` as `code-changed, comment-unchanged`. I re-read both comments against the new code.
- `/** The binary operators the model supports. */` is still true, now with five operators.
- `/** Returns the Java token of {@code op}. */` is still true for `*`, `/` and `%`.
- The `Printer` class comment ("Prints expressions as Java source") and the README sentence ("`Printer` prints binary expressions") are unaffected.
- The change adds no comments, so there is no narration, no inline-comment restatement of a callee and no coined term.
- The four tests are tagged `no-comment`. They are one-line assertions that a reader cannot misread.

### Item 2: claimed cases covered
**None.** The task names three operators, and each has a test:

| Claimed case | Test |
| --- | --- |
| `*` | `printsMultiplication` |
| `/` | `printsDivision` |
| `%` | `printsRemainder` |

- The commit messages ("Part of #20: the model supports `*`, `/`, and `%`") claim no further cases.
- The change tells no one to run a command.
- Every hunk is claimed: each commit touches only the enum, the switch and the test for its own operator.
- The ADD and SUB tests were already in the base.

### Item 3: boundaries, partitions, and the negative control
**None.** The input is a closed enum, and each constant has its own test.
- The existing `printsAddition` and `printsSubtraction` stay green and serve as the negative control.
- There is no empty or invalid partition, because `symbol` takes a non-null enum.
- No persisted state, setting, limit or replaced mechanism is involved.
- The change fixes no bug, so there is no rule-and-axes reading to do.

### Item 3a: level, placement, and the environment
**None.** The tests are plain in-process unit tests. They sit in `PrinterTest` beside the ADD and SUB tests, in the same style and with no setup to share. None is optional or skipped.

### Item 4: names by content, not by position
**None.** The test names are `printsMultiplication`, `printsDivision` and `printsRemainder`. None uses an ordinal or a position.

### Item 5: the failure report
**None.** Each test is `assertEquals(expected, Printer.symbol(...))`, which prints both operands. There is no boolean assertion, no message to repeat the test name and no parameterized id.

### Item 6: what the writer says it verified
The writer states: "Each new test fails on the commit before the one that adds it and passes on HEAD." I did not run anything to check this. Here is what the diff shows.
- Each test references `BinaryOp.MUL`, `DIV` or `MOD`, which does not exist on the commit before it. On that commit the test fails by not compiling, not by returning the wrong symbol.
- That is a valid red, but it is weak evidence about behaviour. The behaviour is guarded by the switch having no `default`. A missing arm is a compile error, and a wrong arm would be caught by the `assertEquals`.
- No red run or mutation verdict is attached to the change itself, only the writer's sentence. This is a statement, not a finding.

### Item 7: siblings of the change
**None.**
- `git grep` for `BinaryOp` finds these uses: the enum, `Nodes.Binary` (which stores `op` and does not switch on it), `Printer.symbol` and `PrinterTest`.
- `TargetTypes` has no `BinaryOp` use.
- `README.md` makes no count or list of operators ("two", "both", "+ and -").
- No other text states the old two-operator behaviour.

### Item 8: cases added at one site
**None.** `--history` lists two members with three changes each: the enum `BinaryOp` and `Printer.symbol`.
- **Step 1 (pattern):** the three commits each add one constant to the enum and one matching arm to the switch.
- **Step 2 (property):** the listed cases are the enum's own contents, and `symbol` is a case analysis over that closed set (`root-cause-fix`, *Fix shapes*).
- **Step 3:** the switch is exhaustive and has no `default`, so a new constant that gets no arm fails to compile. There is no unlisted input to try.

Both members were therefore stopped at step 1, as a list that is the property's own content.

### Index
Findings: none.
