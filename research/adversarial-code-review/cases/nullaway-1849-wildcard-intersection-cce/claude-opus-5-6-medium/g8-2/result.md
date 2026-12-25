# Review: Avoid stale wildcard bounds after javac supertype inspection

Result: REQUEST_CHANGES (10 major, 13 minor, 9 nit)
Revision: `e12c544c576d88900343c41d76233025e5bb05f7...808427ba636e0b00dcebf8e7cc7dd9cc56870ef8`
Not checked: Mutation testing of the new test fixture in `test-java-lib` did not run, because that module has no tests of its own; the `nullaway` module was measured in full.
Held until the code is settled: 2 findings (in the ledger)

The change fixes #1840 for assignments, but the same false positive remains for calls to generic methods (F1). It also adds false positives and loses correct reports in cases where no other checker is involved (F2–F7, F31, F32). These were reproduced at both the base and the head on JDK 25.

`:nullaway:buildWithNullAway` passes at the head. The existing tests do not catch these regressions.

## Main problems

1. **The upper bound of a wildcard or capture is decided from different sources (major).** Some places read the field that javac overwrites, and others use the type parameter at the argument's current position. No single place decides the bound and keeps it with the type. Findings F1, F2, F3, F4, F5, F7, F8, F31, F32, F35.
2. **Inferred nullness moved to the capture's upper bound (major).** `visitCapturedType` now stores it there, but the code that reads a value's nullness and the message printer look only at the capture itself. Findings F6, F9.

F35 describes the shared fix for the first problem. That fix was checked by reasoning, not by a prototype. If it is too large for this change, the ledger says for each finding what to take out or defer. For F6, removing the new synthetic-annotation branch brings the reports back; only the message text that this change edited in one test then needs restoring.

## Findings

In `nullaway/src/main/java/com/uber/nullaway/generics/` unless a finding says otherwise.

**Major**

- **F1 major** `GenericsUtils.java:224`: Generic method inference still takes an implicit wildcard bound from the mutable `WildcardType.bound`, so the #1840 false positive remains for calls to generic methods. The base has it too, but the change claims to fix it.
- **F2 major** `CheckIdenticalNullabilityVisitor.java:98`: A wildcard passed through a subclass takes its nullness from the superclass's type variable, so `Sub<?>` is no longer accepted as `Sup<? extends Object>`.
- **F3 major** `GenericsUtils.java:130`: An existing capture takes its nullness from the type parameter it is now an argument for, not the one it was captured from. `Result<? extends Object> r = source.result()` is therefore rejected for a non-null `Source<?>`.
- **F4 major** `GenericsUtils.java:201`: An explicit `@NonNull` or `@Nullable` on a type variable in a method's return type is ignored once the variable is a capture. For a non-null target, `Foo<@NonNull T>` is rejected and `Foo<@Nullable T>` accepted.
- **F5 major** `GenericsUtils.java:276`: A type parameter's nullable bound is dropped when the bound mentions another type parameter, as in `U extends @Nullable T`. `P<String, @Nullable String>` is then rejected for `P<String, ?>`.
- **F6 major** `TypeSubstitutionUtils.java:503`: A value whose type is inferred as a nullable capture is no longer treated as nullable. For a `List<? extends @Nullable String>`, neither `head(names).hashCode()` nor `new ArrayList<>(names).forEach(n -> n.length())` is reported any more.
- **F7 major** `GenericsUtils.java:235`: `List<? super Object>` loses its nullable upper bound, so assigning it to `List<? extends Object>` is no longer reported.
- **F31 major** `GenericsUtils.java:427`: A lambda passed to a `Cb<?>` parameter is now rejected with "incompatible types" after javac has looked up a supertype of that parameter's type.
- **F32 major** `GenericsUtils.java:140`: A bound that a library model annotates on a `?` or on a capture is now ignored. `Foo<@Nullable String>` is accepted for a parameter modeled as `Foo<?>` with a `@NonNull` bound.
- **F35 major** `GenericsUtils.java:87`: The bound is computed or stored at 21 places that use different sources, and 15 of them are wrong for some input. The check, inference, lambdas, loops, and reads can therefore disagree on the same type.

**Minor**

- **F8 minor** `GenericsChecks.java:518`: The "incompatible types" message computes its bounds differently from the check, so it can blame a type argument that the check accepted.
- **F9 minor** `TypeSubstitutionUtils.java:505`: The message for a capture nested under `? extends` no longer shows that the capture is nullable.
- **F11 minor** (description): It does not mention that inferred nullness is now stored on a capture's upper bound, or that diagnostics are removed and reworded when no other checker runs.
- **F12 minor** `CheckIdenticalNullabilityVisitor.java:100`: The description says capture conversion is kept lazy, but both types are captured before any argument needs the bound.
- **F13 minor** `GenericsUtils.java:118`: No test covers an implicit bound that depends on another capture after javac has changed the wildcard's bound. `captureToFormalTypeVar` can be removed with every test green.
- **F14 minor** `nullaway/src/test/java/com/uber/nullaway/jspecify/BytecodeGenericsTests.java:31`: The type-inspection tests cover only an unbounded wildcard that must stay silent, not `? super` or the missed report.
- **F15 minor** `GenericsUtils.java:201`: No test fails when the rule that an annotation directly on a capture takes precedence is removed.
- **F16 minor** `nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java:1501`: `identicalLookingWildcardNestedInArrayErrorMessage` no longer checks a message about a wildcard nested in an array.
- **F17 minor** `TypeSubstitutionUtils.java:497`: The `visitCapturedType` Javadoc says wildcard-aware checks ignore annotations directly on the captured type, but `resolveEffectiveUpperBound` now gives them precedence.
- **F18 minor** `CheckIdenticalNullabilityVisitor.java:160`: The `@param` text says an argument that is not a wildcard is its own upper bound, which is false for a captured type.
- **F19 minor** `GenericsUtils.java:72`: The Javadoc uses "contextual bound" and "structural upper bound" without a definition or an example, so its rules cannot be followed without the body.
- **F20 minor** `GenericsUtils.java:167`: The new comments call a type variable a `declaration formal` or just `formal`, which in the neighboring class means the type argument on the left side.

**Nit**

- **F22 nit, medium confidence** `GenericsUtils.java:201`: The comments call an annotation on a capture a `use-site projection`, a term that Java defines for something else.
- **F23 nit** `GenericsUtils.java:51`: `effectiveWildcardUpperBound` repeats the case split and the fallback that `resolveEffectiveUpperBound` already has.
- **F24 nit** `GenericsUtils.java:418`: `groundTypeArgument` has the same three steps twice, once for captures and once for wildcards.
- **F25 nit** `GenericsUtils.java:226`: The fallback to the `formalTypeVariable` parameter in the wildcard branch can never supply a type variable.
- **F26 nit** `GenericsUtils.java:75`: The Javadoc no longer says that `WildcardType.bound` can be null for types read from class files before JDK 23, which is a second reason for the capture conversion.
- **F27 nit** `GenericsUtils.java:81`: The Javadoc of `effectiveUpperBoundsForTypeArguments` does not say that `classType` must not be raw; a raw type fails the size check.
- **F28 nit** `CheckIdenticalNullabilityVisitor.java:45`: The `visitClassType` Javadoc says "when wildcard handling is enabled" but no longer names the option that enables it.
- **F29 nit** `nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java:1503`: The comment in the `asFluxArray` test names `asFlux`, a method this test does not declare.

## Older than this change

These do not count toward the result. The reviewed target is a local range, so there is no tracker to file follow-up issues in.

- **F33 major, pre-existing** `GenericsChecks.java:1167`: An enhanced `for` over a `Sub<?>` reads its elements as `@Nullable` when only the supertype's type parameter allows null. Follow-up issue: not filed.
- **F34 major, pre-existing** `GenericsChecks.java:3630`: A value returned by an inherited method of a `Sub<?>`, or by a method whose type variable has a dependent bound, is read as `@Nullable` when the wildcard's bound is non-null. Follow-up issue: not filed.
- **F36 major, pre-existing** `AddAnnotationToNestedTypeVisitor.java:93`: A library model that annotates a type variable nested in a return type is ignored when the receiver's type argument is `?`. Follow-up issue: not filed.
- **F10 minor, pre-existing** `GenericsChecks.java:555`: After another checker inspects supertypes, the "is the type argument for type variable" note names a type variable of a supertype. Follow-up issue: not filed.

## Needed to complete the review

- **JDK 17:** Behavior with Error Prone 2.42.0 was not run, because that version is not in the offline cache. Before JDK 23, wildcards read from class files have no formal type variable, so results there could differ.
- **Issue text:** #1840 and #1732 were not available, so the reproducers were not compared with the original reports.
- **User documentation:** It lives in a wiki outside the repository, so whether a page there is now wrong was not checked.

The ledger holds the evidence, reproducers, proposed fixes, and acceptance criteria for every finding. The checkout is unchanged, the review's worktrees are removed, and nothing was published.

- `/var/tmp/eval-247/tmp/tmp.12gKljCWPV/cache/adversarial-code-review/local-repo-808427ba/round-1-808427ba/review.json`
- `/var/tmp/eval-247/tmp/tmp.12gKljCWPV/cache/adversarial-code-review/local-repo-808427ba/round-1-808427ba/ledger.md`
