I replaced the 20 tests your commit added to `WildcardTests.java` with four, one per rule. Production code is untouched and nothing is committed. `:nullaway:test`, `:nullaway:buildWithNullAway` and `:nullaway:spotlessJavaCheck` pass.

Message for the author of the pull request:

> I regrouped the 20 tests this change adds into four, one per rule, following the `CLAUDE.md` guidance to keep the cases of one rule in one source. Before, each test repeated the same `Box` class, and a call that must be reported sat in a different test from the similar call that must not be.
>
> | Test | Covers |
> | --- | --- |
> | `aTypeVariableIsRejectedOnlyWhenItAdmitsNullTheConcreteWildcardBoundExcludes` | `? extends Object`, `? extends @Nullable Object` and `?` |
> | `aTypeVariableIsRejectedOnlyWhenItAdmitsNullTheTypeVariableWildcardBoundExcludes` | `? extends T` and `? extends @NonNull T`, including through inference |
> | `aCapturedTypeArgumentIsAcceptedWhereTheWildcardItCapturesIsRequired` | the capture exception |
> | `anOverrideIsRejectedOnlyWhenItsReturnTypeAdmitsNullTheOverriddenWildcardExcludes` | the override check |
>
> **Kept:** every type and requirement combination you tested, with the same expected diagnostic. Some helper classes and type variables are renamed or merged.
>
> **Added:** eight inputs, so that each reported call has a similar accepted one and vice versa:
> - `S extends T` and `Box<? extends T>` where `T` cannot be null
> - a type variable of a class declared in null-marked code
> - `Box<T>` passed as an argument to `? extends T`
> - an inferred `@Nullable T`
> - an uncaptured `Map<? extends K, V>`
> - a captured `? extends @Nullable V`
> - an override returning `List<@NonNull V>`
>
> **Checked:** all four tests fail on the parent commit's production code, each on a report this fix introduces. The calls that should be accepted are silent there too. I also broke the new check in four ways: dropping the capture exception, the type-variable branch, the `@NonNull` use check, and the "requirement may be null" check. Each one failed at least one of the four tests.
>
> **The cost:** `doTest()` stops at the first mismatch, so if several cases break you see them one run at a time.
>
> **Proposed, not done:**
> 1. **Remaining false negative.** With `V extends @Nullable Object`, returning the result of a method typed `Map<? extends K, ? extends V>` where `Map<? extends K, ? extends @NonNull V>` is required is still accepted, both before and after this change. The same happens when the call goes through `CompletableFuture.supplyAsync`. The capture exception skips the null check for every captured argument, because a captured `@NonNull V` cannot be told from a bare `V`. I suggest a follow-up issue, or a sentence in the description. I did not add a test that locks in the current silence.
> 2. **Untested case.** The commit message says a library model can make a bound nullable, but none of these tests covers that for a type variable argument. It needs a model for a type variable's bound, so I left it out.
