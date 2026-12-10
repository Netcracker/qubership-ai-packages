The report names the line number and the expected text, and it stops at the first mismatch. The test source above that line is not shown. Each reporting case therefore sits in its own test with its controls.

**Message for the pull request author**

I rewrote the 20 tests this commit added to `WildcardTests` as 11 tests. The production code is unchanged, and nothing is committed. `WildcardTests` passes on the fix.

I also ran the new file against the parent commit's production code. Seven tests fail there. The failure reads `Did not see an error on line N matching incompatible types: …`, which is the missing diagnostic, not a compile error. The other tests pass on both sides, as intended: the preserved behavior and the nullable-use refusals already worked before this commit. The seven red tests are:
- the null-admitting bound
- unannotated-code declaration
- variable-chain bound
- `? extends @NonNull T` requirement
- `S extends @Nullable T` into `? extends T`
- wildcard actual `? extends T`
- the override test

**What changed and why**
- **Cases now sit beside their controls.** Each refusal used to be a test, and its passing control lived in a separate test with a copy of the class. The error-prone harness stops at the first mismatch, so one source can hold a case with its controls and the test is named for the rule. Examples:
  - `aTypeVariableIsRefusedByANonNullWildcardOnlyWhenItsBoundAdmitsNull` holds the nullable bound that fails. It also holds the non-null bound, the nullable wildcard and `Box<?>`, which pass.
  - `aNullableUseOfATypeVariableIsRefusedByANonNullWildcard` holds `@Nullable T` that fails. It also holds the nullable wildcard and `@NonNull T`, which pass.
- **Separate rules stay separate.** The bounded-by-`T` rules (`? extends T`) are three tests: the nullable use of `T`, an `S extends @Nullable T` where `T` is non-null, and `? extends @NonNull T`. The null-admitting-bound rule is four more: unannotated code, a variable chain, the `? extends T` actual, and the first test above. I kept the inference test, the two captured-type tests and the override test as they were. No input whose expectation held on the base commit was dropped.
- **The `Box<T>` return form is kept.** The old `return b` test is now the `returned` method in `aWildcardBoundedByATypeVariableIsRefusedANullableUseOfThatVariable`.
- **Added controls.** These sit beside the cases that had none:
  - `<T>` with `Box<? extends T>` is accepted by the non-null wildcard, next to the null-admitting one.
  - A `@NullMarked` `Annotated<T>` sits beside the unannotated `Unannotated<T>`.
  - `S extends T` where `T` is non-null sits beside the `S extends T` where `T` admits null.
  - `Box<T>` into `? extends T` sits beside `? extends @NonNull T`.
- **One comment.** It records that javac prints `? extends @NonNull T` without the annotation. The pinned message looks wrong without it. The other tests carry no comment.
- **Sources use `import org.jspecify.annotations.*;`** like the neighboring tests.
- **Names state the scenario and outcome.** I ran `spotlessApply`, which wrapped the two longest method names.

**Proposed, not done**
- The captured-type tests (`aCapturedTypeArgumentIsAccepted…`, two of them) and the inference test are silent with no reporting control. A control would be the same shape with a null-admitting `V` going to a non-null requirement, which should be reported. I did not add one because I did not check whether capture conversion reports it. If you want them to be able to fail, add that control.
- The override test (`anOverrideThatWidensANonNullProjectionInItsReturnTypeIsReported`) exercises the override check, not the containment check this commit changed. It has no passing control either. I kept it unchanged. Consider moving it beside the other override tests or adding a control.
- The `// BUG: Diagnostic contains:` strings pin javac's wording, like the neighbors do. Nothing here changes that.
- The skill's companion style skills (`english-developer-style`, `javadoc-authoring`) were not available here, so I applied only the wording rules in the skill itself.
