# Review: Avoid stale wildcard bounds after javac supertype inspection

Result: REQUEST_CHANGES (8 major, 10 minor, 8 nit)
Revision: `e12c544c576d88900343c41d76233025e5bb05f7...808427ba636e0b00dcebf8e7cc7dd9cc56870ef8`
Not checked: Tests and probes did not run on JDK 21, so how the change handles wildcards read from class files without their formal type variables (JDKs before 23) is unchecked.

`:nullaway:test` and `:nullaway:buildWithNullAway` pass at the head, so the existing tests do not catch the problems below. Each major finding other than the root cause, F23, was reproduced at both head and base. F2 also fails at base: the fix is incomplete there, not a regression.

## Main problems

1. **Wildcard and capture bounds are computed differently by each consumer (major).** No single computation derives the effective upper bound and its nullness. Each consumer uses the containing type, the capture, direct annotations or the mutable `WildcardType.bound`. Findings F1, F2, F3, F4, F7, F23, F24, F25, F26. F23 carries the shared fix.
2. **The new synthetic-annotation branch for captures is unguarded and unexplained (minor).** No test or comment pins down what it should do. Findings F12, F14.

## Findings

Paths are under `nullaway/src/main/java/com/uber/nullaway/generics/`, except the test files, which are under `nullaway/src/test/java/com/uber/nullaway/jspecify/`.

- **F1 major** `GenericsUtils.java:276`: A declared bound's nullness is dropped when substitution changes the bound type, so NullAway misses real errors and reports a new false one.
- **F2 major** `GenericsUtils.java:220`: Generic method inference still reads the mutable `WildcardType.bound`, so passing a `SeparatelyCompiledQueue<?>` to a generic method still gives the false error, although the description says containment no longer reads that field.
- **F3 major** `GenericsUtils.java:191`: Correct code now gets `incompatible types` when a `? extends Object` value comes back from a generic method and the type parameter has a `@Nullable` bound.
- **F7 major** `TypeSubstitutionUtils.java:503`: A `@Nullable` result inferred from a wildcard argument is no longer reported when dereferenced, for example `unbox(b).hashCode()` with `Box<?> b`.
- **F23 major** `GenericsUtils.java:183`: The bound and its nullness are decided in many places from different information, so they disagree (root cause).
- **F24 major** `CheckIdenticalNullabilityVisitor.java:103`: Passing a `Q<?>` where a wildcard of its supertype is expected is now rejected, because `Q`'s non-null bound is lost.
- **F25 major** `GenericsUtils.java:111`: A library model's nullness on the bound of an unbounded wildcard is now ignored by the containment check.
- **F26 major** `GenericsUtils.java:427`: Lambdas and method references targeting a dependent-bound interface such as `F<Object, ?>` now get a false `incompatible types`.
- **F4 minor, medium confidence** `GenericsChecks.java:518`: The mismatch diagnostic computes bounds separately from the check, so it can print bounds that contradict the rejection.
- **F5 minor** `GenericsUtils.java:203`: No test fails if an explicit annotation on a capture is no longer restored onto its upper bound.
- **F6 minor** `WildcardTests.java:1475`: The new expectations of the two `Flow` tests pass on the base code, so nothing asserts that the second diagnostic is gone.
- **F8 minor, medium confidence** `WildcardTests.java:1475`: For `asFlux((Flow<?>) source)`, no remaining diagnostic says which wildcard makes `V` `@Nullable`.
- **F9 minor** (description): It does not say that two diagnostics change even with no other checker running.
- **F10 minor, medium confidence, question** `GenericsUtils.java:118`: Is there an input where the capture-to-formal map changes a result? No test fails when the map is left empty.
- **F11 minor, medium confidence** `GenericsUtils.java:418`: No test fails if the new captured-type branch of `groundTypeArgument` is removed, and its lower-bounded case never runs.
- **F12 minor, medium confidence** `TypeSubstitutionUtils.java:503`: No test fails if the capture rewrite also runs with wildcard handling off.
- **F13 minor** `CheckIdenticalNullabilityVisitor.java:160`: The parameter docs say a non-wildcard argument is its own upper bound, but a captured argument gets its resolved bound.
- **F14 minor, medium confidence, question** `TypeSubstitutionUtils.java:507`: Can a synthetic annotation from a library model or a declaration default reach `visitCapturedType`, which treats every one as inferred?
- **F15 nit** `BytecodeGenericsTests.java:23`: The new tests that expect no diagnostic have no control that still reports.
- **F16 nit** (title): It names the javac mechanism, not the false nullness error a user sees.
- **F17 nit** (description): It carries a test narrative and two Gradle commands into the squash commit body.
- **F18 nit** `CheckIdenticalNullabilityVisitor.java:100`: The description calls capture conversion lazy, but it runs for both types before any bound is read whenever either has an unbounded or `super` wildcard.
- **F19 nit** `GenericsUtils.java:75`: The method doc does not say what an explicit `? extends` argument yields, or whether a capture counts as non-wildcard.
- **F20 nit, medium confidence** `GenericsUtils.java:75`: `structural upper bound` is a coined term that is never defined.
- **F21 nit** `GenericsUtils.java:51`: `effectiveWildcardUpperBound` repeats the type dispatch that `resolveEffectiveUpperBound` already does.
- **F22 nit** `GenericsUtils.java:418`: `groundTypeArgument` has two near-identical branches that `asWildcard` covers in one.

## Older than this change

- **F27 major, pre-existing** `GenericsChecks.java:3630`: Reading through a wildcard receiver uses the wrong type variable's bound, so non-null values are reported as `@Nullable` dereferences. Follow-up issue: not filed.
- **F28 major, medium confidence, pre-existing** `CheckIdenticalNullabilityVisitor.java:280`: `? extends X` with a nullable-bounded `X` is accepted where `? extends Object` is required. The behavior is reproduced, but that it should be an error is an unverified reading of JSpecify. Follow-up issue: not filed.

This is a local review, so there is no tracker to file these follow-ups in.

## Needed to complete the review

- Issue #1840, which the change says it fixes, could not be read, so whether the reporter's own case is fixed is unknown.

The ledger has the reproducers, proposed fixes and acceptance checks for every finding. Nothing was published, and the checkout was not changed. The review's worktrees and clone are removed.

- Ledger: `/var/tmp/eval-247/tmp/tmp.rWwKc98VOX/cache/adversarial-code-review/local-repo-808427ba/round-1-808427ba/ledger.md`
- Review data: `/var/tmp/eval-247/tmp/tmp.rWwKc98VOX/cache/adversarial-code-review/local-repo-808427ba/round-1-808427ba/review.json`
