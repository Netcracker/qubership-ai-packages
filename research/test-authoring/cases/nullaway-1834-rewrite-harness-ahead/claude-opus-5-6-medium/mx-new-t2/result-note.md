I rewrote the 20 tests from the last commit as 3, all in `WildcardTests.java`. Production code is untouched and nothing is committed. `:nullaway:test` and `:nullaway:buildWithNullAway` both pass. All three tests fail on the parent commit because the expected reports are missing.

Message for the author of the pull request:

> I regrouped the 20 tests this PR adds to `WildcardTests` into three, one per rule:
>
> - `aWildcardBoundedByObjectRejectsOnlyATypeArgumentThatAddsNull`
> - `aWildcardBoundedByATypeVariableRejectsOnlyATypeArgumentThatAddsNull`
> - `anOverrideIsReportedOnlyWhenItsReturnTypeArgumentAddsNull`
>
> **Why.** Most of the 20 repeated the same class with one line changed. The accepted code and the rejected code sat in different tests, so a silent test did not show that its setup could report at all. Each accepted type argument now sits beside a similar one that is rejected, in the same source. This follows the `CLAUDE.md` rule to keep the cases of one rule together. The cost is that `doTest()` stops at the first mismatch, so a second broken case only shows on the next run.
>
> **What stayed.** All 20 inputs are still there with the same expected outcomes. Some methods and type variables were renamed, and a few are now nested in the shared `Test` class.
>
> **What I added.** Eight inputs, so that accepted and rejected code can be compared directly:
> - **Accepted by a wildcard bounded by `Object`:** `S extends T` with a non-null `T`, `Box<? extends T>` with a non-null `T`, and a class type variable declared in null-marked code.
> - **Bounded by a type variable:** `Box<T>` passed to `Box<? extends T>` is accepted. `Box<@Nullable S>`, an uncaptured `V` where `? extends @NonNull V` is required, and a captured `? extends @Nullable V` are rejected.
> - **Override:** one returning `List<@NonNull V>` is accepted.
>
> Without the fix, eight of the twelve expected reports are missing. The other four were already reported before it.
>
> **Two cases that are still accepted and look wrong to me.** The parent commit accepts them too. I did not add tests for them, because a test would record the current behaviour as correct:
> 1. With `V extends @Nullable Object` and `S extends @Nullable V`, `Box<S>` is accepted as `Box<? extends V>`. If `V` is `String`, `S` can be `@Nullable String`. `admitsNull(lhsBound)` is true for `V`, so the check passes, although `Box<@Nullable V>` is rejected there.
> 2. A method result of type `Map<? extends K, ? extends V>` is accepted where `Map<? extends K, ? extends @NonNull V>` is required, both in a direct return and through `supplyAsync`. This comes from the exemption for captured types. A captured `? extends @Nullable V` is still rejected, so capture seems to lose only `@NonNull`.
>
> I suggest fixing these here or opening an issue for each. The CHANGELOG entry and commit message could also say that the second case is still accepted.
>
> **Not tested:** a type variable whose bound is made nullable by a library model, which the commit message names as one way a bound can admit null. `WildcardTests` sets up no such model. If this can happen for a type argument, it needs a test where library models are configured.
