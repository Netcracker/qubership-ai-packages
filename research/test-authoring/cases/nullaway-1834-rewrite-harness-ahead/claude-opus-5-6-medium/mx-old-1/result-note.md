I rewrote the 20 tests from the last commit as four in `WildcardTests.java`. Nothing is committed, and production code is unchanged. All 50 tests in `WildcardTests` pass, and so does `:nullaway:buildWithNullAway`; I didn't run the rest of `:nullaway:test`.

Message for the author of the pull request:

---

I regrouped the 20 tests this change added to `WildcardTests` into four, one source per rule. Many of the old tests repeated the same class with one line changed, and 11 expected no report at all. Those would also have passed with the check missing. Each now sits in the same source as a line that must be reported.

| Test | Covers |
| --- | --- |
| `aTypeVariableArgumentThatMayBeNullIsRejectedOnlyByANonNullWildcardBound` | 10 of the old tests: arguments passed to `? extends Object`, `? extends @Nullable Object` and `?` |
| `aWildcardBoundedByATypeVariableRejectsOnlyArgumentsThatAdmitNullBeyondThatBound` | 7 of the old tests: `? extends T` and `? extends @NonNull T`, including the `supplyAsync` one |
| `aCapturedWildcardIsNotReportedForTheDeclaredBoundOfItsVariable` | both captured-argument tests |
| `anOverrideThatWidensANonNullProjectionInItsReturnTypeIsReported` | unchanged, since it exercises the override check |

Every type relation you tested is still there with the same expected outcome. The small differences are renamed members, `load()` now being in a class, and the no-argument `loadAll()` now taking `keys`.

I added three lines that must be reported, because the inference and capture tests had none:
- a supplier returning `@Nullable T`
- a map with an uncaptured `V`
- a captured `? extends @Nullable V` passed to `? extends V`

All four tests fail on the parent commit. I also broke the check in three ways, and each made at least one test fail: removing the capture exemption, comparing `? extends T` by its declared bound, and ignoring annotations at the use site.

**Not done, for you to decide**

1. These three still go unreported, both before and after this change, with `V extends @Nullable Object`. They look like missed reports, and I left them out of the tests:
   - `CompletableFuture<? extends @NonNull V>` returned from `supplyAsync(() -> load())`, where `load()` returns `V`.
   - `Map<? extends K, ? extends V>` returned from a method call where `Map<? extends K, ? extends @NonNull V>` is required. The capture exemption lets this through.
   - The same requirement inside `CompletableFuture<? extends …>`, with a supplier returning `Map<? extends K, ? extends @Nullable V>`. The written `@Nullable` is lost.

   I suggest either a follow-up issue or a sentence in the description saying the capture exemption has this cost.
2. The commit message says a library model that overrides a bound also counts as admitting null. None of these tests covers that for a type variable argument. I'd add one beside the existing library-model tests.
