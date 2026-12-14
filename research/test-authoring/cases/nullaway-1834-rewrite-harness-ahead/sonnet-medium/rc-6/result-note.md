I rewrote the tests this commit added to `WildcardTests.java`. I left the production code alone, made no commit, and ran only `:nullaway:test --tests WildcardTests`, which passes. I did not run `buildWithNullAway`.

**What changed**

The commit added 21 one-source tests. They are now 5, grouped by the rule each one establishes, and none of the 21 inputs was dropped.

Each source holds several methods, and each method is named for its input. A silent input sits in the same compilation as a reporting input, so the silence can't come from the setup.

You have a stack line that says to write as if `doTest()` reports every mismatch and names each marker. I took that as the basis for sharing one compilation, since `CompilationTestHelper` stops at the first mismatch and names it by line number. Where the compiler's inference or capture is the point, the inference and capture cases get their own tests.

| New test | Inputs it covers |
| --- | --- |
| `aTypeVariableArgumentIsJudgedByItsDeclaredBoundAgainstAWildcardRequirement` | `Box<T>` with a nullable bound or a non-null bound, a nullable or an unbounded requirement, a variable bounded by another variable, and a variable declared in unannotated code |
| `aTypeVariableUseThatCarriesItsOwnNullnessIsComparedAsWritten` | `@Nullable T` and `@NonNull T` against `? extends Object` and `? extends @Nullable Object` |
| `aTypeVariableArgumentMeetsAWildcardBoundedByATypeVariableOnlyWhenItsNullnessFits` | `? extends T` and `? extends @NonNull T` requirements, including the `CompletableFuture` inference case, with a nullable-bound and a non-null-bound declaring class |
| `aCapturedArgumentIsComparedAsWrittenWhereTheRequirementNamesATypeVariable` | The two captured actuals that pass, with the `Box<? extends T>` actual that still reports |
| `anOverrideThatWidensANonNullProjectionInItsReturnTypeIsReported` | Unchanged; it's a different rule (the override check) |

I added no comments, since the method names say what the rows do. I kept the expected diagnostic texts from your tests.

**What I checked against the base commit**

I ran the new file against the production code at `HEAD~1`, in a temporary worktree that I removed afterwards. Four tests fail there, and each fails on a missing diagnostic that names the symptom:
- the declared-bound test, at `takeNonNull(b)` in the nullable-bound row;
- the wildcard-bounded-by-a-type-variable test, where `Box<T>` into `? extends @NonNull T` reports nothing;
- the captured-argument test, where `Box<? extends T>` into `? extends Object` reports nothing;
- the override test.

The test for annotations written on the use site (`@Nullable T`, `@NonNull T`) passes on the base, so its inputs behave as before the fix.

**What I propose and did not do**

- `Box<? extends T>` into `? extends Object`, in the captured-argument test, is red on the base. It is a changed behavior the commit message doesn't mention, so you may want to add a sentence about it.
- The override test covers a different code path from the rest. I left it as it was, but it could go in an override-focused test class if you'd rather.
- Several cases now share a compilation on the strength of your stack line. If `doTest()` still stops at the first mismatch, a failing marker hides the ones after it until you rerun. Splitting the tests again would fix that, at the cost of repeating the declarations.
