# Review ledger: Avoid stale wildcard bounds after javac supertype inspection

/var/tmp/eval-247/tmp/tmp.WIBfW7vTp3/repo · revision 808427ba636e0b00dcebf8e7cc7dd9cc56870ef8

Result: REQUEST_CHANGES (9 major, 14 minor, 7 nit)
Axes run: correctness (single, profile medium; not read: 0 of 328 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 518 lines (0%), scanned only: 0, shards/unread.md), change-description (single, profile medium), naive-reader (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-1, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 328 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 328 lines (0%), scanned only: 0, shards/unread.md), result-fidelity (group-2, profile medium), measurements (diff coverage and mutation of :nullaway: 124 of 129 changed lines executed, 80 of 115 mutants killed), family-sweep (FAM1 (nullness of an implicit wildcard bound) and FAM2 (formal type variable behind a wildcard) swept; root-cause finding of both: F28); skipped: problem-fit (a false-positive fix; no claim of speed, memory, capacity, or usability, and no feature request), concurrency-lifecycle (no threads, locks, shutdown, or resource ownership changed), security (no trust boundary, input handling, secret, or dependency changed), reliability (no timeout, retry, limit, or resumable work changed), telemetry (no log record, metric, or error text added or changed), formats (no hand-written format changed), helm-charts (no Helm chart changed), agent-instructions (no instruction file or decision record changed); failed: none
Not checked: The change was run only on the default test JDK (25), so its behavior on JDK 17 and 21, where javac may record wildcard bounds from bytecode differently, went unchecked; The effect of library models on wildcard bounds in parameter types is undecided, because the probes gave no diagnostic at either revision

## Class C1: The declared bound of an implicit wildcard is looked up in the wrong place or loses its nullability

Root cause: F28: the bound and its nullness are decided again at each place, from the parameter of whatever type the wildcard currently sits in or from javac's mutable `WildcardType.bound`, instead of once from the class in which the wildcard is written.

### F3 major: A wildcard's implicit bound loses its declared nullability when the declared bound mentions a type variable, so incompatible assignments are no longer reported (correctness,architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:276-278` · Confidence: high

- Problem: This is a regression. Capture conversion substitutes the type variable, the result is no longer the same type as the declared bound, and the early return drops the declared nullability. It affects an explicit `V extends @Nullable T` and bounds such as `E extends Enum<E>` in unannotated or `@NullUnmarked` classes. Annotations nested in the declared bound are lost as well, which gives false errors.
- Evidence:
  - fact: Base: `incompatible types: P<String, ?> cannot be converted to P<String, ? extends String>` and `incompatible types: F<?> cannot be converted to F<? extends Object>` for the reproducer. Head: neither (a `CompilationTestHelper` case with `JSpecifyJavacConfig.withJSpecifyModeArgs`, run with `./gradlew --offline :nullaway:test --tests ...` on both revisions).
  - fact: The head contradicts itself: for the same `P`, `p.get().toString()` with `V get()` on `P<String, ?>` is still reported as `dereferenced expression 'p.get()' is @Nullable`.
  - fact: Two mirror cases give a false error on both revisions: `P<@Nullable String, ?>` assigned to `P<@Nullable String, ? extends String>` for `V extends @NonNull T`, and `Lst<String, ?>` assigned to `Lst<String, ? extends List<@Nullable String>>` for `Lst<T, U extends List<@Nullable T>>`.
  - fact: JDK 21 `com.sun.tools.javac.code.Types.Subst.visitTypeVar` returns `to.head.withTypeVar(t)`: the replacement carries none of the annotations of `t`.
  - fact: A capture is affected too: `P<String, ? extends String> q = id(p)` with `static <Z extends @Nullable Object> Z id(Z z)` is reported by the base and not by the head. It stopped being reported with commit ce51d0c.
  - inference: The library-model override in `upperBoundIsNullable` is skipped by the same early return.
- Reproducer:

  ```java
  static class P<T extends @Nullable Object, V extends @Nullable T> {}
  @NullUnmarked static class F<E extends Enum<E>> {}

  static void m(P<String, ?> p, F<?> f) {
    // expected on both lines, and reported by the base: incompatible types
    // current: no diagnostic
    P<String, ? extends String> p2 = p;
    F<? extends Object> f2 = f;
  }
  ```

- Proposed solution: Fixed by F28: the declared bound is then computed with the captured arguments substituted and its own annotations kept at every depth, instead of being dropped when its Java type changes. Comparing erasures would cover `Enum<E>` but not `@Nullable T`, and a branch for a bound that is directly an annotated type variable would miss `List<@Nullable T>`. If F28 is deferred, take out the early return's decision for bounds that mention a type variable, so that both assignments are reported as before the change.
- Retest: Both assignments in the reproducer are reported. Neighbors that also fail at the reviewed head: `@NullUnmarked class Q<T, V extends List<T>>` with `Q<String, ?>` assigned to `Q<String, ? extends Object>` must be reported, `P<String, ?>` passed through `static <Z extends @Nullable Object> Z id(Z z)` and assigned to `P<String, ? extends String>` must be reported, and `Lst<T, U extends List<@Nullable T>>` with `Lst<String, ?>` assigned to `Lst<String, ? extends List<@Nullable String>>` must not.
- Introduced by: 9b9d489a27c61bc0c1aa99627f6e8e181250d20c

### F4 major: A capture passed on into another generic type takes its nullness from that type's parameter, so returning `List<T>` read from a `Holder<?>` as `List<? extends Object>` is now rejected (tests,correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:130-135` · Confidence: high

- Problem: This is a regression in both directions. The capture belongs to `Holder.T`, whose bound is non-null, but the code asks `List.E`. In the opposite case, a nullable capture inside a type with a non-null parameter is no longer reported. A `@NonNull` on the use of the type variable is ignored in the same way, although the comment at GenericsUtils.java:201-202 says that it takes precedence.
- Evidence:
  - fact: Head: `incompatible types: List<capture of ?> cannot be converted to List<? extends Object>` for `m`, `incompatible types: Foo<capture of ?> cannot be converted to Foo<? extends Object>` for `annotated`, and nothing for `unmarked`. Base: nothing for `m` and `annotated`, and `incompatible types: NFoo<capture of ?> cannot be converted to NFoo<? extends Object>` for `unmarked` (a `CompilationTestHelper` case with `JSpecifyJavacConfig.withJSpecifyModeArgs`, run with `./gradlew --offline :nullaway:test --tests ...` on both revisions).
  - fact: The false error also appears when the value comes from a field, is passed as an argument, is assigned to a local variable, or is an array `Foo<T>[]`, for `Holder<? super String>`, and for `H<N extends Number> { NB<N> v(); }` returned as `NB<? extends Number>` with `NB<T extends @Nullable Number>`.
  - fact: GenericsUtils.java:130 takes the type variable at the same index of the containing type for an existing capture too, and lines 209-213 read the one recorded on the capture only when that is null.
  - fact: The map built in lines 118-125 has the same fault for a capture that bounds another one: `Pair<H, ?> v()` on `Holder<?>`, with `Pair<T extends @Nullable Object, U extends T>` and `Holder<H>`, returned as `Pair<?, ? extends Object>`, is falsely reported on both revisions.
  - fact: In the `@NonNull` case, the capture arrives without an annotation, while the upper bound of the type variable in `capturedType.wildcard.bound` carries the `@NonNull` (seen with a print added after GenericsUtils.java:203).
  - fact: Mutation run of the whole `:nullaway:test` suite: at line 204, both `replaced equality check with false` and `replaced equality check with true` survive. `GenericMethodTests.capturedTypeGetsDirectNullableAnnotationFromTypeVariableUse` uses `Foo<@Nullable T>` with `Foo<T extends @Nullable Object>`, where the declaration-level fallback gives the same nullable bound.
- Reproducer:

  ```java
  static class Holder<T> {
    List<T> v() { throw new RuntimeException(); }
  }

  static List<? extends Object> m(Holder<?> h) {
    // current: incompatible types: List<capture of ?> cannot be converted to List<? extends Object>
    // expected, and the result before the change: no error
    return h.v();
  }

  static class NFoo<F> {}

  @NullUnmarked
  static class UHolder<T> {
    NFoo<T> v() { throw new RuntimeException(); }
  }

  static NFoo<? extends Object> unmarked(UHolder<?> h) {
    // expected, and reported before the change: incompatible types; current: no diagnostic
    return h.v();
  }

  static class Foo<T extends @Nullable Object> {}

  abstract static class NHolder<T extends @Nullable Object> {
    abstract Foo<@NonNull T> value();
  }

  static Foo<? extends Object> annotated(NHolder<?> holder) {
    // current: incompatible types: Foo<capture of ?> cannot be converted to Foo<? extends Object>
    // expected, and the result before the change: no error
    return holder.value();
  }
  ```

- Proposed solution: Fixed by F28, whose smaller version covers it: an existing capture is resolved against the type variable it was captured for, unless the containing class or a supertype of it declares that variable. The map in lines 118-125 needs the same rule. Handling only an explicit `@NonNull` would leave `m` wrong. If F28 is deferred, take out the use of the containing type's parameter for captures that came from another type, so that they give the result from before the change. Add the reproducer as a test in either case.
- Retest: `m` and `annotated` give no error, and `unmarked` is reported. Neighbor that also fails at the reviewed head: `Foo<T>[] arr()` on `Holder<?>` returned as `Foo<? extends Object>[]` gives no error. Control: with `Foo<T> value()` in `NHolder<T extends @Nullable Object>`, `annotated` still reports incompatible types.
- Introduced by: 5bbbf24f03a3dc1d8821a4e7eb3c6ac1fe0b3c7f

### F5 major: Generic method inference still reads the stale wildcard bound, so passing the `SeparatelyCompiledQueue<?>` of this change's own test to a generic method is still falsely reported (correctness,architecture,intent-scope)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:224-230` · Confidence: high

- Problem: Only `CheckIdenticalNullabilityVisitor` computes bounds from the containing type. A project that runs another checker that inspects supertypes still gets a false inference failure. Without another checker, inference and member reads are also wrong for a dependent formal bound such as `U extends T` and for a type that reaches the wildcard through a superclass.
- Evidence:
  - fact: With `BytecodeGenericsTests.TypeInspectionChecker` before NullAway, `take(queue)` in the reproducer reports `inference failure: type variable T is constrained to be @Nullable, but its upper bound requires it to be @NonNull`; without that checker it reports nothing. The base gives the same two results, also for `<T> void consume(SeparatelyCompiledQueue<T> q)` and for a queue declared in the same source file (a `CompilationTestHelper` case with `JSpecifyJavacConfig.withJSpecifyModeArgs`, run with `./gradlew --offline :nullaway:test --tests ...` on both revisions).
  - fact: Without another checker, `second(p)` in the reproducer reports `inference failure: type variable V is constrained to be @Nullable, but its upper bound requires it to be @NonNull`, and `return p.get();` for `U get()` on `Pair<String, ?>` reports `returning @Nullable expression from method with @NonNull return type`. The base does too.
  - fact: Also without another checker and on both revisions: `SQ<?>` for `class SQ<E> extends ArrayList<E>` passed to `<Z> void take(List<? extends Z> p)` reports the inference failure, and `c.get(0).toString()` on `SQ<?>` reports `dereferenced expression 'c.get(0)' is @Nullable`. So does `c.get().toString()` on `Child<?>` for `Child<E> extends Parent<E>` with `X get()` in `Parent<X extends @Nullable Object>`.
  - fact: ConstraintSolverImpl.java:253-255 and :301 pass a single wildcard to `effectiveWildcardUpperBound` and `wildcardUpperBound`, which read `wildcardType.bound` (GenericsUtils.java:226). `visitClassType` in that file holds both containing types (lines 135-152).
  - fact: Commit 9b9d489 claims the general case: "Compute fresh capture conversions of the containing parameterized types when wildcard containment needs an implicit upper bound", "Fixes #1840", and "cover dependent formal bounds such as Pair<T, U extends T>". It does not name inference as left out.
  - fact: Computing `effectiveUpperBoundsForTypeArguments` for both types in `ConstraintSolverImpl.visitClassType` removes the failures of the reproducer, but adds new ones: `inference failure: type variable Z is constrained to be @Nullable` for `Child<?>` passed to `<Z> void take(Parent<? extends Z> p)`, and for `h.v()` with `Foo<T> v()` on `Holder<?>` passed to `<Z> void take(Foo<? extends Z> p)`. The subtype there has already been converted with `asSuper`.
- Reproducer:

  ```java
  // makeTypeInspectionHelper() from BytecodeGenericsTests
  static <T> void take(SeparatelyCompiledQueue<? extends T> q) {}
  static void infer(SeparatelyCompiledQueue<?> queue) {
    // current: inference failure: type variable T is constrained to be @Nullable, ...
    // expected: no diagnostic, as without the inspecting checker
    take(queue);
  }

  // NullAway alone
  static class Pair<T extends @Nullable Object, U extends T> {}
  static <V extends String> V second(Pair<String, ? extends V> p) { throw new RuntimeException(); }
  static String dependent(Pair<String, ?> p) {
    // current: inference failure: type variable V is constrained to be @Nullable, ...
    // expected: no diagnostic
    return second(p);
  }
  ```

- Proposed solution: Fixed by F28 in its full form, which captures the argument's type before `asSuper` and the receiver's type before `memberType`. If F28 is deferred or done in its smaller version, this finding is deferred with it, and the description has to be narrowed to assignment, return, and argument checks between two known types: say that generic method inference and member reads still use the type variable recorded on the wildcard, open an issue for them, and keep `Fixes #1840` only if #1840 does not report a generic method call.
- Retest: Either the description states that generic method inference and member reads are not covered and names the issue that tracks them, or both calls in the reproducer report nothing. In the second case, these neighbors, which also fail at the reviewed head, report nothing either: `<T> void consume(SeparatelyCompiledQueue<T> q)` called with the queue after the inspecting checker ran, and `SQ<?>` for `class SQ<E> extends ArrayList<E>` passed to `<Z> void take(List<? extends Z> p)`. Passing `Child<?>` to `<Z> void take(Parent<? extends Z> p)` then gives no inference failure.

### F28 major: The declared bound behind an implicit wildcard, and whether it is nullable, is decided separately at more than 20 places, so assignments, inference, member reads, and loops disagree about the same wildcard (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:87-94` · Confidence: high

- Problem: The change computes the bound from the containing type for one caller. That caller passes a type that `asSuper` or member substitution has already changed, which adds false errors and hides real ones, and the other places keep the old answer.
- Evidence:
  - fact: The places read four sources: the type variable at the same position of the current view of the type, the variable in `WildcardType.bound`, an annotation on the capture, and the capture's own upper bound.
  - fact: Disagreement on one type at the reviewed head: for `P<T extends @Nullable Object, V extends @Nullable T>`, `p.get().toString()` on `P<String, ?>` is reported as nullable, while assigning `p` to `P<String, ? extends String>` is accepted.
  - fact: `Types.memberType` and `Types.asSuper` substitute through `Subst.visitTypeVar`, which returns `to.head.withTypeVar(t)`. On a wildcard this overwrites `bound`, so a step up the hierarchy can replace the variable (JDK 25 `com.sun.tools.javac.code.Types`).
  - fact: A trial version of the solution below, with the capture made before `asSuper` in assignments, inference, and loops and before `memberType` in member reads, gives the expected result for the reproducers of F3, F4, F5, F6, F29, F31, F32, and F33. Every existing `*.jspecify.*` test passes with it.
  - fact: The trial needs the recursion guard of F1 in `ConstraintSolverImpl` too: with the guard in `wildcardContains` alone, `WildcardTests.issue1842` overflows the stack during inference.
  - fact: A smaller trial, with that capture only in `CheckIdenticalNullabilityVisitor`, functional interface targets grounded as in F31, and the same rule for existing captures, gives the expected result for the reproducers of F3, F4, F6, F29, and F31. The existing `*.jspecify.*` tests pass. Inference with a stale or dependent bound, member reads, and loops stay wrong.
- Proposed solution: Compute the bound once, in a capture conversion of NullAway's own in `GenericsUtils`, while the class type is still the one written in the source. For each implicit wildcard, take the declared bound of that class's type variable, substitute the captured arguments and those of the enclosing types with annotations kept at every depth (`TypeSubstitutionUtils.subst`), apply the default for unannotated code and library models unless the declared bound is a bare type variable, and store the result as the capture's upper bound. Run it before `asSuper` and `memberType`, so that the nullness travels with the capture, and let every place read that bound.
  
  A capture that javac made has no such record. For it, use the type variable recorded on the capture, unless the containing class or one of its supertypes declares that variable; then use the containing class's own variable at that position. Always using the recorded one makes `BytecodeGenericsTests.capturedUnboundedWildcardAfterBackingWildcardTypeInspection` fail. The declared annotations then apply to its substituted bound by the same rule as above.
  
  If that is too large for this change, do the smaller version of the trial, which covers what the change made worse in these checks, and treat inference, member reads, and loops as F5 says.
  
  The places, right and wrong:
  - `GenericsUtils.java`: `effectiveWildcardUpperBound` (:52-55), `wildcardUpperBound` (:69), `effectiveUpperBoundsForTypeArguments` (:122-123 and :130 for the type variable, :137-144 for a direct wildcard), `resolveEffectiveUpperBound` (:203-208, :209-218, :220-234, :235-238, :240-252), `applyDeclarationUpperBoundNullabilityIfApplicable` (:276-296), `upperBoundIsNullable` (:313-349), `groundTypeArgument` (:416-434)
  - `CheckIdenticalNullabilityVisitor.java`: :66, :102, :104
  - `ConstraintSolverImpl.java`: :253-255, :288, :301
  - `GenericsChecks.java`: :518-519, :555, :1169, :2922, :2981, :3625-3644
  - `TypeSubstitutionUtils.java`: `replaceUnboundedWildcardUpperBound` (:140), `visitWildcardType` (:394-443), `restoreWildcardUpperBoundAnnotation` (:458-481), `visitCapturedType` (:502-567)
  - `AddAnnotationToNestedTypeVisitor.java`: `visitWildcardType` (:104-117), `visitCapturedType` (:138-169)
- Retest: With and without a checker that walks supertypes before NullAway: `Child<?>` (`Child<E> extends Parent<E>`, `Parent<X extends @Nullable Object>`) gives no error when it is assigned to `Parent<? extends Object>` or passed to `<Z> void take(Parent<? extends Z> p)`; `h.v()` returned as `NB<? extends Number>` gives none for `H<?>` with `H<N extends Number>`, `NB<N> v()`, and `NB<T extends @Nullable Number>`; and `P<String, ?>` assigned to `P<String, ? extends String>` is reported for `P<T extends @Nullable Object, V extends @Nullable T>`. All of them fail at the reviewed head. Inference, member reads, and loops either agree with these results or are named in the description as not covered.

### F29 major: Assigning `Child<?>` to `Parent<? extends Object>` is now rejected when only `Parent`'s type parameter is nullable, because the wildcard is captured after the type was converted to `Parent<?>` (correctness,architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:103-105` · Confidence: high

- Problem: This is a regression in both directions, for assignments, returns, and arguments, and for `Child<? super String>` as well. `Child<E>` allows only non-null type arguments, so the assignment is safe. In the opposite case, such as an `@NullUnmarked` child of a class with a non-null parameter, a real mismatch is no longer reported.
- Evidence:
  - fact: Head: `incompatible types: Child<?> cannot be converted to Parent<? extends Object> (Child<?> is a subtype of Parent<?>)`, and nothing for `UChild`. Base: nothing for `Child`, and `incompatible types: UChild<?> cannot be converted to NParent<? extends Object> (UChild<?> is a subtype of NParent<?>)` (a `CompilationTestHelper` case with `JSpecifyJavacConfig.withJSpecifyModeArgs`, run with `./gradlew --offline :nullaway:test --tests ...` on both revisions).
  - fact: The same false error appears at the head only for `L<U extends CharSequence> extends Foo<U>` assigned to `Foo<? extends CharSequence>`, `L<U extends @Nullable Object> extends Foo<@NonNull U>`, `L<U> extends Foo<Foo<U>>`, and `Names<U extends CharSequence> implements Iterable<U>` assigned to `Iterable<? extends CharSequence>`. Passing `Child<?>` to `<Z> void take(Parent<? extends Z> p)` is affected too.
  - fact: Annotations nested in the bound are lost as well: with `class L<U extends List<@Nullable String>> extends Foo<U>`, assigning `L<?>` to `Foo<? extends @Nullable List<String>>` is reported by the base and not by the head.
  - fact: With two or more steps, as in `class SQ<E> extends ArrayList<E>` assigned to `List<? extends Object>`, both revisions give the false error, also without another checker.
  - fact: `visitClassType` converts the right-hand type with `asSuper` (CheckIdenticalNullabilityVisitor.java:79-80) and passes the result to `effectiveUpperBoundsForTypeArguments`, which captures it and reads the parameters of its class (GenericsUtils.java:92, 112).
- Reproducer:

  ```java
  static class Parent<X extends @Nullable Object> {}
  static class Child<E> extends Parent<E> {}

  static Parent<? extends Object> m(Child<?> c) {
    // current: incompatible types: Child<?> cannot be converted to Parent<? extends Object>
    // expected, and the result before the change: no error
    return c;
  }

  static class NParent<X> {}
  @NullUnmarked static class UChild<E> extends NParent<E> {}

  static NParent<? extends Object> unmarked(UChild<?> c) {
    // expected, and reported before the change: incompatible types; current: no diagnostic
    return c;
  }
  ```

- Proposed solution: Fixed by F28, whose smaller version covers it: the right-hand type is captured as written, before `asSuper`, so its bounds no longer depend on the parameters of the supertype. Correcting only how the declared bound is substituted leaves the case, because the bound still comes from `Parent`. If F28 is deferred, take out the decision for a source type of another class than the target, so that these cases give the result from before the change.
- Retest: `m` gives no error and `unmarked` is reported. Neighbors that also fail at the reviewed head: `L<?>` assigned to `Foo<? extends Object>` for `class L<U extends @Nullable Object> extends Foo<@NonNull U>` gives no error, and `L<?>` assigned to `Foo<? extends @Nullable List<String>>` for `class L<U extends List<@Nullable String>> extends Foo<U>` is reported. Control: with `Child<E extends @Nullable CharSequence>`, assigning `Child<?>` to `Parent<? extends CharSequence>` is still reported.
- Introduced by: 9b9d489a27c61bc0c1aa99627f6e8e181250d20c

### F31 major: A lambda or method reference passed for `Con<?>` gets a nullable parameter after another checker walks the supertypes of `Con<?>` (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:425-431` · Confidence: high

- Problem: The result again depends on which other checkers run, which is what this change sets out to remove. For a lambda, the head reports two false errors where the base reports one.
- Evidence:
  - fact: When a checker calls `Types.closure` on the parameter type before NullAway, the head reports `incompatible types: Con<@Nullable Object> cannot be converted to Con<?>` and `dereferenced expression 'x' is @Nullable` for the lambda; the base reports only the second. For the method reference, both report `parameter o of referenced method is @NonNull, but parameter in functional interface method com.uber.Test.Con.acc(@Nullable Object) is @Nullable`. Without that checker, none is reported (a `CompilationTestHelper` case with `JSpecifyJavacConfig.withJSpecifyModeArgs`, run with `./gradlew --offline :nullaway:test --tests ...` on both revisions).
  - fact: `BytecodeGenericsTests.TypeInspectionChecker` alone does not trigger this: with it, the same code gives no diagnostic.
  - fact: `groundTargetType` holds the whole functional interface type but passes each argument alone to `groundTypeArgument`, which reads `WildcardType.bound` through `wildcardUpperBound` (GenericsUtils.java:401, 431).
  - fact: With the solution below, applied to the reviewed head, neither call is reported with the inspecting checker, the control with `Con<T extends @Nullable Object>` still is, and the existing `*.jspecify.*` tests pass.
- Reproducer:

  ```java
  // a checker that calls state.getTypes().closure(parameterType) runs before NullAway
  interface Con00<Y extends @Nullable Object> {}
  interface Con0<X extends @Nullable Object> extends Con00<X> {}
  interface Con<T> extends Con0<T> { void acc(T t); }

  static void take(Con<?> c) {}
  static void nn(Object o) {}

  static void m() {
    // current: Con<@Nullable Object> cannot be converted to Con<?>, and 'x' is @Nullable
    // expected: no error, as without the other checker
    take(x -> x.toString());
    // current: parameter o of referenced method is @NonNull, but ... is @Nullable
    take(Test::nn);
  }
  ```

- Proposed solution: `groundTargetType` has the containing type, so it should take the upper bounds of wildcards from `effectiveUpperBoundsForTypeArguments(classType, ...)` instead of from each wildcard alone. This does not depend on F28.
- Retest: With the inspecting checker enabled, neither call in the reproducer is reported. Both fail at the reviewed head. Control: with `Con<T extends @Nullable Object>`, the lambda is still reported.
- Introduced by: 9b9d489a27c61bc0c1aa99627f6e8e181250d20c

### F6 minor: `? super Object` loses the nullable default bound of an unannotated class's type variable, so an incompatible assignment is no longer reported (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:235-238` · Confidence: high

- Problem: `Types.capture` replaces a `? super B` wildcard with the declared upper bound when that bound is `B`. The result is not a `CapturedType`, so this branch returns it before the declared nullability is applied.
- Evidence:
  - fact: Base: `incompatible types: F<? super Object> cannot be converted to F<? extends Object>`. Head: no diagnostic. `F<? super String>` is reported on both (a `CompilationTestHelper` case with `JSpecifyJavacConfig.withJSpecifyModeArgs`, run with `./gradlew --offline :nullaway:test --tests ...` on both revisions).
  - fact: In JDK 21 `com.sun.tools.javac.code.Types.capture`: `if (... isSameType(tmpBound, tmpLower)) { currentS.head = Si.getUpperBound(); }`.
  - fact: The trial versions described in F28 report the reproducer again.
- Reproducer:

  ```java
  @NullUnmarked static class F<T> {}

  static void m(F<? super Object> f) {
    // expected, and reported by the base: incompatible types; current: no diagnostic
    F<? extends Object> g = f;
  }
  ```

- Proposed solution: Fixed by F28, whose smaller version covers it: the bound is then computed from the declaration for every implicit wildcard, whatever `Types.capture` returned. If F28 is deferred, this case is deferred with it.
- Retest: `F<? super Object>` assigned to `F<? extends Object>` is reported for an `@NullUnmarked class F<T>`. Neighbor that also fails at the reviewed head: `F<? super Number>` for an `@NullUnmarked class F<T extends Number>`.
- Introduced by: 178d6c06024a9ddb082ff64b9861ee4a18402f59

## Findings without a class

### F1 major: Checking an assignment of `N<String, ?>` now crashes the compiler with a `StackOverflowError` when the bound of `N`'s parameter is `N<@Nullable String, ?>` (compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:284-290` · Confidence: high

- Problem: The code compiled without a diagnostic before the change. With wildcard handling enabled, Error Prone now aborts the compilation, so the user gets no result at all. Passing such a type to a generic method crashes in the same way during inference.
- Evidence:
  - fact: Base: no diagnostic. Head: `ErrorProne suffered an internal crash` with `java.lang.StackOverflowError` (a `CompilationTestHelper` case with `JSpecifyJavacConfig.withJSpecifyModeArgs`, run with `./gradlew --offline :nullaway:test --tests ...` on both revisions). The same holds for `h(p)` with `static <B extends @Nullable Object> void h(N<B, ?> x)`.
  - fact: The repeating frames are `CheckIdenticalNullabilityVisitor.visitClassType`, `typeArgumentContainedBy`, `wildcardContains`, `typeArgumentSubtype`, and `GenericsChecks.subtypeParameterNullability` for the assignment, and `ConstraintSolverImpl` `visitClassType`, `constrainTypeArgumentContainment`, and `constrainContainedByWildcard` for a call to `h` with `class N<A extends @Nullable Object, C extends N<@Nullable A, ?>>`.
  - fact: Both `wildcardContains` (CheckIdenticalNullabilityVisitor.java:227-235) and `constrainContainedByWildcard` (ConstraintSolverImpl.java:241-247) stop the recursion by the identity of the wildcard and the opposing argument. `restoreExplicitNullabilityAnnotations`, which the changed code now calls on an implicit bound (GenericsUtils.java:286-288), builds a new wildcard when it restores an annotation inside that bound (TypeSubstitutionUtils.java:425-427).
  - inference: Each level restores the annotations again, so the nested `?` is a new object each time and the identity checks never match.
  - fact: With a trial guard in `wildcardContains` that compares the symbols of the two formal type variables, the reproducer compiles and the existing `*.jspecify.*` tests pass, but the call to `h` still crashes in `ConstraintSolverImpl`.
  - fact: In the trial version of F28, which has such a guard in both places, the reproducer and both calls to `h` compile without a diagnostic, and the existing `*.jspecify.*` tests pass.
- Reproducer:

  ```java
  static class N<A extends @Nullable Object, C extends N<@Nullable String, ?>> {}
  static void m(N<String, ?> p) {
    N<String, ?> q = p; // head: StackOverflowError in the compiler; base and expected: no error
  }
  ```

- Proposed solution: Both guards decide "same question" by object identity, which no longer holds for bounds that are rebuilt on each visit. They have to recognize a repeated pair by something that survives the rebuild. `RestoreNullnessAnnotationsVisitor.activeImplicitWildcardBounds` already tracks the pair of formal type variables for this purpose; compare their symbols, since the rebuild copies the type variables too. A fix in `wildcardContains` alone leaves the crash during inference.
- Retest: The reproducer compiles without a diagnostic. So do two neighbors that crash at the reviewed head: `h(p)` for the same class and `static <B extends @Nullable Object> void h(N<B, ?> x)`, and the same call with `class N<A extends @Nullable Object, C extends N<@Nullable A, ?>>`.
- Introduced by: 839215bff9079634096a5f70b1ccc4974b0d4e83

### F2 major: Dereferencing the result of a generic method is no longer reported when its type variable is inferred `@Nullable` and instantiated as a capture, as in `Collections.max(list, cmp).length()` on a `List<? extends @Nullable String>` (correctness,result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:506-512` · Confidence: high

- Problem: This is a regression that hides real `NullPointerException`s. A local variable or a `var` that holds the result is affected too. No commit message mentions the lost report.
- Evidence:
  - fact: Base: `dereferenced expression 'first(b)' is @Nullable`, the same for `x` in `String x = first(b)` and `var x = first(b)`, for `un(b)` on a `Box<?>`, and for `java.util.Collections.max(l, (a, b) -> 0)`. Head: no diagnostic for any of them (a `CompilationTestHelper` case with `JSpecifyJavacConfig.withJSpecifyModeArgs`, run with `./gradlew --offline :nullaway:test --tests ...` on both revisions).
  - fact: The new branch puts the synthetic annotation on the capture's upper bound only (TypeSubstitutionUtils.java:506-512), while `getGenericReturnNullnessAtInvocation` looks only at annotations directly on the type: `Objects.equals(getTypeNullness(substitutedReturnType), Nullness.NULLABLE)` (GenericsChecks.java:2981). `getTypeNullnessForRead` (GenericsChecks.java:3625) also follows a capture's effective upper bound.
  - fact: With `getTypeNullnessForRead(substitutedReturnType, state)` at GenericsChecks.java:2981, all of these reports return, `first(b).toString()` on a `List<? extends String>` stays silent, and every existing test of `:nullaway:test` passes.
- Reproducer:

  ```java
  static <T extends @Nullable Object> T first(List<T> l) { return l.get(0); }

  static void direct(List<? extends @Nullable String> b) {
    // base: dereferenced expression 'first(b)' is @Nullable; head: no diagnostic
    first(b).toString();
  }

  static void library(List<? extends @Nullable String> l) {
    // base: dereferenced expression is @Nullable; head: no diagnostic
    java.util.Collections.max(l, (a, b) -> 0).length();
  }
  ```

- Proposed solution: `getGenericReturnNullnessAtInvocation` should decide by the effective upper bound of a captured return type, as other reads do: call `getTypeNullnessForRead(substitutedReturnType, state)` at GenericsChecks.java:2981. Add the reproducer as a test.
- Retest: Both calls in the reproducer are reported. Neighbors that are also silent at the reviewed head: `var x = first(b); x.toString()`, and `un(b).toString()` for `Box<?>` with `class Box<T extends @Nullable Object>` and `<T extends @Nullable Object> T un(Box<T>)`.
- Introduced by: 5bbbf24f03a3dc1d8821a4e7eb3c6ac1fe0b3c7f

### F30 major: A library model that annotates the bound of an unbounded wildcard in a return type no longer has any effect (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:209-218` · Confidence: high

- Problem: This is a regression: a `@Nullable` model no longer produces the error it should, and a `@NonNull` model no longer prevents a false one.
- Evidence:
  - fact: With a model `NULLABLE` at `TYPE_ARGUMENT 0, WILDCARD_BOUND 0` for `NFoo<?> q()`, the base reports `incompatible types: NFoo<capture of ?> cannot be converted to NFoo<? extends Object>` and the head reports nothing. With the same path and `NONNULL` for `Foo<?> z()`, the head reports `incompatible types: Foo<capture of ?> cannot be converted to Foo<? extends Object>` and the base reports nothing (models added to `TestLibraryModels`; a `CompilationTestHelper` case with `JSpecifyJavacConfig.withJSpecifyModeArgs`, run with `./gradlew --offline :nullaway:test --tests ...` on both revisions).
  - fact: The model's annotation arrives on the bound of the type variable in `WildcardType.bound`: `AddAnnotationToNestedTypeVisitor.visitWildcardType` writes it there (AddAnnotationToNestedTypeVisitor.java:108-117), and `TypeSubstitutionUtils.visitCapturedType` restores it onto the capture's backing wildcard only. For an existing capture, `resolveEffectiveUpperBound` reads that variable only when no parameter of the containing type is given.
  - fact: In a trial version, `TypeSubstitutionUtils.visitCapturedType` also writes a synthetic nullness annotation from the declared wildcard's implicit bound to the capture's upper bound. Both methods in the reproducer then give the expected result, the same methods without a model keep theirs, and the existing `*.jspecify.*` tests pass. Writing it only in `AddAnnotationToNestedTypeVisitor.visitCapturedType` changes nothing here.
  - fact: The one existing test of such a model, `CustomLibraryModelsTests.nestedAnnotationsOnUnboundedWildcardBounds`, models a class from unannotated code with `NULLABLE`.
  - inference: That test passes with or without the model, since the parameter of a class from unannotated code counts as nullable anyway.
- Reproducer:

  ```java
  static class NFoo<F> {}
  static class Foo<F extends @Nullable Object> {}

  @NullUnmarked
  static class Lib {
    // library model: NULLABLE at [TYPE_ARGUMENT 0, WILDCARD_BOUND 0] of the return type
    static NFoo<?> q() { return new NFoo<Object>(); }
    // library model: NONNULL at the same path
    static Foo<?> z() { return new Foo<Object>(); }
  }

  // expected, and reported before the change: incompatible types; current: no diagnostic
  static NFoo<? extends Object> a() { return Lib.q(); }

  // expected, and the result before the change: no error; current: incompatible types
  static Foo<? extends Object> b() { return Lib.z(); }
  ```

- Proposed solution: The bound a model sets has to win over the bound of the declared type parameter. `TypeSubstitutionUtils.visitCapturedType` should put the model's annotation on the capture's own upper bound, as it now does for inferred nullness.
- Retest: With the two models in the reproducer, `a` is reported and `b` is not. Both fail at the reviewed head.
- Introduced by: ce51d0c66a5f47170445347d06e7b867b31b93a9

### F10 minor: `identicalLookingWildcardNestedInArrayErrorMessage` no longer tests the wildcard explanation for arrays, and no other test does (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java:1502-1505` · Confidence: high

- Problem: The new expectation is an inference failure, and the array types are no longer reported as incompatible for this source. The code that explains a wildcard mismatch inside an array is still reachable, so its message can now lose the explanation without a test failing.
- Evidence:
  - fact: With the array branch of `GenericsChecks.firstWildcardBoundMismatch` disabled, every existing test in `:nullaway:test` passes, while the reproducer's message loses its `(target wildcard upper bound is ...)` part.
  - fact: At the base this source gives two diagnostics on the line: the inference failure and the incompatible-types message. The edited expectation matches the first, so the edited test passes on the base code too.
  - fact: The remaining tests that expect `target wildcard upper bound is` are `GenericMethodTests.java:1540` and `GenericMethodTests.java:1568`, neither with an array.
- Reproducer:

  ```java
  static class Foo<T extends @Nullable Object> {}

  abstract static class Holder<T extends @Nullable Object> {
    abstract Foo<T>[] value();
  }

  static Foo<? extends Object>[] test(Holder<?> holder) {
    // BUG: Diagnostic contains: incompatible types: Foo<capture of ?> [] cannot be converted to Foo<? extends Object> [] (target wildcard upper bound is Object; source wildcard upper bound is @Nullable Object; source wildcard is the type argument for type variable T of Holder)
    return holder.value();
  }
  ```

- Proposed solution: Keep the inference-failure case under a name that states it, and use a source that still reaches the array comparison for the message test.
- Retest: A test expects the `target wildcard upper bound is ...` explanation for a mismatch nested in an array type, and fails when `firstWildcardBoundMismatch` does not look inside arrays.

### F11 minor: Is it intended that `asFlux((Flow<?>) source)` reports nothing when `WarnOnGenericInferenceFailure` is off? (question) (result-fidelity)

`nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java:1475-1478` · Confidence: high

- Problem: The base reported this call twice: once as an inference failure and once as `incompatible types`. The change removes the second report, so a project that turns the inference warning off loses the only error for the call. The commit that changes the expected message, "update test expectations", does not say so.
- Evidence:
  - fact: With `-XepOpt:NullAway:WarnOnGenericInferenceFailure=false`, the base reports `incompatible types: Flux<capture of ?> cannot be converted to Flux<?> (...)` for the source of this test, and the head reports nothing. The array variant in `identicalLookingWildcardNestedInArrayErrorMessage` behaves the same (a `CompilationTestHelper` case with `JSpecifyJavacConfig.withJSpecifyModeArgs`, run with `./gradlew --offline :nullaway:test --tests ...` on both revisions).
  - fact: With the default of the JSpecify experimental mode, the base reports both messages and the head only the inference failure.
- Proposed solution: If it is intended, say in the description that this mismatch is now reported only as an inference failure.
- Retest: An answer that says whether the report may disappear with the option off, and, if it may, a sentence in the description that states it.
- Introduced by: 5bbbf24f03a3dc1d8821a4e7eb3c6ac1fe0b3c7f

### F14 minor: The user-visible fix has no entry under `Unreleased` in `CHANGELOG.md` (change-description)

no line · Confidence: medium

- Evidence:
  - fact: `git diff --stat e12c544c...808427ba` does not list `CHANGELOG.md`.
  - fact: The `Unreleased` section of CHANGELOG.md already carries entries for merged pull requests, `(#1787)` and `(#1815)`, so entries are written before the release.
  - fact: The 0.14.1 section lists fixes of the same kind, such as "Work around pre-JDK-25 limitations in reading upper bounds from wildcard arguments in bytecode (#1764)".
- Proposed solution: Add one bullet that names the false `incompatible types` errors on wildcard types that are fixed and links the pull request by number, as `AGENTS.md` asks.
- Retest: `Unreleased` in `CHANGELOG.md` has an entry that describes the fixed false positives and ends with the pull request number.

### F18 minor: The `resolveEffectiveUpperBound` Javadoc states when a declaration formal applies without an example, and omits the fallback for a null formal (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:167-175` · Confidence: high

- Problem: The rule turns on "compiler-computed structural bound" and "capture substitution", which no comment defines, so a reader cannot tell which declarations it covers. `null when none is available` also reads as though no declaration nullability then applies.
- Evidence:
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:167-171` gives the rule in the abstract. No comment in the file shows a declaration for which it matters.
  - fact: `unboundedWildcardUsesSubstitutedDependentFormalBound` in `WildcardTests.java` holds the example: for `Pair<T extends @Nullable Object, U extends T>` and `Pair<String, ?>`, the declared bound `T` becomes `String`.
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:209-213`: with a null formal, a capture uses `capturedType.wildcard.bound`, the field the class otherwise avoids as mutable.
- Proposed solution: Say that the structural bound is the upper bound javac stores on a `CapturedType`. Add the `Pair<String, ?>` example to the rule. In the `@param formalTypeVariable` tag, say that for a capture, null makes the method use the type variable recorded on the backing wildcard, which may be stale.
- Retest: The Javadoc shows one declaration for which the formal's nullability applies or not, and says what a null `formalTypeVariable` does.

### F19 minor: "Use-site projection" and "declaration formal" are coined for a type-use annotation and a type parameter, and JLS 4.10.5 defines "projection" as something else (vocabulary)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:201-202` · Confidence: high

- Problem: A reader who looks up "projection" finds upward and downward projection of types that mention captures, a different operation in the same area of the language. "Declaration formal" has no definition to find.
- Evidence:
  - fact: "use-site projection": GenericsUtils.java:201, TypeSubstitutionUtils.java:509. "declaration formal(s)": GenericsUtils.java:133-134, 168, 174, 176, 225, 257.
  - fact: Neither phrase occurs in any Java file of the base revision; "formal type variable" occurs on 18 lines there.
  - inference: JLS 4.10.5, "Type Projections", defines upward and downward projection of a type with respect to restricted type variables; quoted from memory, since no copy of the JLS was available.
- Proposed solution: Write "an annotation on the use of the type variable" (or "type-use annotation") for "use-site projection", and "formal type variable" for "declaration formal", in every place listed.
- Retest: Neither "use-site projection" nor "declaration formal" occurs in the changed files.

### F20 minor: The fallback to the `formalTypeVariable` argument for an implicit wildcard is unreachable, since every caller passes `null` for one (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:224-226` · Confidence: high

- Problem: The comment tells a reader that a formal type variable from the containing type is used when javac recorded none, and no caller supplies one here.
- Evidence:
  - fact: `wildcardUpperBound` passes `null` (GenericsUtils.java:69) and the recursive call for a wildcard bound passes `null` (GenericsUtils.java:251-252).
  - fact: `effectiveUpperBoundsForTypeArguments` passes a wildcard only when its kind is `EXTENDS`; for the other kinds it passes the capture (GenericsUtils.java:136-144).
- Suggestion:

  ```java
          // For an unbounded or lower-bounded wildcard, use the upper bound of the formal type
          // variable that javac recorded on the wildcard, if any, and otherwise default to Object.
          formalTypeVariable = wildcardType.bound;
  ```

- Retest: The implicit-wildcard branch reads only a value that some caller can supply.

### F21 nit: The two upper-bound `@param` tags of `typeArgumentContainedBy` are wrong for captures and when wildcard handling is off (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:160-166` · Confidence: high

- Problem: They say that an argument that is not a wildcard is its own bound. A capture gets its resolved bound instead, and with wildcard handling off, a wildcard is passed as its own bound.
- Evidence:
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:132-135` resolves the bound of a `CapturedType` argument.
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:98-99` initializes both bound lists to the type arguments, and lines 100-106 replace them only under `config.handleWildcardGenerics()`.
  - fact: The body of the same method treats a capture as a non-wildcard: `A captured LHS is a type variable, not a wildcard formal` (`nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:175-176`).
- Suggestion:

  ```java
     * @param lhsUpperBound the upper bound of {@code lhsTypeArgument} if it is a wildcard or capture
     *     and wildcard handling is enabled, and {@code lhsTypeArgument} itself otherwise
     * @param rhsUpperBound the upper bound of {@code rhsTypeArgument} if it is a wildcard or capture
     *     and wildcard handling is enabled, and {@code rhsTypeArgument} itself otherwise
     * @return whether {@code rhsTypeArgument} is contained by {@code lhsTypeArgument}
     */
    private boolean typeArgumentContainedBy(
  ```

- Retest: Both `@param` tags hold for a captured argument, and for a wildcard argument with wildcard handling off.

### F22 nit: `groundTypeArgument` now has two branches that make the same decision for a capture and for a direct wildcard (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:418-433` · Confidence: high

- Evidence:
  - fact: Both branches return the super bound for `BoundKind.SUPER` and the effective upper bound otherwise.
  - fact: `asWildcard` (GenericsUtils.java:362) already returns the backing wildcard of a capture and the wildcard itself, and `effectiveWildcardUpperBound` (GenericsUtils.java:49) already handles both kinds. The base version of this method used `asWildcard` in one path.
- Proposed solution: State the rule once: the super bound for a `? super` wildcard or a capture of one, and the upper bound otherwise. With F31, that upper bound comes from `groundTargetType`, so the method needs neither `wildcardUpperBound` nor `effectiveWildcardUpperBound`.
- Retest: `groundTypeArgument` states the super-bound rule once.

### F23 nit: Two comments say javac mutates the wildcard while computing an "unrelated" supertype, but the supertype is one of the inspected type itself (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:77-79` · Confidence: high

- Problem: A reader looks for a different type in the program and misses why the two types share the wildcard.
- Evidence:
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:78-79`: `which javac can mutate while computing an unrelated supertype`. Lines 133-134 repeat it.
  - fact: `BytecodeGenericsTests.java:77-78` says the opposite: the call `searches the parameter type's supertypes and can recontextualize a shared wildcard's {@code bound} field`.
  - fact: In the added test, the inspected type is `SeparatelyCompiledQueue<?>`, and its supertype is `AbstractQueue<?>`, which declares its own `E`.
- Proposed solution: Say in both places that javac can point the field at a supertype's type variable while it computes the supertypes of the type, for example at `AbstractQueue.E` for `SeparatelyCompiledQueue<?>`.
- Retest: No comment in `GenericsUtils.java` calls the supertype unrelated.

### F24 nit: The comment in the array test names `asFlux`, but the test calls `asFluxArray` (comments)

`nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java:1503` · Confidence: high

- Evidence:
  - fact: `nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java:1505`: `return asFluxArray((Flow<?>) source);`. The source of this test declares no `asFlux`.
- Suggestion:

  ```java
                  // asFluxArray requires V to be @NonNull
  ```

- Retest: The comment names the method that the test calls.

### F25 nit: "When that formal still describes the computed bound" does not say when `applyDeclarationUpperBoundNullabilityIfApplicable` applies anything, or what it returns otherwise (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:257-261` · Confidence: high

- Evidence:
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:276-278`: the condition is that both bounds are the same Java type, and otherwise `upperBound` is returned unchanged.
- Proposed solution: State the condition in those terms, and that the method otherwise returns `upperBound` unchanged.
- Retest: The Javadoc names the condition under which `upperBound` is returned unchanged.

## Class C2: Thin tests for the supertype-inspection case

Root cause: The tests that run a supertype-inspecting checker first use only a class with one type parameter and expect only silence.

### F8 minor: No test checks that a dependent formal bound survives javac's supertype inspection (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:118-125` · Confidence: high

- Problem: The commit message claims both the stale-bound fix and dependent bounds such as `Pair<T, U extends T>`, but each is tested only without the other. `captureToFormalTypeVar` exists for their combination, so a regression would bring the false error back for these types unnoticed.
- Evidence:
  - fact: With `captureToFormalTypeVar.get(capturedUpperBound)` replaced by `null` at GenericsUtils.java:243, every existing test of `:nullaway:test` passes, while the reproducer fails with `incompatible types: Child<?, ?> cannot be converted to Child<?, ? extends Object>`.
  - fact: The reproducer reports the same error at the base and nothing at the reviewed head. Without the inspecting checker it reports nothing on either revision.
  - fact: `WildcardTests.unboundedWildcardUsesSubstitutedDependentFormalBound` runs NullAway alone, and both tests that use `makeTypeInspectionHelper()` use a class with one type parameter.
- Reproducer:

  ```java
  // makeTypeInspectionHelper(), in package com.uber
  static class Grand<G, H> {}

  @NullUnmarked
  static class Parent<X, Y extends X> extends Grand<X, Y> {}

  static class Child<A, B extends A> extends Parent<A, B> {}

  static void test(Child<?, ?> child) {
    // expected: no error, since Child.A has a non-null bound
    Child<?, ? extends Object> target = child;
  }
  ```

- Proposed solution: Add the reproducer to `BytecodeGenericsTests` on `makeTypeInspectionHelper()`.
- Retest: A test runs a supertype-inspecting checker before NullAway on a class whose second type parameter is bounded by its first, expects no error, and fails when the nullness of the first parameter's bound is taken from `WildcardType.bound`.

### F9 minor: The type-inspection tests check only that a false error disappears, not that a stale bound no longer hides a real one (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/BytecodeGenericsTests.java:23-38` · Confidence: high

- Problem: A stale wildcard bound can also be non-null where the original formal admits null, and then NullAway misses an error. Both tests expect silence, so nothing shows that NullAway still reports an incompatible wildcard after the inspection.
- Evidence:
  - fact: With the inspecting checker, the reproducer gives no diagnostic at the base (e12c544c5) and `incompatible types: Child<?> cannot be converted to Child<? extends Object>` at the reviewed head. Without that checker, both revisions report it.
  - fact: The sources at `BytecodeGenericsTests.java:28-36` and `BytecodeGenericsTests.java:45-57` contain no `// BUG: Diagnostic contains:` marker, and no other test uses `makeTypeInspectionHelper()`.
- Reproducer:

  ```java
  // makeTypeInspectionHelper(), in package com.uber
  static class Grand<G> {}

  static class Parent<X> extends Grand<X> {}

  @NullUnmarked
  static class Child<A> extends Parent<A> {}

  static void test(Child<?> child) {
    // BUG: Diagnostic contains: incompatible types
    Child<? extends Object> target = child; // missed before the change
  }
  ```

- Proposed solution: Add the reproducer as a test on `makeTypeInspectionHelper()`; it is also the reporting control for the two silent tests.
- Retest: A test that runs the inspecting checker before NullAway expects an incompatible-types error for a wildcard whose own formal admits null while a supertype's formal does not, and it fails at the base revision.

## Class C3: The description is the first commit's message

Root cause: The only description was written for the first of 21 commits, as a work log, and was not rewritten for the final code and its readers.

### F12 minor: The description does not say that the change also removes a false positive that needs no second checker: a wildcard whose formal bound depends on another type argument (change-description)

no line · Confidence: high

- Problem: The description attributes the false positive to another Error Prone checker inspecting supertypes, and mentions dependent bounds only as test coverage "so the contextual substitution is retained". That substitution was not applied before the change. A user who runs NullAway alone and gets this error cannot tell from the squash commit that it is fixed here.
- Evidence:
  - fact: Commit 9b9d489, the stated description: "When another Error Prone checker inspects the supertypes of a parameterized type, a shared wildcard can therefore retain the formal type variable from a derived supertype" and "Also cover dependent formal bounds such as Pair<T, U extends T> so the contextual substitution is retained."
  - fact: At the base, the reproducer run with NullAway alone reports `incompatible types: Pair<String, ?> cannot be converted to Pair<String, ? extends String>`. At the head it reports nothing.
  - fact: At the base, the source of `unboundedWildcardWithNonNullFormalBoundAfterTypeInspection` reports `incompatible types: SeparatelyCompiledQueue<?> cannot be converted to SeparatelyCompiledQueue<?> (target wildcard upper bound is Object; source wildcard upper bound is @Nullable Object)`, which the description paraphrases as "an incompatibility between types that otherwise appear identical".
  - fact: The new bounds are computed only under `if (config.handleWildcardGenerics())` (CheckIdenticalNullabilityVisitor.java:100), and the flag defaults to `jspecifyExperimental` (ErrorProneCLIFlagsConfig.java:312-313).
- Reproducer:

  ```java
  static class Pair<T extends @Nullable Object, U extends T> {}

  static void nonNullFirstArgument(Pair<String, ?> pair) {
    // before: incompatible types: Pair<String, ?> cannot be converted to Pair<String, ? extends String>
    // after: no diagnostic
    Pair<String, ? extends String> target = pair;
  }
  ```

- Proposed solution: State both fixed false positives in the description, each with its condition and its literal error text, and say that they occur when `HandleWildcardGenerics` is on, which `JSpecifyExperimental` enables by default.
- Retest: The description names the dependent-bound false positive as behavior the change fixes, not only as test coverage, and quotes the error text of each fixed false positive.

### F13 minor: The description says capture conversion stays lazy, but the final code captures both types before any containment check, also for `? super` wildcards that never use the result (change-description)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:95-113` · Confidence: medium

- Problem: The sentence becomes part of the squash commit, where a reader who looks into the cost of this check would rely on it. Only the second half holds: a type whose wildcards are all explicit `extends` is not captured.
- Evidence:
  - fact: Commit 9b9d489: "Compute fresh capture conversions of the containing parameterized types when wildcard containment needs an implicit upper bound" and "Keep capture conversion lazy and avoid it for explicit extends wildcards."
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java calls `effectiveUpperBoundsForTypeArguments` for `lhsType` and for `rhsTypeAsSuper` before the loop that compares the type arguments.
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java sets `hasDirectImplicitWildcard` for every wildcard with `wildcardType.kind != BoundKind.EXTENDS`, which includes `? super`, and then calls `state.getTypes().capture(classType)`.
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java: `case SUPER -> superWildcardContains(lhsWildcard, rhsTypeArgument);` receives neither upper bound.
  - inference: Comparing `Foo<? super String>` with `Foo<? super String>` therefore captures both types although no implicit upper bound is needed.
- Proposed solution: Describe the condition the code tests: a type is captured when at least one of its direct wildcard arguments is not an explicit `extends` wildcard.
- Retest: The description and the code agree on when a type is captured, both for `Foo<?>` and for a comparison of two `Foo<? super String>` types.

## Class C4: Javadoc still describes bounds as they were resolved before the change

Root cause: The change made captures resolve through their own bound and annotations and moved the containing-type logic to a new method, but left the Javadoc of the methods around it as it was.

### F15 minor: The `visitCapturedType` Javadoc still says that wildcard-aware checks ignore annotations directly on the captured type, but such an annotation now takes precedence (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:498-499` (outside the diff) · Confidence: high

- Problem: The first paragraph of the same Javadoc, which this change adds, keeps explicit annotations on the capture. A maintainer who reads the last paragraph would conclude that they have no effect and could drop them.
- Evidence:
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:498-499`: `Wildcard-aware checks use these bounds rather than annotations directly on the captured type.`
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:201-202`: `An explicit annotation on the capture is a use-site projection and takes precedence over both the capture's structural bound and declaration-level fallback information.` Lines 203-208 implement this for unbounded and `super` wildcards, the case the paragraph describes.
- Proposed solution: Replace the last sentence with: `In wildcard-aware checks, a nullness annotation directly on the captured type takes precedence over that bound.`
- Retest: The Javadoc of `visitCapturedType` and `resolveEffectiveUpperBound` state the same precedence between an annotation on a capture and its implicit upper bound.

### F16 minor: `wildcardUpperBound` no longer documents that `WildcardType.bound` may be null or stale, although it still depends on that field (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:66-69` · Confidence: high

- Problem: The Javadoc promises the bound of the corresponding type variable. The method returns `Object` where javac recorded no type variable, and the bound of a supertype's variable where the field was mutated. A maintainer could call it for a type argument read from a class file and get a wrong bound, without learning that `effectiveUpperBoundsForTypeArguments` exists for that case.
- Evidence:
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:64-65`: `Returns the effective upper bound of a wildcard, using the corresponding type variable's upper bound for unbounded wildcards and {@code super} wildcards.`
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:226-232` reads `wildcardType.bound` and falls back to `Symtab.instance(state.context).objectType`.
  - fact: The change removes the only explanation of the null case from this file: `Before JDK 23, javac does not associate wildcard type arguments read from classfiles with their corresponding formal type variables` (issue #1732).
- Proposed solution: State both limits on `wildcardUpperBound`: the result is `Object` where javac recorded no formal type variable, as before JDK 23 for wildcards read from class files (#1732), and it can come from a supertype's variable after javac mutates the field. Point callers that hold the containing type to `effectiveUpperBoundsForTypeArguments`.
- Retest: The Javadoc of `wildcardUpperBound` says what the method returns when `WildcardType.bound` is null, and names the method to use when the containing type is available.

### F17 minor: The `effectiveWildcardUpperBound` Javadoc says a captured wildcard yields the wildcard's upper bound, but the method now returns the capture's own bound (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:49-56` · Confidence: high

- Problem: The two differ where the declared bound is narrower than the wildcard's.
- Evidence:
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:46-47`: `For wildcards and captured wildcards, returns the wildcard's upper bound, recursing through nested wildcards and captures produced by javac.`
  - fact: For a `CapturedType`, `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:192` starts from `capturedType.getUpperBound()`. The previous body unwrapped the capture with `asWildcard` and used the wildcard's bound.
  - fact: JDK 21 javac, `Types.capture`, sets the bound of a capture of `? extends B` to `glb(Ti.getExtendsBound(), subst(Ui, A, S))`, the intersection with the declared bound.
- Proposed solution: Describe the two cases separately: a wildcard yields its upper bound, and a capture yields the capture's upper bound, which also includes the declared bound of the type parameter.
- Retest: The Javadoc of `effectiveWildcardUpperBound` states what a captured type returns, and the statement holds for a capture of `? extends Object` passed to `T extends Comparable<T>`.

## Held until the code is settled

### F26 nit: The headline "Avoid stale wildcard bounds after javac supertype inspection" names javac internals instead of the false `incompatible types` errors that the change removes (change-description)

no line · Confidence: high

- Problem: The headline becomes the subject of the squash commit. A reader of `git log --oneline` cannot tell from it that a false positive is fixed.
- Evidence:
  - fact: Subject of commit 9b9d489, the only headline the change states.
  - fact: AGENTS.md: "Pull requests are squash-merged: the description becomes the body of the single commit that lands on the target branch".
- Proposed solution: For example: `Fix false incompatible-types errors for wildcards with implicit upper bounds`.
- Retest: The headline names the behavior a NullAway user observes, in the imperative and in sentence case.

### F27 nit: The description ends in a test inventory and two `Tests:` command lines that the diff and CI already show (change-description)

no line · Confidence: high

- Problem: The description becomes the permanent commit body, where these lines tell a later reader nothing about why the code changed.
- Evidence:
  - fact: Commit 9b9d489: "Add regression coverage using a separately compiled generic queue and a companion checker that triggers the javac supertype inspection.", followed by `Tests: ./gradlew :nullaway:test --tests ...` and `Tests: ./gradlew :nullaway:buildWithNullAway`.
- Proposed solution: Drop the paragraph that starts with "Add regression coverage" and both `Tests:` lines. Keep `Fixes #1840` and the `Assisted-by:` trailer.
- Retest: The description has no list of added tests and no test command.

## Older than this change

### F32 major, pre-existing: An enhanced `for` loop over `SQ<?>` treats the elements as nullable, although `class SQ<E> extends ArrayList<E>` allows only non-null type arguments (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1168-1170` (outside the diff) · Confidence: high

- Problem: Dereferencing the loop variable gives a false error. No second checker is needed: converting the type to `Iterable` already replaces the type variable recorded on the wildcard when there are two or more steps.
- Evidence:
  - fact: Both revisions report `dereferenced expression 'o' is @Nullable` for the reproducer. They report nothing when the class implements `Iterable<E>` directly (a `CompilationTestHelper` case with `JSpecifyJavacConfig.withJSpecifyModeArgs`, run with `./gradlew --offline :nullaway:test --tests ...` on both revisions).
  - fact: The same false error appears for `It<String, ?>` with `abstract class It<T extends @Nullable Object, U extends T> implements Iterable<U>`.
  - fact: `getEnhancedForLoopElementType` converts the expression type with `asSuper` and then passes the bare wildcard to `effectiveWildcardUpperBound`, which reads `WildcardType.bound` (GenericsUtils.java:226).
- Reproducer:

  ```java
  static class SQ<E> extends ArrayList<E> {}

  static void m(SQ<?> c) {
    for (Object o : c) {
      // current: dereferenced expression 'o' is @Nullable
      // expected: no error
      o.toString();
    }
  }
  ```

- Proposed solution: Take the bound from the type of the expression as written: capture it with its declared nullness before converting it to `Iterable`, as F28 describes, and read the bound of the resulting capture.
- Retest: The reproducer gives no error. Neighbor that also fails at the reviewed head: a loop over `It<String, ?>` with `abstract class It<T extends @Nullable Object, U extends T> implements Iterable<U>` gives no error. Control: `It<E extends @Nullable Object>` with `It<?>` is still reported.
- Disposition: follow_up
- Follow-up: not filed

### F7 minor, pre-existing: The incompatible-types message can name the wrong type variable: after another checker inspects the type, and where an earlier wildcard has a different bound that does not conflict (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:555-565` (outside the diff) · Confidence: high

- Problem: The first case points the user to a JDK supertype that does not appear in their code, the second to a type argument that is fine.
- Evidence:
  - fact: The message for the reproducer ends in `source wildcard is the type argument for type variable E of Q` when NullAway runs alone, and in `source wildcard is the type argument for type variable E of AbstractList` when `BytecodeGenericsTests.TypeInspectionChecker` runs first (`E of Collection` with a checker that calls `Types.closure`). The base gives the same two messages (a `CompilationTestHelper` case with `JSpecifyJavacConfig.withJSpecifyModeArgs`, run with `./gradlew --offline :nullaway:test --tests ...` on both revisions).
  - fact: `captureProvenanceDescription` takes the variable from `capturedType.wildcard.bound` (`GenericsChecks.java:555`), and `wildcardBoundMismatch` computes the printed bounds from the bare wildcards (`GenericsChecks.java:518-519`).
  - fact: Without another checker, `D<String, ? extends Object, ? extends Object> q = id(p)` for `D<String, ?, ?> p` and `D<T extends @Nullable Object, U extends T, W extends @Nullable Object>` is rightly reported because of `W`. The message on both revisions says `source wildcard upper bound is @Nullable String; source wildcard is the type argument for type variable U of D`, although `U` is bounded by `String` here.
  - fact: `GenericMethodTests.java:1540` expects `type variable T of Box` and `GenericMethodTests.java:1568` expects `T of Holder` for a capture inside a `Foo`. The variable at the same index of the compared type would be the one of `Foo`.
  - fact: A trial version of the solution below, on top of the one in F28, gives the messages quoted there, and the existing `*.jspecify.*` tests pass.
- Reproducer:

  ```java
  // TypeInspectionChecker runs before NullAway
  static class Q<E extends @Nullable Object> extends ArrayList<E> {}
  static <T extends @Nullable Object> Q<T> id(Q<T> q) { return q; }

  static void m(Q<?> q) {
    // current:  ... is the type argument for type variable E of AbstractList)
    // expected: ... is the type argument for type variable E of Q)
    Q<? extends Object> x = id(q);
  }
  ```

- Proposed solution: `firstWildcardBoundMismatch` has the containing class types when it walks the arguments. It should take the bounds from `effectiveUpperBoundsForTypeArguments` and skip a pair whose source bound is a subtype of the target bound. For the name, it should keep the type variable recorded on the capture, unless the compared class or a supertype of it declares that variable; only then does the variable at that index apply. The bounds are right for a capture from another type only once F4 is fixed.
  
  The message for the reproducer then reads: `incompatible types: Q<capture of ?> cannot be converted to Q<? extends Object> (target wildcard upper bound is Object; source wildcard upper bound is @Nullable Object; source wildcard is the type argument for type variable E of Q)`. For `D`, it reads: `incompatible types: D<String, capture of ?, capture of ?> cannot be converted to D<String, ? extends Object, ? extends Object> (target wildcard upper bound is Object; source wildcard upper bound is @Nullable Object; source wildcard is the type argument for type variable W of D)`.
- Retest: With the type-inspecting checker enabled, the message for the reproducer names `type variable E of Q`, the same text as without it. The message for the `D` case names `type variable W of D`. A capture that came from another type keeps its own variable, as `GenericMethodTests.java:1540` and `:1568` expect.
- Disposition: follow_up
- Follow-up: not filed

### F33 minor, pre-existing: The wildcard in `X<String>.In<?>` is treated as nullable when `In<U extends T>` is an inner class of `X<T extends @Nullable Object>`, although `T` is `String` here (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:291-295` · Confidence: high

- Problem: Assignments and member reads are falsely reported.
- Evidence:
  - fact: Both revisions: `incompatible types: X<String>.In<?> cannot be converted to X<String>.In<? extends Object>` for the assignment and `dereferenced expression 'i.get()' is @Nullable` for the read (a `CompilationTestHelper` case with `JSpecifyJavacConfig.withJSpecifyModeArgs`, run with `./gradlew --offline :nullaway:test --tests ...` on both revisions).
  - fact: JDK 25 `com.sun.tools.javac.code.Types.capture` substitutes only the type parameters of the class itself (`List<Type> A = G.getTypeArguments();`, then `subst(Ui, A, S)`), so the bound stays `T`. `upperBoundIsNullable` then follows `T` to its `@Nullable Object` bound.
  - fact: A trial version that substitutes the enclosing type arguments too removes both errors once the receiver is captured before `memberType`, and still reports `X<@Nullable String>.In<?>`. Without that capture, the member read is still reported.
- Reproducer:

  ```java
  static class X<T extends @Nullable Object> {
    class In<U extends T> {
      U get() { throw new RuntimeException(); }
    }
  }

  static void m(X<String>.In<?> i) {
    // current: incompatible types; expected: no error
    X<String>.In<? extends Object> j = i;
    // current: dereferenced expression 'i.get()' is @Nullable; expected: no error
    i.get().toString();
  }
  ```

- Proposed solution: When the declared bound is computed for a wildcard, substitute the type arguments of the enclosing types as well as those of the class, before deciding whether the bound is nullable. The member read sees only the wildcard, so the receiver has to be captured with that bound before the member's type is computed, as F28 describes.
- Retest: Both lines of the reproducer give no error, and the assignment is still reported for `X<@Nullable String>.In<?>`.
- Disposition: follow_up
- Follow-up: not filed

### F34 minor, pre-existing: Reading a value whose bound is `@NonNull T` is reported as `@Nullable` when `T` itself may be nullable (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3627-3642` (outside the diff) · Confidence: high

- Problem: The `@NonNull` on the use of the type variable is ignored, so a safe dereference or enhanced `for` loop is falsely reported.
- Evidence:
  - fact: Both revisions: `dereferenced expression 'p.get()' is @Nullable` for the reproducer. The same false report appears for `Foo<? extends @NonNull T>` with `T get()`, and for `o` in `for (Object o : l)` over a `List<@NonNull T>` (a `CompilationTestHelper` case with `JSpecifyJavacConfig.withJSpecifyModeArgs`, run with `./gradlew --offline :nullaway:test --tests ...` on both revisions).
  - fact: `getTypeNullnessForRead` returns early only for `NULLABLE` (GenericsChecks.java:3627-3629). For any other type variable it follows the variable's upper bound (:3636-3641), without checking for an explicit `@NonNull`.
  - fact: With a trial check that returns `NONNULL` for an explicit `@NonNull` before the bound is followed, all three reports disappear, the controls with an unannotated `T` are still reported, and the existing `*.jspecify.*` tests pass.
- Reproducer:

  ```java
  static class P<T extends @Nullable Object, V extends @NonNull T> {
    V get() { throw new RuntimeException(); }
  }

  static void m(P<@Nullable String, ?> p) {
    // current: dereferenced expression 'p.get()' is @Nullable; expected: no error
    p.get().toString();
  }
  ```

- Proposed solution: In `getTypeNullnessForRead`, let an explicit `@NonNull` on the type decide the result, as an explicit `@Nullable` already does, before following any upper bound.
- Retest: The reproducer gives no error, and neither does `for (Object o : l) { o.toString(); }` over a `List<@NonNull T>` in a method with `<T extends @Nullable Object>`. The same loop over a `List<T>` is still reported.
- Disposition: follow_up
- Follow-up: not filed

### F35 minor, pre-existing: A wildcard for `T extends @Nullable Number & @Nullable Serializable` is treated as non-null, so an unsafe assignment and an unsafe dereference are not reported (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:338-348` (outside the diff) · Confidence: high

- Evidence:
  - fact: Both revisions report nothing for the reproducer. With the single bound `T extends @Nullable Number`, both lines are reported (a `CompilationTestHelper` case with `JSpecifyJavacConfig.withJSpecifyModeArgs`, run with `./gradlew --offline :nullaway:test --tests ...` on both revisions).
  - fact: `upperBoundIsNullable` reads the annotations of the bound itself (GenericsUtils.java:338-344) and has no case for an intersection, whose annotations are on its components.
  - fact: The same reading rejects legal code: `new I<@Nullable Integer>()` reports `Generic type parameter cannot be @Nullable, as type variable T of type com.uber.Test.I does not have a @Nullable upper bound`, from `getTypeParamsWithNullableUpperBound` (GenericsChecks.java:299-314).
  - fact: With a trial case that treats an intersection as nullable when every component is `@Nullable`, both lines are reported, a bound with only one `@Nullable` component stays silent, and the existing `*.jspecify.*` tests pass.
- Reproducer:

  ```java
  static class I<T extends @Nullable Number & java.io.@Nullable Serializable> {
    T get() { throw new RuntimeException(); }
  }

  static void m(I<?> i) {
    // expected on both lines: a report, as for `T extends @Nullable Number`; current: none
    I<? extends Number> j = i;
    i.get().toString();
  }
  ```

- Proposed solution: In `upperBoundIsNullable`, treat an intersection bound as nullable only when every component is nullable, deciding each component by the same rules as a single bound. Read an intersection the same way in `getTypeParamsWithNullableUpperBound`, so that a nullable type argument is accepted.
- Retest: Both lines of the reproducer are reported, and `new I<@Nullable Integer>()` is accepted. With `T extends @Nullable Number & Serializable`, neither line is reported.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- The text of issue #1840 was not available, so whether its reported symptom matches what `Fixes #1840` claims was judged from the commit message alone.
- No copy of the JSpecify specification was available, so the expected nullness of a substituted `@Nullable T` bound was judged from the base's behavior and the repository's own substitution code.
- All probes ran on the default test JDK (25), so whether they behave the same on JDK 17 and 21 is not known.
