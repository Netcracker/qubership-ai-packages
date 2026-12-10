I rewrote the 20 tests the commit added to `WildcardTests.java` as 2 tests, one per rule. The production code is untouched and nothing is committed.

**Verification**
- `./gradlew :nullaway:test --tests "com.uber.nullaway.jspecify.WildcardTests"` passes.
- `./gradlew :nullaway:buildWithNullAway` passes.
- I ran the new tests in a temporary worktree at the parent commit. Both fail there at their first marker that the fix added. I then listed every diagnostic the parent emits on both sources. Only the `Box<@Nullable T>` inputs were already reported, which matches "draws today" in your commit message. Every other reporting input is new with the fix, and no silent input is reported before or after it.

---

**Message for the author**

I regrouped the 20 tests into 2, one per rule your commit message describes. Every input and every expected outcome is kept.

1. **`aTypeVariableThatMayBeNullFailsOnlyAConcreteWildcardBoundThatExcludesNull`** — the requirement is a concrete bound such as `Box<? extends Object>`.
   - Reported: a bound that admits null directly, through another type variable, through a wildcard actual, or because it is declared in `@NullUnmarked` code; also a `@Nullable T` use.
   - Accepted: a non-null bound, a `@NonNull T` use, and the same arguments passed to `? extends @Nullable Object` and `?`.
2. **`aTypeVariableThatMayBeNullFailsAWildcardBoundedByATypeVariableThatMayNot`** — the requirement names a type variable, `? extends T`.
   - Reported: `Box<T>` into `? extends @NonNull T`, `S extends @Nullable T` with a non-null `T`, `Box<@Nullable T>`, and the override that widens `List<? extends @NonNull V>`.
   - Accepted: `T` itself, `S extends T`, the `CompletableFuture` inference case, and the two captured-actual cases.

Why:
- **One source per rule.** `CLAUDE.md` says to keep the cases of one rule in one source and to write tests as if `doTest()` reported every mismatch. The old tests repeated a 10–15 line class 20 times, so the difference between two tests could only be found by comparing them line by line. Now each method in the source differs from its neighbour in one place.
- **Silent inputs sit next to a reporting one.** Each accepted input now shares a compilation with a reported input that differs from it in one respect, for example `takeNonNull(b)` next to `takeNullable(b)` and `takeAny(b)` on the same `b`. That shows the silence comes from the rule and not from a setup that never reports.
- **Captured actuals belong to rule 2.** I added one input, `passUncaptured(Map<? extends K, V> m)`, which is reported, beside the captured ones that stay silent. It is the same shape without capture. The parent commit accepts it, so it is a case the fix moved, and that is why the captured-actual tests now live in rule 2 rather than in a third test.
- **Names state the rule.** The test names now describe the rule each source establishes, not a single input.

What I propose but did not do:
- **A captured actual is a false negative.** The fix still accepts a `Map<? extends K, ? extends V>` (with `V extends @Nullable Object`) returned where `Map<? extends K, ? extends @NonNull V>` is required. My probe produced no diagnostic at all, so a possibly-null value reaches a non-null position. This comes from the capture exemption in `extendsBoundContains`. I left it out of the tests rather than pin a wrong answer; it needs its own fix or a tracking issue.
- **One way a bound admits null has no test.** Your commit names three: an explicit `@Nullable`, a `@NullUnmarked` declaration, and a library model that overrides the bound. No test covers the library-model one; it needs a test with a library-model setup.
- **A confusing diagnostic.** For `Box<T>` passed where `Box<? extends @NonNull T>` is required, the message prints the required type as `Box<? extends T>` and drops the `@NonNull`, so it reads as if nothing were wrong. If you change it, the `@NonNull` marker in test 2 needs updating with it.
