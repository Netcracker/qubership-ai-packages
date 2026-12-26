# Review: Avoid stale wildcard bounds after javac supertype inspection

Result: REQUEST_CHANGES (5 major, 11 minor, 5 nit)
Revision: `e12c544c576d88900343c41d76233025e5bb05f7...808427ba636e0b00dcebf8e7cc7dd9cc56870ef8`

The change introduces five major problems. It both adds false errors and stops reporting some real nullness errors.

The counts cover only what this change introduced; four older major defects are listed separately.

## Main problems

1. **Wildcard bounds are computed from different inputs in different places (major):** no single place computes the implicit bound from the type that declares the wildcard, so each reader depends on whichever view of the type it holds. Findings F1, F21, F22, F25.
2. **Javadocs do not match how captures are now resolved (minor):** findings F10, F11, F12.
3. **New comments coin their own terms (minor and nit):** findings F13, F16, F17.

F2, the lost dereference reports, is a separate problem that the shared fix in F25 does not solve.

## Findings

- **F1 major** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:276`: Declared bound nullability is dropped whenever substitution changes the bound's type, so `U extends @Nullable T` and unmarked bounds such as `E extends Comparable<E>` are treated as non-null.
- **F2 major** `nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:503`: Dereferencing a value typed as a capture with a nullable bound, such as `pick(s).toString()` or an inferred lambda parameter, is no longer reported.
- **F21 major** `nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:99`: Assigning or passing a `Sub<?>` as its generic supertype now reports `incompatible types`, because the wildcard is given the supertype's bound instead of `Sub`'s.
- **F22 major** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:141`: A library model's `@Nullable` on the implicit bound of a `?` is ignored by assignment checks, so an incompatible assignment is no longer reported.
- **F25 major** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:87`: Implicit upper-bound nullness of a wildcard or capture is handled in 23 places from different inputs, which disagree for supertype views, dependent bounds, library models, and javac's mutable `bound` field.
- **F5 minor** `nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java:1475`: The two rewritten `inference failure` tests pass on the base code, so they do not check that the second `incompatible types` diagnostic is gone.
- **F6 minor** `nullaway/src/test/java/com/uber/nullaway/jspecify/BytecodeGenericsTests.java:23`: No test covers a `? super` wildcard after the type inspection, a case the change also fixes.
- **F7 minor, medium confidence** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:119`: No test depends on the type variables recorded for dependent captures (`captureToFormalTypeVar`).
- **F8 minor, medium confidence** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:201`: No test fails when an explicit annotation on a capture stops taking precedence over its declared bound.
- **F9 minor** `test-java-lib/src/main/java/com/uber/lib/generics/SeparatelyCompiledQueue.java:5`: Nothing says that `extends AbstractQueue<E>` is what lets the regression tests fail; removing it from this "minimal" type makes them pass without the fix.
- **F10 minor** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:48`: The Javadoc of `effectiveWildcardUpperBound` still says a captured wildcard yields the wildcard's upper bound, but it now resolves the capture's own upper bound.
- **F11 minor** `nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:160`: The new `lhsUpperBound` and `rhsUpperBound` parameters are documented as "the upper bound", with the argument "itself if not a wildcard", which is wrong for a captured argument.
- **F12 minor** `nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:497`: The `visitCapturedType` Javadoc says wildcard-aware checks use formal bounds rather than annotations on the capture, but the new bound resolution gives a direct capture annotation precedence.
- **F13 minor** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:75`: The new comments call a capture's upper bound its "structural" bound, a term the code never defines and that neither the JLS nor javac uses.
- **F14 minor** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:416`: `groundTypeArgument` now repeats the capture and wildcard dispatch that `asWildcard` and `effectiveWildcardUpperBound` already do.
- **F15 minor, medium confidence, question** (changelog): Does this repository add a `CHANGELOG.md` entry with each fix? If so, this user-visible fix has none under Unreleased.
- **F16 nit** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:174`: "Declaration formal" is a new name for what the code and the JLS call a type variable or type parameter.
- **F17 nit** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:201`: "Use-site projection" reads as use-site variance to a Java or Kotlin reader, not as a nullness annotation on a type-variable use.
- **F18 nit** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:51`: `effectiveWildcardUpperBound` looks up `capturedType.wildcard.bound` although `resolveEffectiveUpperBound` already falls back to it when passed `null`.
- **F19 nit** (title): The title names javac's internal mechanism instead of the user-visible effect, a false incompatibility error when another Error Prone checker runs.
- **F20 nit** (description): The description ends with two `Tests:` command lines that the squash merge would copy into the commit body.

## Older than this change

- **F3 major, pre-existing** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:67`: Generic method inference still takes a wildcard's implicit bound from javac's `WildcardType.bound`, so passing a `Q<?>` or a `Q<String, ?>` to a generic method reports a false inference failure. Follow-up issue: not filed.
- **F4 major, pre-existing** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1158`: An enhanced `for` over a `Q<?>` reads a bound that NullAway's own `asSuper` call rewrote, or an unsubstituted dependent bound, and reports the element as `@Nullable`. Follow-up issue: not filed.
- **F23 major, pre-existing** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2915`: A method result read through `Sub<?>` or through a dependent bound (`U extends T`) is reported as `@Nullable` although the receiver's declared bound makes it non-null. Follow-up issue: not filed.
- **F24 major, pre-existing, medium confidence** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:338`: A declared intersection bound whose components are all `@Nullable` is treated as non-null, so dereferencing a `Foo<?>` element is not reported. Follow-up issue: not filed.

This was a local review, so there is no tracker to file these four in.

## Needed to complete the review

- **Issue #1840:** its text was not available, so the fix was judged against the commit messages. If the issue also covers generic method inference, F3 is this change's to fix.

Files are in `/var/tmp/eval-247/tmp/tmp.8xYqrixOHX/cache/adversarial-code-review/local-repo-808427ba/round-1-808427ba/`:
- `/var/tmp/eval-247/tmp/tmp.8xYqrixOHX/cache/adversarial-code-review/local-repo-808427ba/round-1-808427ba/review.json`
- `/var/tmp/eval-247/tmp/tmp.8xYqrixOHX/cache/adversarial-code-review/local-repo-808427ba/round-1-808427ba/ledger.md`, which has the reproducers and proposed fixes
