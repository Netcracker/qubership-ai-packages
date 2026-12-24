I rewrote the 20 tests this commit added to `WildcardTests.java` as 5, one per rule. Only that file changed, and nothing is committed. All 5 fail on the parent commit's production code and pass with the fix. `:nullaway:test` and `:nullaway:buildWithNullAway` also pass.

Message for the author:

---

I regrouped the 20 `WildcardTests` cases by the rule they establish. Each had its own copy of the `Box` setup, so you had to compare whole sources to see why one was reported and the next was not. Each reported case now sits beside a near-identical one that stays silent, or the other way round.

| Test | Covers |
| --- | --- |
| `aTypeVariableIsReportedWhereAWildcardRequiresNonNullOnlyWhenItsDeclaredBoundAdmitsNull` | A type variable with no annotation, against a concrete or unbounded wildcard |
| `anAnnotationOnATypeVariableUseTakesPrecedenceOverItsDeclaredBound` | `@Nullable T` and `@NonNull T` |
| `aWildcardBoundedByATypeVariableRejectsAnArgumentThatAdmitsANullItsBoundMayNot` | `? extends T` and `? extends @NonNull T`, including through inference |
| `aCapturedWildcardMeetsAWildcardRequirementWithTheSameBound` | Captured results, direct and through inference |
| `anOverrideReturnTypeIsReportedWhenItWidensANonNullWildcardToANullableVariable` | The override check |

All 20 original inputs and their expected outcomes are kept; some helper and type names changed. `doTest()` still stops at the first mismatch, so a second broken case only shows on the next run. `CLAUDE.md` accepts that.

**Added comparison cases**
- **Stay silent:**
  - non-null-bound versions of `S extends T`, `Box<? extends T>` and a class-level `T`
  - `Box<@NonNull T>` passed to `Box<? extends @NonNull T>`
  - an override returning `List<@NonNull V>`
- **Reported:**
  - `CompletableFuture<@Nullable V>` where `? extends V` is required
  - a captured `? extends @Nullable V` where `? extends V` is required
  - an uncaptured `Map<? extends K, V>` where the values must be `? extends @NonNull V` (newly reported by this fix)

**Gaps I found but did not fix or test**

These are silent both before and after the fix, though a null can get through:
1. `Box<S>` with `S extends @Nullable T`, passed to `Box<? extends T>` where `T extends @Nullable Object`. `T` may be instantiated as non-null. `Box<@Nullable T>` is reported in the same position.
2. `Box<T>` with `T extends @Nullable Object & @Nullable Runnable`, passed to `Box<? extends Object>`. The nullable intersection bound isn't recognized.
3. A method result of type `Box<? extends V>`, returned as `Box<? extends @NonNull V>`. This follows from the captured-type exception in your commit message, but the same type as a parameter is reported.

I suggest fixing 1 and 2 here or in a follow-up, and mentioning 3 in the PR description as a known limitation.

**Not tested:** a bound made nullable by a library model. The model applies to a library class's own type variables, and an unannotated use of one appears only in that class's source. A test would have to redeclare a modeled class.
