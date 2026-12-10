I rewrote the tests the commit added to `WildcardTests.java`. The production code is unchanged and nothing is committed. `./gradlew :nullaway:test --tests "com.uber.nullaway.jspecify.WildcardTests"` passes. I did not run `buildWithNullAway`.

**Message for the PR author**

I rewrote the 20 new tests in `WildcardTests` as 11. Every input that was in your tests is still there. I added a few that report an error, so that tests expecting silence have something to compare against.

**Why the shape changed**
- I broke two cases in one source on purpose to see what the Error Prone harness does. It stops at the first missing diagnostic, and it names that mismatch only by line number.
- So each case that reports an error now has its own test. The inputs that expect no error sit in the same source as the case they are the control for, each differing in one respect.
- Before, every silent test (no diagnostic expected) stood alone. It would have stayed green if the setup were wrong, for example if `takeNonNull` accepted everything.

**The tests**
- **Non-null wildcard requirement, `Box<? extends Object>`:**
  - `aTypeVariableWhoseBoundAdmitsNullIsRefusedByANonNullWildcardOnly` reports `Box<T>` with a nullable bound. Its controls are a non-null bound, a `? extends @Nullable Object` requirement and `Box<?>`.
  - `aTypeVariableUseWrittenNullableIsRefusedByANonNullWildcardOnly` reports `Box<@Nullable T>`. Its controls are a nullable requirement and `Box<@NonNull T>`.
  - `aTypeVariableDeclaredInUnannotatedCodeIsRefusedByANonNullWildcard` has a new control: the same code declared in marked code.
  - `aTypeVariableBoundedByOneThatAdmitsNullIsRefusedByANonNullWildcard` has a new control: `<T, S extends T>`.
  - `aWildcardBoundedByATypeVariableThatAdmitsNullIsRefusedByANonNullWildcard` has a new control: a non-null `T`.
- **`? extends T` requirement:**
  - `aNullableUseOfATypeVariableIsRefusedByAWildcardBoundedByThatVariable` reports `Box<@Nullable T>`. Its controls are `Box<T>`, `S extends T` and the return-statement path.
  - `aTypeVariableThatAdmitsNullIsRefusedByAWildcardBoundedByOneThatDoesNot` pairs `S extends @Nullable T` with `S extends T`.
  - `aTypeVariableThatMayBeNullIsRefusedByAWildcardBoundedByItsNonNullUse` has a new control: `Box<@NonNull T>`.
- **Unchanged inputs that only get a better name:**
  - `anInferredTypeArgumentMeetsAWildcardBoundedByTheSameTypeVariable`.
  - The two captured-type tests, `aCapturedTypeArgumentMeetsAWildcardBoundedByANonNullUseOfATypeVariable` and `aCapturedTypeArgumentMeetsAWildcardBoundedByATypeVariable`.
  - `anOverrideThatWidensANonNullProjectionInItsReturnTypeIsReported`.

Names state the scenario and the outcome. There are no comments above the tests, and the `// BUG: Diagnostic contains:` markers are unchanged. The method names inside each source name what each input is, such as `nullableBoundToNonNull`, so you can read it without comparing bodies.

**Red on the base commit**
I temporarily put `CheckIdenticalNullabilityVisitor` and `GenericsUtils` back to their `HEAD~1` versions. Seven tests failed, each with `Did not see an error on line N matching …`, which is the missing report. They are the five non-null-wildcard tests, the unannotated-code test and the override test. The restored production files are identical to `HEAD`.

The rest pass on the base commit as well. They guard behavior the change must not break, such as the `@Nullable T` use, `? extends T`, inference and capture.

**Proposed, not done**
- **Controls for inference and capture:** The three silent tests have no control that reports, so I can't show they would catch a regression. I tried `CompletableFuture<? extends Object>` and `Map<..., ? extends @NonNull V>` as controls, and neither reports. If you know an input in that area that should report, add it to the same source.
- **The override test:** It is green on the base commit. If `anOverrideThatWidens…` is meant to cover this change, it doesn't show that. I couldn't tell from the diff, so I left it as it was.
- **A stack line:** I'd add one sentence to `AGENTS.md`: "Tests: JUnit 4 engine; `CompilationTestHelper` stops at the first mismatch and names it by line number." I didn't edit the file.
