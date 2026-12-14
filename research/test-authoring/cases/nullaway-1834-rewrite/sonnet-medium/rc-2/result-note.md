I rewrote the tests that d55c150 added to `WildcardTests.java`. I changed no production code and made no commit. `WildcardTests` passes on HEAD with 60 tests, and I didn't run `buildWithNullAway`.

**What I changed**
- **One reporting case per test, with its silent controls.** Error Prone's `CompilationTestHelper` stops at the first mismatch and names it only by line number. I confirmed this by deleting two `// BUG` markers in one source: the failure named only line 9. A test can therefore hold one reported call, so I grouped by rule instead of by source.
- **Silent tests now sit with a reporting control.** Before, `aTypeVariableWithANonNullBoundMeetsANonNullWildcardRequirement` and similar tests expected nothing and relied on a separate test to show the rule fires. Each such case now shares one source with the call that does report, so silence can't come from the setup.
  - The non-null bound sits with the nullable bound.
  - The nullable and unbounded wildcard requirements sit with the non-null requirement.
  - `@Nullable T` against a nullable wildcard sits with `@Nullable T` against a non-null one.
  - `Box<S extends T>` and `Box<T>` against `? extends T` sit with `Box<@Nullable T>`.
  - A non-null `S extends T` sits with `S extends @Nullable T`.
  - `? extends T` with a non-null `T` sits with a nullable `T`.
- **Added controls that were missing.** Each has the same outcome with or without the change:
  - `<T, S extends T>`, for the inherited bound.
  - A marked `<T>` declaration, for the unannotated declaration.
  - An unannotated `Box<T>` use, for the `@NonNull T` test.
  - `takeExtendsT(b)` beside `takeExtendsNonNullT(b)`.
- **Dropped no input and no expected diagnostic.** Every source and diagnostic from the original tests is still there.
- **Renamed the tests.** The names now state the rule, for example `aNullableOnATypeVariableUseIsRejectedAsANonNullWildcard`, and not the previous `...Fails...`/`...Meets...` pairs.
- **Left the other tests as they were.** The inference test, the two captured-type tests, and the override test are unchanged.
- **Checked against the base commit.** With `src/main` reverted to HEAD~1, 9 of the 60 tests fail and the rest pass:
  - The 8 listed below fail, because the old code reported none of those calls. Where a test also holds a silent control, the control did not drive the failure.
  - `anOverrideThatWidensANonNullProjectionInItsReturnTypeIsReported` also fails on the base commit. The old code raised no mismatched-nullability error for the override.
  - **Unannotated declaration.** `aTypeVariableDeclaredInUnannotatedCodeIsRejectedAsANonNullWildcard`.
  - **Declared bound.** `aTypeVariableIsRejectedAsANonNullWildcardOnlyWhenItsDeclaredBoundAdmitsNull`, `aTypeVariableBoundedByOneThatAdmitsNullIsRejectedAsANonNullWildcard`, `aWildcardThatAdmitsNullAcceptsATypeVariableWhoseBoundAdmitsNull`, and `aNonNullOnATypeVariableUseIsAcceptedAsANonNullWildcardDespiteItsDeclaredBound`.
  - **Wildcard-bounded cases.** `aWildcardActualIsRejectedAsANonNullWildcardOnlyWhenItsBoundAdmitsNull`, `aNonNullOnAWildcardBoundRejectsATypeVariableThatMayBeNull`, and `aTypeVariableThatMayBeNullIsRejectedAsAWildcardBoundedByOneThatMayNot`.
- **Tests that pass on the base commit.** `aNullableOnATypeVariableUseIsRejectedAsANonNullWildcard` and `aNullableOnATypeVariableUseIsRejectedAsAWildcardBoundedByThatVariable` already reported the `@Nullable T` call. So did the inference test and the two captured-type tests. They guard against regressions from the change, and they were not red.

**Proposed, not done**
- The two captured-type tests and the inference test have no reporting control. I didn't find an input whose capture reports, so they only show that nothing is wrongly reported. If you know one, they should share a source with it.
- The harness stops at the first mismatch and reports it by line number. Adding a stack line to the repo instructions is your call. I did not edit `CLAUDE.md`, so I'm proposing this one: "Tests: JUnit 4 engine, Error Prone `CompilationTestHelper` (stops at the first mismatch, names it by line)".
