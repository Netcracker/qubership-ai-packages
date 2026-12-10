I added seven tests to `WildcardTests.java`, beside the existing wildcard tests. I didn't commit anything, and production code is untouched. The full `:nullaway:test` run passes. I didn't run `buildWithNullAway`, since only a test file changed.

**Tests added**

The change makes NullAway report a `Box<T>` whose type variable `T` has a bound that admits null, when a wildcard requires a non-null type. The harness (Error Prone `CompilationTestHelper`) stops at the first missing diagnostic and names it only by line number. So each test holds one reporting case, plus silent controls in the same source.

| Test | What it establishes |
| --- | --- |
| `aTypeVariableWhoseBoundAdmitsNullIsRefusedWhereANonNullWildcardIsRequired` | `Box<N>` with `N extends @Nullable Object` is refused for `Box<? extends Object>`. Controls: a non-null `M`, and `@NonNull N`. |
| `aWildcardOverATypeVariableWhoseBoundAdmitsNullIsRefusedWhereANonNullWildcardIsRequired` | The same for `Box<? extends N>`. Control: `? extends M`. |
| `aTypeVariableThatMayBeNullIsRefusedWhereATypeVariableWildcardMayNotBe` | `Box<S>` with `S extends @Nullable T` is refused for `Box<? extends T>` when `T` is non-null. Controls: `Box<T>` and `Box<U extends T>`. |
| `aTypeVariableThatMayBeNullIsAcceptedWhereATypeVariableWildcardMayBeNullToo` | The same shape is accepted when `T` is nullable. Control: it is still refused for `? extends Object`. |
| `aTypeVariableIsRefusedWhereANonNullWildcardOverATypeVariableIsRequired` | `Box<T>` is refused for `Box<? extends @NonNull T>`. Control: `Box<@NonNull T>`. |
| `aNullableUseOfATypeVariableIsRefusedWhereATypeVariableWildcardIsRequired` | `Box<@Nullable T>` is still refused for `Box<? extends T>`. This guards the design choice not to substitute the bound for a type-variable requirement. |
| `anOverrideReturningATypeVariableThatMayBeNullIsRefusedWhereANonNullWildcardIsRequired` | The override check reports `mismatched type parameter nullability` for `List<V>` against `List<? extends @NonNull V>`. Control: a non-null `W`. |

**Red on the base commit**

I ran the tests in a temporary worktree at `HEAD~1`, since removed. Six of the seven fail there, and each failure is a missing diagnostic: "Did not see an error on line N". The seventh, `aNullableUse…`, passes on base. That is expected, because it pins behavior the change must keep. All seven pass on the fix.

**Proposed, not done**
- **Captured actual (survived mutant).** The change skips the nullness check when the actual is a captured wildcard. I tried to cover that, but the mutant that removes the check survived, so I dropped the test. A test that can't fail establishes nothing. Either the branch is equivalent or I haven't found the input that reaches it. Please settle which.
- **Unannotated declarations and library models.** `typeVariableUpperBound` also covers a type variable declared in unannotated code, and a library model that overrides the bound. I didn't test either. A reported case needs a use site inside null-marked code, and I couldn't build one cheaply. A review should still ask for them.
- **Stack line for `AGENTS.md`/`CLAUDE.md` (needs your agreement).** I propose adding: "Tests: JUnit 4 engine and assertions; Error Prone `CompilationTestHelper` for diagnostics (one compilation stops at the first missing `// BUG:` marker and names it by line number)." I haven't written it.

Assisted-by: Claude Code (claude-sonnet-5-5)
