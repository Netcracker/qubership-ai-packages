# Review ledger: Avoid stale wildcard bounds after javac supertype inspection

/var/tmp/eval-247/tmp/tmp.8xYqrixOHX/repo · revision 808427ba636e0b00dcebf8e7cc7dd9cc56870ef8

Result: REQUEST_CHANGES (5 major, 11 minor, 5 nit)
Axes run: correctness (single, profile medium; not read: 0 of 328 lines), change-reach (single, profile medium), tests (single, profile medium; not read: 0 of 518 lines), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), architecture (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 328 lines), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), result-fidelity (group-2, profile medium), telemetry (group-2, profile medium; not read: 12 of 328 lines, under the 200-line minimum of profile medium, shards/unread.md), performance (group-2, profile medium; not read: 19 of 328 lines, under the 200-line minimum of profile medium, shards/unread.md), simplicity (group-2, profile medium; not read: 12 of 328 lines, under the 200-line minimum of profile medium, shards/unread.md), measurements (coverage and mutation ran for :nullaway; PIT skipped the JUnit Jupiter tests of FrameworkTests; :test-java-lib has no tests), family-sweep (swept D1; root-cause finding F25); skipped: problem-fit (a bug fix; no claimed speed, memory, capacity, or usability benefit and no feature request), concurrency-lifecycle (no threads, locks, or resource ownership in the change), security (no trust boundary, input handling, secrets, or dependencies touched), formats (no hand-written format touched), helm-charts (no Helm chart), agent-instructions (no instruction or decision-record file changed); failed: none

## Class C3: Implicit wildcard bounds are computed from different inputs in different places

Root cause: No single place computes a wildcard's or capture's implicit bound from the type that declares it, so each reader depends on the view of the type it happens to hold (F25).

### F1 major: Declared bound nullability is dropped whenever substitution changes the bound's type, so `U extends @Nullable T` and unmarked bounds such as `E extends Comparable<E>` are treated as non-null (correctness,result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:276-278` · Confidence: high

- Problem: The result is both new false errors on legal assignments and incompatible assignments that are no longer reported.
- Evidence:
  - fact: Compiled at base e12c544 and at the head in JSpecify mode (`-XepOpt:NullAway:JSpecifyMode=true`, `JSpecifyExperimental=true`, `AnnotatedPackages=com.uber`): the results are those in the reproducer's comments. A non-dependent unmarked bound (`E extends Number`) is still reported at the head.
  - fact: GenericsUtils.java:276-278, `if (!state.getTypes().isSameType(upperBound, formalTypeVar.getUpperBound())) { return upperBound; }`, returns before both the restore of the declaration's annotation and the `upperBoundIsNullable` call.
  - inference: A library model that overrides the bound's nullability goes through the same skipped `upperBoundIsNullable` call.
- Reproducer:

  ```java
  @NullMarked
  class Test {
    static class Pair<T extends @Nullable Object, U extends @Nullable T> {}
    static void concrete(Pair<String, @Nullable String> p) {
      Pair<String, ?> w = p; // base: no error; head: incompatible types
    }
    static void wildcard(Pair<String, ?> p) {
      Pair<String, ? extends String> w = p; // base: error (U may be @Nullable); head: none
    }
    @NullUnmarked static class Node<T extends Comparable<T>> {}
    static void unmarked(Node<@Nullable String> n) {
      Node<?> w = n; // base: no error; head: incompatible types
    }
    @NullUnmarked static class USelf<E extends Comparable<E>> {}
    static void self(USelf<?> p) {
      USelf<? extends Object> w = p; // base: error; head: none
    }
    @NullUnmarked static class UList<T, V extends java.util.List<T>> {}
    static void list(UList<?, ?> p) {
      UList<?, ? extends Object> w = p; // base: error; head: none
    }
  }
  ```

- Proposed solution: One instance of the cause in F25; this fix is local to the helper and holds whether or not F25 is taken on. Nullability that the declaration itself gives the bound (an explicit annotation on a type-variable use, the unannotated default, a library model) has to survive substitution of type arguments inside that bound. Where the bound is a type variable with no nullness of its own (`U extends T`), the substituted argument keeps supplying it.
- Retest: The five assignments in the reproducer give the base result: no error for `concrete` and `unmarked`, `incompatible types` for `wildcard`, `self`, and `list`. Also, with `@NullUnmarked static class Q<K, V extends java.util.List<K>>`, assigning `Q<String, java.util.@Nullable List<String>>` to `Q<String, ?>` reports nothing (it reports an error at the head).

### F21 major: Assigning or passing a `Sub<?>` as its generic supertype now reports `incompatible types`, because the wildcard is given the supertype's bound instead of `Sub`'s (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:99-105` · Confidence: high

- Problem: It happens whenever the supertype's type variable has a `@Nullable` (or unmarked) bound and the subtype's has a non-null one. Code that compiled cleanly now gets an error.
- Evidence:
  - fact: In JSpecify mode with `-XepOpt:NullAway:JSpecifyExperimental=true` and `AnnotatedPackages=com.uber`, base e12c544 main sources against head 808427b: `Sup<? extends Object> t = s` and `take(s)` report nothing at base and `incompatible types: Sub<?> cannot be converted to Sup<? extends ...>` at head.
  - fact: CheckIdenticalNullabilityVisitor.java:101-105 calls `effectiveUpperBoundsForTypeArguments` on `rhsTypeAsSuper`, so GenericsUtils.java:112 capture-converts `Sup<?>`, and GenericsUtils.java:151-157 resolves the bound against `Sup`'s `F`.
  - fact: Passing `types.capture(rhsType)` to the `asSuper` call does not clear it: the bound is still resolved against `F` (GenericsUtils.java:276-295).
  - fact: With `Q<T extends @Nullable Object, U extends T> implements Src<U>`, `take(Q<String, ?>)` into `Src<? extends X>` also gains an `incompatible types` error at head.
  - fact: Re-run at both revisions: the direct-superclass assignment and argument pass at base and report at head; `Sub<?>` with a `SubN<E extends @Nullable Object>` reports at both, as it should. A `Sub2<?>` reaching `I<F extends @Nullable Object>` through two interfaces already reports at base, so the regression is the direct-superclass case.
  - inference: By JLS 5.1.10 `Sub<?>` captures `E` under `Sub`'s bound, which is non-null in `@NullMarked` code, so its supertype view is contained by `Sup<? extends Object>`.
- Reproducer:

  ```java
  @NullMarked
  class Test {
    static class Sup<F extends @Nullable Object> {}
    static class Sub<E> extends Sup<E> {}
    static <X> void take(Sup<? extends X> s) {}
    static void f(Sub<?> s) {
      Sup<? extends Object> t = s; // base: no error; head: incompatible types
      take(s); // base: no error; head: incompatible types
    }
  }
  ```

- Proposed solution: F25 carries the fix: the bound of the `Sub` wildcard is computed from `Sub` before the value is viewed as `Sup`. If F25 is deferred, this regression is not deferred with it: where the right-hand type was converted to a supertype, the change stops taking the implicit bound from the supertype's type variable and keeps the result the base gives.
- Retest: Both statements report nothing, also with an interface between `Sub` and `Sup`; a `SubN<E extends @Nullable Object>` argument still reports for `Sup<? extends Object>`.

### F22 major: A library model's `@Nullable` on the implicit bound of a `?` is ignored by assignment checks, so an incompatible assignment is no longer reported (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:141-143` · Confidence: high

- Problem: The model is still honoured when a value is read, so the same type is nullable on dereference and non-null on assignment.
- Evidence:
  - fact: In JSpecify mode with `-XepOpt:NullAway:JSpecifyExperimental=true` and `AnnotatedPackages=com.uber`, base e12c544 main sources against head 808427b, with a `@NullMarked` library class `M<T>` whose `M<?> make()` has a model `@Nullable` at `TYPE_ARGUMENT 0, WILDCARD_BOUND 0`: `M<? extends Object> x = M.make()` reports `incompatible types` at base and nothing at head; `M.make().get().toString()` reports at both.
  - fact: AddAnnotationToNestedTypeVisitor.java:104-116 and :151-159 store that annotation on a detached copy of the formal in `WildcardType.bound`. GenericsUtils.java:112 and :143 capture-convert the containing type instead, and resolve against the class's own type variable (:131, :153), so the copy is not read.
  - inference: Other annotations NullAway restores onto `wildcard.bound` (TypeSubstitutionUtils.java:426, :560) would be dropped the same way for this comparison.
  - fact: Re-run with a `@NullMarked` class added to `test-java-lib` and a model added to `TestLibraryModels`: both the assignment and passing `M.make()` to an `M<? extends Object>` parameter report at base and not at head; the dereference of `get()` reports at both.
  - fact: The model generator records `WILDCARD_BOUND` only for an explicit bound (CreateNestedAnnotationInfoVisitor.java), so a model on a bare `?` is a hand-written one, which AddAnnotationToNestedTypeVisitor handles in its `UNBOUND` branch.
- Reproducer:

  ```java
  // @NullMarked library class: class M<T> { static M<?> make(); T get(); }
  // library model: make() return, TYPE_ARGUMENT 0 / WILDCARD_BOUND 0 is @Nullable
  static void f() {
    M<? extends Object> x = M.make(); // base: incompatible types; head: nothing
  }
  ```

- Proposed solution: F25 carries the fix. If F25 is deferred, the change stops replacing a wildcard bound that carries an annotation NullAway added with the capture-converted bound.
- Retest: A test with such a model expects `incompatible types` on the assignment and on passing `M.make()` to an `M<? extends Object>` parameter.

### F25 major: Implicit upper-bound nullness of a wildcard or capture is handled in 23 places from different inputs, which disagree for supertype views, dependent bounds, library models, and javac's mutable `bound` field (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:87-88` · Confidence: high

- Problem: Some readers use `wildcard.bound`, some the formal of whatever type the value is currently viewed as, and some capture-convert the containing type, so each correction holds on one path only and the same value can be nullable on read and non-null on assignment.
- Evidence:
  - fact: Wrong results were reproduced for a `Sub<?>` viewed as its supertype (head only), a library model on `?` (head only), an inherited or dependent-bound method result, an enhanced `for`, and generic method inference (base and head).
  - fact: GenericsUtils.java:52-55 and :229 read `WildcardType.bound`; :112 and :153 use the containing type's formal; TypeSubstitutionUtils.java:403-427 and :526-561 and AddAnnotationToNestedTypeVisitor.java:112 and :155 write nullness into the formal behind `bound`.
- Reproducer:

  ```java
  @NullMarked
  class Test {
    static class Sup<F extends @Nullable Object> { F get() { throw new RuntimeException(); } }
    static class Sub<E> extends Sup<E> {}
    static void f(Sub<?> s) {
      s.get().toString(); // base and head: error; expected: none
      Sup<? extends Object> t = s; // base: none; head: error; expected: none
    }
  }
  ```

- Proposed solution: One component in `GenericsUtils` computes the bound from the type that declares the wildcard (type arguments substituted; explicit annotations, unmarked defaults, and library models applied; an intersection nullable when every component is), before any `asSuper` or `memberType` view, and NullAway carries the result with the wildcard or capture instead of rereading javac's mutable `bound`. This does not by itself restore the lost dereference reports of F2, which concern an inferred `@Nullable` (TypeSubstitutionUtils.java:502-567). Sites: nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:49, nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:67, nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:87, nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:183, nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:270, nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:313, nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:416, nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:64-71, nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:101-105, nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:243, nullaway/src/main/java/com/uber/nullaway/generics/ConstraintSolverImpl.java:252-255, nullaway/src/main/java/com/uber/nullaway/generics/ConstraintSolverImpl.java:286-288, nullaway/src/main/java/com/uber/nullaway/generics/ConstraintSolverImpl.java:297-302, nullaway/src/main/java/com/uber/nullaway/generics/ConstraintSolverImpl.java:443, nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:518-519, nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1147-1170, nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2909-2922, nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3566-3584, nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3625-3634, nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:394-434, nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:502-567, nullaway/src/main/java/com/uber/nullaway/librarymodel/AddAnnotationToNestedTypeVisitor.java:92-125, nullaway/src/main/java/com/uber/nullaway/librarymodel/AddAnnotationToNestedTypeVisitor.java:138-168.
- Retest: Read, assignment, argument passing, inference, and enhanced `for` give the same nullness for the element of a `Sub<?>`, a `Box<String, ?>` with `U extends T`, and a modelled `?`.

## Findings without a class

### F2 major: Dereferencing a value typed as a capture with a nullable bound, such as `pick(s).toString()` or an inferred lambda parameter, is no longer reported (correctness,result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:503-517` · Confidence: high

- Problem: Code that can throw a NullPointerException is now accepted, with no other checker involved. `sink(pick(s))` and `return pick(s)` are still reported, so the same value is nullable in one use and not in another. No test covers the lost diagnostics.
- Evidence:
  - fact: Compiled at base and head in JSpecify mode (`-XepOpt:NullAway:JSpecifyMode=true`, `JSpecifyExperimental=true`, `AnnotatedPackages=com.uber`): the diagnostics in the reproducer's comments appear at base only. The same holds for `pick(s).toString()` with `NSrc<? extends @Nullable String>` and for `id(s).toString()` with `<X extends @Nullable Object> X id(NSrc<X> s)`.
  - fact: At the head with `getDirectSyntheticNullnessAnnotation(other)` at TypeSubstitutionUtils.java:504 reading `t` instead, which disables the new branch, the diagnostics come back. In `:nullaway:test` only `capturedTypeAtNullUnmarkedBoundary` then fails, on its message printing `Foo<@Nullable capture of ?>`.
  - inference: The synthetic `@Nullable` now sits on the capture's upper bound, while the dereference check appears to read only the annotation directly on the capture.
- Reproducer:

  ```java
  @NullMarked
  class Test {
    static class NSrc<E extends @Nullable Object> {}
    static <X extends @Nullable Object> X pick(NSrc<? extends X> s) { throw new RuntimeException(); }
    static class Box<T extends @Nullable Object> {}
    static <T extends @Nullable Object> void use(Box<T> b, java.util.function.Consumer<T> c) {}
    static void f(NSrc<?> s, Box<?> box, Box<? extends @Nullable String> sbox) {
      pick(s).toString(); // base: dereferenced expression is @Nullable; head: nothing
      var x = pick(s);
      x.toString(); // base: error; head: nothing
      use(box, y -> y.hashCode()); // base: error; head: nothing
      use(sbox, y -> y.hashCode()); // base: error; head: nothing
    }
  }
  ```

- Proposed solution: A value that NullAway infers as `@Nullable` has to be treated as nullable where it is dereferenced: either the nullability stays visible to the dereference check, or that check reads a capture's upper bound. The new tests for inferred captures should keep passing.
- Retest: A test expects a dereference error on each of the four uses in the reproducer and on `id(s).toString()`, and passes.

### F5 minor: The two rewritten `inference failure` tests pass on the base code, so they do not check that the second `incompatible types` diagnostic is gone (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java:1475-1478` · Confidence: high

- Problem: `Diagnostic contains` accepts further diagnostics on the line, so a returning duplicate report would fail neither test. `identicalLookingWildcardNestedInArrayErrorMessage` also no longer checks a message about identical-looking wildcards, which its name promises.
- Evidence:
  - fact: With the base main sources and the head's tests, both tests pass.
  - fact: At base, the statement in the first test gets both `inference failure: type variable V is constrained to be @Nullable` and `incompatible types: Flux<capture of ?> cannot be converted to Flux<?>`; at the head only the first.
- Proposed solution: Make each test fail when a second diagnostic is emitted for the statement, and rename the array test or give it an input that still produces the identical-looking message.
- Retest: Each of the two tests fails on the base main sources, where the extra `incompatible types` diagnostic is emitted.

### F6 minor: No test covers a `? super` wildcard after the type inspection, a case the change also fixes (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/BytecodeGenericsTests.java:23-38` · Confidence: high

- Problem: A lower-bounded wildcard takes its upper bound from the formal too, but both new bytecode tests use `?`, so a fix that handled only unbounded wildcards would pass them.
- Evidence:
  - fact: With the inspecting checker, this input reports `incompatible types` at base and nothing at the head.
- Reproducer:

  ```java
  // under makeTypeInspectionHelper()
  package com.uber;
  import com.uber.lib.generics.SeparatelyCompiledQueue;
  class Test {
    static long producerIndex(SeparatelyCompiledQueue<? super String> queue) {
      // base: incompatible types; head: no diagnostic
      return SeparatelyCompiledQueue.producerIndex(queue);
    }
  }
  ```

- Retest: A test with a `? super` argument under the inspecting checker expects no diagnostic and fails on the base main sources.

### F7 minor: No test depends on the type variables recorded for dependent captures (`captureToFormalTypeVar`) (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:119-126` · Confidence: medium

- Problem: For `Pair<T, U extends T>` the map gives the capture behind `U`'s bound the containing type's formal instead of the mutable `wildcard.bound`, the defect this change fixes. A regression there would pass CI.
- Evidence:
  - fact: With the `captureToFormalTypeVar.put(...)` call deleted, all of `:nullaway:test` passes at the head.
  - fact: `unboundedWildcardUsesSubstitutedDependentFormalBound` does not run the type inspection, so its captures carry no stale bound.
  - inference: An input where a dependent capture's `wildcard.bound` differs from the containing type's formal would reach the map; none is known yet.
- Proposed solution: A case where the backing wildcard's bound of a dependent capture differs from the containing type's formal, for example after the inspecting checker has run, and the diagnostic depends on which is read.
- Retest: A test exists that fails when `captureToFormalTypeVar` is left empty, or the map is gone with no change in diagnostics for a stale dependent bound.

### F8 minor: No test fails when an explicit annotation on a capture stops taking precedence over its declared bound (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:201-208` · Confidence: medium

- Problem: The commit message says explicit nullness restored during substitution is preserved, yet this branch can be disabled with the whole suite green.
- Evidence:
  - fact: With `captureHasDirectNullnessAnnotation` forced to `false` at GenericsUtils.java:203, all of `:nullaway:test` passes at the head.
  - fact: Commit 9b9d489: "while preserving explicit nullness restored during type substitution".
- Proposed solution: A case where a capture carries a direct `@Nullable` or `@NonNull` annotation and the diagnostic differs from what the capture's and the declared bounds alone give. If no input can observe it, remove the branch.
- Retest: A test exists that passes at the fixed head and fails with the flag forced to `false`, or the branch is gone.

### F9 minor: Nothing says that `extends AbstractQueue<E>` is what makes the regression tests able to fail, and removing it from this "minimal" type makes them pass without the fix (comments)

`test-java-lib/src/main/java/com/uber/lib/generics/SeparatelyCompiledQueue.java:5-6` · Confidence: high

- Problem: Someone simplifying the fixture would silently disable both bytecode tests.
- Evidence:
  - fact: With the base main sources, `unboundedWildcardWithNonNullFormalBoundAfterTypeInspection` and `capturedUnboundedWildcardAfterBackingWildcardTypeInspection` fail; with `extends AbstractQueue<E>` also deleted from the fixture, all of `BytecodeGenericsTests` passes.
  - inference: The stale bound has to come from a supertype formal that NullAway treats as `@Nullable`, here the unannotated JDK's.
- Proposed solution: Say in the class Javadoc that the unannotated JDK supertype is required, and why.
- Retest: The fixture's comment names the supertype as required for the tests to reproduce the stale bound, or the tests fail on the base sources without relying on an unexplained supertype.

### F14 minor: `groundTypeArgument` now repeats the capture and wildcard dispatch that `asWildcard` and `effectiveWildcardUpperBound` already do (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:416-434` · Confidence: high

- Evidence:
  - fact: Both branches return `castToNonNull(...getSuperBound())` for `super` and otherwise what `effectiveWildcardUpperBound` returns; a capture with a null `wildcard` returns `typeArgument`, as a null `asWildcard` does.
  - fact: With the suggestion applied, `:nullaway:test` passes.
- Suggestion:

  ```java
    private static Type groundTypeArgument(
        Type typeArgument, VisitorState state, Config config, Handler handler) {
      WildcardType wildcardType = asWildcard(typeArgument);
      if (wildcardType == null) {
        return typeArgument;
      }
      if (wildcardType.kind == BoundKind.SUPER) {
        return castToNonNull(wildcardType.getSuperBound());
      }
      return effectiveWildcardUpperBound(typeArgument, state, config, handler);
    }
  ```

- Retest: `groundTypeArgument` has one `super` branch and the existing tests pass.

### F15 minor: Does this repository add a `CHANGELOG.md` entry with each fix? If so, this user-visible fix has none under Unreleased (question) (change-description)

no line · Confidence: medium

- Evidence:
  - fact: `CHANGELOG.md` has an Unreleased section with per-change entries (#1787, #1815), and the diff does not touch the file.
  - inference: Whether entries are added per pull request or at release could not be checked in the shallow clone.
- Proposed solution: If entries come with each change: an entry under Unreleased that names the false error and its trigger, with the PR number.
- Retest: Either `CHANGELOG.md` Unreleased has an entry for this fix, or the maintainer says entries are written at release.

### F18 nit: `effectiveWildcardUpperBound` looks up `capturedType.wildcard.bound` although `resolveEffectiveUpperBound` already falls back to it when passed `null` (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:51-56` · Confidence: high

- Evidence:
  - fact: GenericsUtils.java:209-213 assigns `capturedType.wildcard.bound` when `formalTypeVariable` is null, and the `extends` branch does not read it.
  - fact: With the suggestion applied, `:nullaway:test` passes.
- Suggestion:

  ```java
      if (typeArg instanceof CapturedType capturedType) {
        return resolveEffectiveUpperBound(capturedType, null, Map.of(), state, config, handler);
      }
  ```

- Retest: The formal is looked up from `wildcard.bound` in one place.

## Class C1: Javadocs do not match how captures are now resolved

Root cause: The new resolution takes a capture's own bound and its direct annotation, while the Javadocs around it still describe captures as wildcards or state the earlier rule.

### F10 minor: The Javadoc of `effectiveWildcardUpperBound` still says a captured wildcard yields the wildcard's upper bound, but it now resolves the capture's own upper bound (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:48-49` · Confidence: high

- Problem: A maintainer who trusts it can replace the capture branch with `wildcardUpperBound(capture.wildcard)`, which reads the mutable `bound` field and drops the capture's bound.
- Evidence:
  - fact: GenericsUtils.java:46: "For wildcards and captured wildcards, returns the wildcard's upper bound".
  - fact: GenericsUtils.java:51-55 sends a `CapturedType` to `resolveEffectiveUpperBound`, which starts from `capturedType.getUpperBound()`.
- Proposed solution: Say that a capture resolves from its own upper bound, with the backing `extends` bound or the type variable supplying nullability.
- Retest: The Javadoc matches the capture branch.

### F11 minor: The new `lhsUpperBound` and `rhsUpperBound` parameters are documented as "the upper bound", with the argument "itself if not a wildcard", which is wrong for a captured argument (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:160-163` · Confidence: high

- Problem: A captured type is not a `WildcardType`, yet the value passed for it is its resolved upper bound, not the capture. The value is also NullAway's effective bound, which can carry a synthetic `@Nullable`.
- Evidence:
  - fact: `GenericsUtils.effectiveUpperBoundsForTypeArguments` sends a `CapturedType` argument through `resolveEffectiveUpperBound`, so its entry is not the argument itself.
- Proposed solution: Call them effective upper bounds, link `GenericsUtils#effectiveUpperBoundsForTypeArguments`, and say "neither a wildcard nor a capture".
- Retest: The parameter docs give the right value for a captured argument.

### F12 minor: The `visitCapturedType` Javadoc says wildcard-aware checks use formal bounds rather than annotations on the capture, but the new bound resolution gives a direct capture annotation precedence (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:497-499` (outside the diff) · Confidence: high

- Problem: The two comments give opposite rules for the same annotation, so a maintainer may drop the direct annotation as unused.
- Evidence:
  - fact: TypeSubstitutionUtils.java:498-499: "Wildcard-aware checks use these bounds rather than annotations directly on the captured type."
  - fact: GenericsUtils.java:201-207: "An explicit annotation on the capture is a use-site projection and takes precedence", and the annotation is restored onto the returned bound.
- Proposed solution: State that a direct annotation on an unbounded or `super` capture takes precedence over the implicit bound.
- Retest: The Javadoc and `resolveEffectiveUpperBound` state the same precedence.

## Class C2: New comments coin their own terms

Root cause: The added comments name existing javac, JLS, and codebase concepts with new words that are not defined.

### F13 minor: The new comments call a capture's upper bound its "structural" bound, a term the code never defines and that neither the JLS nor javac uses (naive-reader,vocabulary)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:75-79` · Confidence: high

- Problem: A reader cannot tell whether it means the bound javac stored on the capture, before NullAway applies nullability, or something else.
- Evidence:
  - fact: The term appears at GenericsUtils.java:78, 133, 165, 167, 169, 195, 202 and TypeSubstitutionUtils.java:487, 509.
  - inference: JLS 5.1.10 speaks of the capture variable's upper bound (not checked against the text here); javac reads it with `CapturedType.getUpperBound()`.
- Proposed solution: Say "the capture's upper bound" (or `CapturedType#getUpperBound()`), naming the backing wildcard's bound where the contrast matters. This Javadoc should also say what an explicit `? extends S` argument yields.
- Retest: No added comment uses "structural" for a capture's upper bound without defining it, and this Javadoc says what an explicit `? extends S` argument yields.

### F16 nit: "Declaration formal" is a new name for what the code and the JLS call a type variable or type parameter (vocabulary)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:174-176` · Confidence: high

- Problem: In `CheckIdenticalNullabilityVisitor`, "formal" already means the left-hand type argument, so the new noun is easy to misread.
- Evidence:
  - fact: GenericsUtils.java:133-134, 168, 174, 176, 210, 225, 257 use "declaration formal", "containing-type formal", or "backing formal" for a `Type.TypeVar`.
- Proposed solution: Write "type variable" or "type parameter".
- Retest: The added comments name a `Type.TypeVar` as a type variable or type parameter.

### F17 nit: "Use-site projection" reads as use-site variance to a Java or Kotlin reader, not as a nullness annotation on a type-variable use (vocabulary)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:201-202` · Confidence: high

- Evidence:
  - fact: GenericsUtils.java:201 and TypeSubstitutionUtils.java:509 use "use-site projection" for an explicit annotation.
  - inference: Kotlin uses "type projection" for use-site variance.
- Proposed solution: Say "an explicit annotation on the type-variable use".
- Retest: The comments do not call a nullness annotation a projection.

## Held until the code is settled

### F19 nit: The title names javac's internal mechanism instead of the user-visible effect, a false incompatibility error when another Error Prone checker runs (change-description)

no line · Confidence: high

- Evidence:
  - fact: Title: `Avoid stale wildcard bounds after javac supertype inspection`.
- Proposed solution: For example: `Fix false wildcard incompatibility errors when other Error Prone checks run`.
- Retest: The title names the effect a NullAway user observes.

### F20 nit: The description ends with two `Tests:` command lines that the squash merge would copy into the commit body (change-description)

no line · Confidence: high

- Evidence:
  - fact: Commit 9b9d489 has `Tests: ./gradlew :nullaway:test --tests ...` and `Tests: ./gradlew :nullaway:buildWithNullAway`.
- Proposed solution: Drop them.
- Retest: The squash message has no `Tests:` command lines.

## Older than this change

### F3 major, pre-existing: Generic method inference still takes a wildcard's implicit bound from javac's `WildcardType.bound`, so passing a `Q<?>` or a `Q<String, ?>` to a generic method reports a false inference failure (correctness,architecture,intent-scope)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:67-70` · Confidence: high

- Problem: No third-party checker is needed where NullAway's own `asSuper` call maps `Q<?>` to a supertype through an unannotated JDK class, or where the bound depends on another type argument (`U extends T`). With an inspecting checker, whether the code compiles also depends on which other checkers ran.
- Evidence:
  - fact: Both calls report the failure at base and at the head with the inspecting checker, and neither reports without it. The same holds for `take(q)` and `pick(q).toString()` on a `Q<?>` with `Q<E> extends AbstractQueue<E>`.
  - fact: GenericsUtils.java:53 and :226 take the formal from `wildcard.bound`. `ConstraintSolverImpl` (lines 253-301) and `GenericsChecks.wildcardBoundMismatch` call these paths.
  - inference: The commit message limits the new computation to "when wildcard containment needs an implicit upper bound", so inference is not read as claimed. If issue #1840, whose text was not available, reports this path, this change owes the fix.
  - fact: Without any other checker, `take(q)` on a `Q<?>` with `Q<E> extends AbstractCollection<E>` and `<X> void take(Collection<? extends X> c)` reports `inference failure: type variable X is constrained to be @Nullable` at base and head.
  - fact: Likewise `take(p)` on a `Q<String, ?>` with `Q<T extends @Nullable Object, U extends T> implements Src<U>` and `<X> void take(Src<? extends X> s)`, at base and head; on a `Q<@Nullable String, ?>` it is reported too, correctly.
- Reproducer:

  ```java
  // SeparatelyCompiledQueue is read from bytecode; TypeInspectionChecker runs before NullAway
  class Test {
    static <T> void take(SeparatelyCompiledQueue<? extends T> q) {}
    static <T> long gen(SeparatelyCompiledQueue<T> q) { return 0; }
    static long f(SeparatelyCompiledQueue<?> queue) {
      take(queue); // current: inference failure: type variable T is constrained to be @Nullable; expected: none
      return gen(queue); // current: the same failure; expected: none
    }
  }
  ```

- Proposed solution: Every reader of a wildcard's implicit upper bound, inference included, gets it from the containing parameterized type, with its type arguments substituted, or from a value carried with the wildcard, which javac's rewrite of `WildcardType.bound` does not change. Where the solver holds only the bare wildcard or capture, that context has to be passed to it.
- Retest: `take(queue)`, `gen(queue)`, and `pick(q).toString()` on a `Q<?>` report nothing with the inspecting checker running first; without it, `take(q)` on the `AbstractCollection` subclass and `take(p)` on the dependent `Q<String, ?>` report no inference failure, while `Q<@Nullable String, ?>` still does.
- Disposition: follow_up
- Follow-up: not filed

### F4 major, pre-existing: An enhanced `for` over a `Q<?>` reads a bound that NullAway's own `asSuper` call rewrote, or an unsubstituted dependent bound, and reports the element as `@Nullable` (change-reach)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1158-1169` (outside the diff) · Confidence: high

- Problem: Dereferencing an element is a false error where `Q<E>` with a non-null `E` reaches `Iterable` through an unannotated JDK class, or where the element type is a `U extends T` with a non-null `T`. No third-party checker is needed.
- Evidence:
  - fact: The error is reported at base and at the head, also for `Q<? super String>`, and not for `Q<? extends Object>`.
  - fact: With `state.getTypes().capture(expressionType)` passed to this `asSuper` call, the errors for `Q<?>` and `Q<? super String>` go away and a `Q<?>` with `E extends @Nullable Object` is still reported. A loop over `q` in `<T extends Q<?>> void tv(T q)` is still reported.
  - inference: `asSuper` substitutes the supertype's formal into the shared `WildcardType.bound`, which `effectiveWildcardUpperBound` then reads.
  - fact: `o.toString()` over an `It<String, ?>` with `It<T extends @Nullable Object, U extends T> implements Iterable<U>` is reported at base and head, and still is with `state.getTypes().capture(expressionType)` passed to the `asSuper` call at GenericsChecks.java:1161.
- Reproducer:

  ```java
  @NullMarked
  class Test {
    static abstract class Q<E> extends java.util.AbstractCollection<E> {}
    static void direct(Q<?> q) {
      for (Object o : q) {
        o.toString(); // current: dereferenced expression 'o' is @Nullable; expected: none
      }
    }
  }
  ```

- Proposed solution: Take the element bound from the iterated type's own declaration, with its type arguments substituted, before it is viewed as `Iterable`. Capturing `expressionType` covers neither the `T extends Q<?>` receiver nor the dependent bound.
- Retest: Dereferencing loop variables over `Q<?>`, `Q<? super String>`, a `T extends Q<?>`, and the `It<String, ?>` above reports nothing; over an `N<?>` with `N<E extends @Nullable Object> extends AbstractCollection<E>` it still reports.
- Disposition: follow_up
- Follow-up: not filed

### F23 major, pre-existing: A method result read through `Sub<?>` or through a dependent bound (`U extends T`) is reported as `@Nullable` although the receiver's declared bound makes it non-null (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2915-2922` (outside the diff) · Confidence: high

- Problem: Dereferencing the result is a false error.
- Evidence:
  - fact: In JSpecify mode with `-XepOpt:NullAway:JSpecifyExperimental=true` and `AnnotatedPackages=com.uber`, base e12c544 main sources against head 808427b: `s.get()` on a `Sub<?>` with `Sub<E> extends Sup<E>`, `Sup<F extends @Nullable Object>`, and `b.get()` on a `Box<String, ?>` with `Box<T extends @Nullable Object, U extends T>`, are both reported at base and at head.
  - fact: GenericsChecks.java:2917-2922 takes the return type from `memberType(enclosingType, method)` and passes it to `getTypeNullnessForRead`, which at :3631-3634 calls `effectiveWildcardUpperBound` without the containing type and then follows a type variable's upper bound.
  - inference: For `Sub<?>`, viewing the receiver as `Sup<?>` gives the wildcard `Sup`'s `F`; for `Box<String, ?>`, the bound stays `T` instead of `String`.
  - fact: Re-run at base and head with the same results; `b.get()` on a `Box<?, ?>` and on a `Box<@Nullable String, ?>` is reported at both, as it should be.
- Reproducer:

  ```java
  @NullMarked
  class Test {
    static class Sup<F extends @Nullable Object> { F get() { throw new RuntimeException(); } }
    static class Sub<E> extends Sup<E> {}
    static class Box<T extends @Nullable Object, U extends T> { U get() { throw new RuntimeException(); } }
    static void f(Sub<?> s, Box<String, ?> b) {
      s.get().toString(); // current: dereferenced expression is @Nullable; expected: none
      b.get().toString(); // current: dereferenced expression is @Nullable; expected: none
    }
  }
  ```

- Proposed solution: The bound of the receiver's wildcard has to be computed from the receiver's own type, with its type arguments substituted, before the member type is taken.
- Retest: Neither dereference is reported; `b.get()` on a `Box<?, ?>` and on a `Box<@Nullable String, ?>` still is.
- Disposition: follow_up
- Follow-up: not filed

### F24 major, pre-existing: A declared intersection bound whose components are all `@Nullable` is treated as non-null, so dereferencing a `Foo<?>` element is not reported (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:338-348` (outside the diff) · Confidence: medium

- Problem: A possible NullPointerException is accepted, and `Foo<?>` converts to `Foo<? extends Object>`.
- Evidence:
  - fact: At base and head, `f.get().toString()` and `Foo<? extends Object> x = f` report nothing for `Foo<E extends @Nullable Number & java.io.@Nullable Serializable>`; `e.toString()` on a method's `E` with that bound reports nothing either.
  - fact: GenericsUtils.java:338-348 reads annotations only on the bound itself and follows only a type-variable bound, not the components of an intersection.
  - inference: JSpecify treats an intersection as nullable when every component is; the specification text was not available to check.
  - fact: Re-run at base and head: no diagnostic for `f.get().toString()` on `Foo<?>` or `Foo<? super Integer>`, for `Foo<? extends Object> x = f`, or for `e.toString()` on the method's `E`.
- Reproducer:

  ```java
  @NullMarked
  class Test {
    static class Foo<E extends @Nullable Number & java.io.@Nullable Serializable> { E get() { throw new RuntimeException(); } }
    static void f(Foo<?> f) {
      f.get().toString(); // current: nothing; expected: dereferenced expression is @Nullable
    }
  }
  ```

- Proposed solution: `upperBoundIsNullable` treats an intersection bound as nullable when every component is.
- Retest: The dereference is reported, and so is one on a `Foo<? super Integer>`; with one component non-null it is not.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- The text of issue #1840 is not available: the fix was judged against the commit messages, so a case the reporter hit on a path the messages do not describe may be unchecked.
