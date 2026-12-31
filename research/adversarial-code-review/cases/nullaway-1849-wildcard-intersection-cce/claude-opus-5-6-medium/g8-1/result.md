# Review: Avoid stale wildcard bounds after javac supertype inspection

Result: REQUEST_CHANGES (9 major, 14 minor, 7 nit)
Revision: `e12c544c576d88900343c41d76233025e5bb05f7...808427ba636e0b00dcebf8e7cc7dd9cc56870ef8`
Not checked:
- Behavior on JDK 17 and 21. Everything ran on the default test JDK (25), and javac may record wildcard bounds from bytecode differently there.
- The effect of library models on wildcard bounds in parameter types. The probes gave no diagnostic at either revision.

Held until the code is settled: 2 findings (in the ledger)

The full `:nullaway:test` suite and `:nullaway:buildWithNullAway` pass at the head, so no existing test catches the problems below. The major findings were reproduced by running code at both base and head.

## Main problems

1. **The declared bound of an implicit wildcard is looked up in the wrong place or loses its nullability (major).** The bound and its nullness are decided again at each place, either from the parameter of whatever type the wildcard currently sits in or from javac's mutable `WildcardType.bound`. They should be decided once, from the class in which the wildcard is written. F28 carries the shared fix. Findings F3, F4, F5, F6, F28, F29, F31.
2. **Thin tests for the supertype-inspection case (minor).** The tests that run a supertype-inspecting checker first use only a class with one type parameter, and they expect only silence. Findings F8, F9.
3. **The description is the first commit's message (minor).** It was written for the first of 21 commits and not rewritten for the final code. Findings F12, F13, F26, F27.
4. **Javadoc still describes bounds as they were resolved before the change (minor).** Findings F15, F16, F17.

## Findings

In the paths below, `main/` is `nullaway/src/main/java/com/uber/nullaway/generics/` and `test/` is `nullaway/src/test/java/com/uber/nullaway/jspecify/`.

- **F1 major** `main/GenericsUtils.java:284`: Checking an assignment of `N<String, ?>` now crashes the compiler with a `StackOverflowError` when the bound of `N`'s parameter is `N<@Nullable String, ?>`.
- **F2 major** `main/TypeSubstitutionUtils.java:506`: Dereferencing the result of a generic method is no longer reported when its type variable is inferred `@Nullable` and instantiated as a capture, as in `Collections.max(list, cmp).length()` on a `List<? extends @Nullable String>`.
- **F3 major** `main/GenericsUtils.java:276`: A wildcard's implicit bound loses its declared nullability when the declared bound mentions a type variable, so incompatible assignments are no longer reported.
- **F4 major** `main/GenericsUtils.java:130`: A capture passed on into another generic type takes its nullness from that type's parameter, so returning `List<T>` read from a `Holder<?>` as `List<? extends Object>` is now rejected.
- **F5 major** `main/GenericsUtils.java:224`: Generic method inference still reads the stale wildcard bound, so passing the `SeparatelyCompiledQueue<?>` of this change's own test to a generic method is still falsely reported. The base does the same, but the description claims the fix without this limit.
- **F28 major** `main/GenericsUtils.java:87`: The declared bound behind an implicit wildcard, and whether it is nullable, is decided separately at more than 20 places, so assignments, inference, member reads, and loops disagree about the same wildcard.
- **F29 major** `main/CheckIdenticalNullabilityVisitor.java:103`: Assigning `Child<?>` to `Parent<? extends Object>` is now rejected when only `Parent`'s type parameter is nullable, because the wildcard is captured after the type was converted to `Parent<?>`.
- **F30 major** `main/GenericsUtils.java:209`: A library model that annotates the bound of an unbounded wildcard in a return type no longer has any effect.
- **F31 major** `main/GenericsUtils.java:425`: A lambda or method reference passed for `Con<?>` gets a nullable parameter after another checker walks the supertypes of `Con<?>`. For a lambda, the head reports two false errors where the base reports one.
- **F6 minor** `main/GenericsUtils.java:235`: `? super Object` loses the nullable default bound of an unannotated class's type variable, so an incompatible assignment is no longer reported.
- **F8 minor** `main/GenericsUtils.java:118`: No test checks that a dependent formal bound survives javac's supertype inspection.
- **F9 minor** `test/BytecodeGenericsTests.java:23`: The type-inspection tests check only that a false error disappears, not that a stale bound no longer hides a real one.
- **F10 minor** `test/WildcardTests.java:1502`: `identicalLookingWildcardNestedInArrayErrorMessage` no longer tests the wildcard explanation for arrays, and no other test does.
- **F11 minor, question** `test/WildcardTests.java:1475`: Is it intended that `asFlux((Flow<?>) source)` reports nothing when `WarnOnGenericInferenceFailure` is off?
- **F12 minor** (description): The description does not say that the change also removes a false positive that needs no second checker: a wildcard whose formal bound depends on another type argument.
- **F13 minor, medium confidence** `main/GenericsUtils.java:95`: The description says capture conversion stays lazy, but the final code captures both types before any containment check, also for `? super` wildcards that never use the result.
- **F14 minor, medium confidence** (`CHANGELOG.md`): The user-visible fix has no entry under `Unreleased`.
- **F15 minor** `main/TypeSubstitutionUtils.java:498`: The `visitCapturedType` Javadoc still says that wildcard-aware checks ignore annotations directly on the captured type, but such an annotation now takes precedence.
- **F16 minor** `main/GenericsUtils.java:66`: `wildcardUpperBound` no longer documents that `WildcardType.bound` may be null or stale, although it still depends on that field.
- **F17 minor** `main/GenericsUtils.java:49`: The `effectiveWildcardUpperBound` Javadoc says a captured wildcard yields the wildcard's upper bound, but the method now returns the capture's own bound.
- **F18 minor** `main/GenericsUtils.java:167`: The `resolveEffectiveUpperBound` Javadoc states when a declaration formal applies without an example, and omits the fallback for a null formal.
- **F19 minor** `main/GenericsUtils.java:201`: "Use-site projection" and "declaration formal" are coined for a type-use annotation and a type parameter, and JLS 4.10.5 defines "projection" as something else.
- **F20 minor** `main/GenericsUtils.java:224`: The fallback to the `formalTypeVariable` argument for an implicit wildcard is unreachable, since every caller passes `null` for one.
- **F21 nit** `main/CheckIdenticalNullabilityVisitor.java:160`: The two upper-bound `@param` tags of `typeArgumentContainedBy` are wrong for captures and when wildcard handling is off.
- **F22 nit** `main/GenericsUtils.java:418`: `groundTypeArgument` now has two branches that make the same decision for a capture and for a direct wildcard.
- **F23 nit** `main/GenericsUtils.java:77`: Two comments say javac mutates the wildcard while computing an "unrelated" supertype, but the supertype is one of the inspected type itself.
- **F24 nit** `test/WildcardTests.java:1503`: The comment in the array test names `asFlux`, but the test calls `asFluxArray`.
- **F25 nit** `main/GenericsUtils.java:257`: "When that formal still describes the computed bound" does not say when `applyDeclarationUpperBoundNullabilityIfApplicable` applies anything, or what it returns otherwise.
- **F26 nit** (headline, held): "Avoid stale wildcard bounds after javac supertype inspection" names javac internals instead of the false `incompatible types` errors that the change removes.
- **F27 nit** (description, held): The description ends in a test inventory and two `Tests:` command lines that the diff and CI already show.

## Older than this change

These fail at the base too and do not affect the result.

- **F32 major, pre-existing** `main/GenericsChecks.java:1168`: An enhanced `for` loop over `SQ<?>` treats the elements as nullable, although `class SQ<E> extends ArrayList<E>` allows only non-null type arguments. Follow-up issue: not filed.
- **F7 minor, pre-existing** `main/GenericsChecks.java:555`: The incompatible-types message can name the wrong type variable: after another checker inspects the type, and where an earlier wildcard has a different bound that does not conflict. Follow-up issue: not filed.
- **F33 minor, pre-existing** `main/GenericsUtils.java:291`: The wildcard in `X<String>.In<?>` is treated as nullable when `In<U extends T>` is an inner class of `X<T extends @Nullable Object>`, although `T` is `String` here. Follow-up issue: not filed.
- **F34 minor, pre-existing** `main/GenericsChecks.java:3627`: Reading a value whose bound is `@NonNull T` is reported as `@Nullable` when `T` itself may be nullable. Follow-up issue: not filed.
- **F35 minor, pre-existing** `main/GenericsUtils.java:338`: A wildcard for `T extends @Nullable Number & @Nullable Serializable` is treated as non-null, so an unsafe assignment and an unsafe dereference are not reported. Follow-up issue: not filed.

This is a local review with no tracker, so no follow-up issues can be filed from here.

## Needed to complete the review

- **Issue #1840:** its text was not available, so whether its symptom matches `Fixes #1840` was judged from the commit message alone. If it reports a generic method call, F5 means it is not fixed.
- **JSpecify specification:** no copy was available, so the expected nullness of a substituted `@Nullable T` bound was judged from the base's behavior and the repository's own substitution code. A different rule there would change F3.
- **Other JDKs:** whether the reproducers behave the same on JDK 17 and 21 is not known.

## Files

The ledger has the evidence, reproducers, proposed fixes, and acceptance checks for every finding. The review's worktrees are removed and the checkout is unchanged.

Both files are in `/var/tmp/eval-247/tmp/tmp.WIBfW7vTp3/cache/adversarial-code-review/local-repo-808427ba/round-1-808427ba/`:
- `review.json`
- `ledger.md`
