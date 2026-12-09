I added five tests to `nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java`, next to the existing wildcard-containment tests. They need no production change and nothing is committed. `WildcardTests` passes with all five. I also copied the file into a scratch worktree of the parent commit (since removed) to see which tests fail without the fix.

**What I added and why**

Each test is one source that holds the reported cases next to the cases that must stay silent. The report only checks that no diagnostic appears on a line without a `// BUG:` marker. A silent case therefore only counts while a reporting case sits in the same source.

1. **`aTypeVariableActualIsJudgedByItsDeclaredBoundAgainstAConcreteWildcard`** covers the reported symptom, `Box<N>` with `N extends @Nullable Object` passed to `Box<? extends Object>`.
   - It covers the wildcard form `Box<? extends N>` from the changelog, and the explicit `@Nullable N` use, which stays reported.
   - It also covers silent `Box<@NonNull N>`, plus `Box<N>` and `Box<? extends N>` with a non-null bound. These show the use-site annotation and the non-null bound still win.
   - On the parent commit it fails with "Did not see an error on line 9", the missing report.
2. **`aTypeVariableActualIsComparedAsWrittenAgainstATypeVariableWildcard`** covers a requirement that names a type variable.
   - `Box<T>` and `Box<S extends T>` stay assignable to `Box<? extends T>`.
   - `Box<S>` with `S extends @Nullable T` is now reported when `T` is non-null.
   - `Box<@Nullable T>` stays reported.
   - It fails on the parent commit at the `S extends @Nullable T` line, the new report.
3. **`aNullableTypeVariableActualIsRejectedByANonNullWildcardOfTheSameVariable`** covers `Box<T>` into `Box<? extends @NonNull T>`, with controls for `T`'s non-null bound and for an already non-null `Box<? extends @NonNull T>`. It fails on the parent commit with "There were no errors".
4. **`aCapturedActualIsComparedAsWrittenAgainstATypeVariableWildcard`** covers the captured-actual exception from the commit message. It passes on the parent commit too, so it guards the exception and is not a regression test. The reporting case with `? extends @Nullable T` is the control that the exception is not blanket silence.
5. **`anOverrideReturningAVariableWhoseBoundAdmitsNullIsRejectedByANonNullWildcardReturn`** covers the override path the changelog names, `List<V>` overriding `List<? extends @NonNull V>`. It has a non-null `V` as the silent control. On the parent commit it fails with "There were no errors".

**Notes on the test shapes**
- I wrote the expected diagnostics from NullAway's actual output. The message for test 3 prints `Test.Box<? extends T>`, without `@NonNull`, so I matched that text.
- The Error Prone test harness reports only the first mismatching line, and it names the mismatch by line number plus the expected message text. That is why I split cases by rule, not by input. Within one test a second broken case would be hidden behind the first, though the report does name the expected message.
- I ran `:nullaway:test` for `WildcardTests` only. I did not run the full suite or `:nullaway:buildWithNullAway`.

**Proposed, not done**
- **Library-model and unannotated-code bounds.** The commit moved the "unannotated declaration or library-model bound admits null" rule into `GenericsUtils.typeVariableUpperBound`. I added no test that reaches it through containment. It needs an `@NullUnmarked` type variable, or a library model that overrides a bound, as the actual's declaration. I did not set that up here. This is the main gap.
- **`admitsNull` for a library-model bound.** The same missing test leaves `admitsNull` with a library-model bound unchecked.
- **A stack line for `AGENTS.md`/`CLAUDE.md`.** Something like "Tests: JUnit 4 engine, JUnit 4 assertions; Error Prone `CompilationTestHelper` stops at the first mismatching line and names it by line number and message" would record the harness fact I found by running. I did not write it, because that needs your agreement.
