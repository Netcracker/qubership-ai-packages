# Review ledger: Avoid stale wildcard bounds after javac supertype inspection

/var/tmp/eval-247/tmp/tmp.rWwKc98VOX/repo · revision 808427ba636e0b00dcebf8e7cc7dd9cc56870ef8

Result: REQUEST_CHANGES (8 major, 10 minor, 8 nit)
Axes run: correctness (single, profile medium, not read: 0 of 328 lines (0%), scanned only: 0, shards/unread.md), change-description (single, profile medium), tests (single, profile medium, not read: 0 of 518 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium, not read: 0 of 328 lines (0%), scanned only: 0, shards/unread.md), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium, not read: 0 of 328 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium, not read: 0 of 328 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium, not read: 0 of 328 lines (0%), scanned only: 0, shards/unread.md), result-fidelity (group-2, profile medium), measurements (124 of 129 changed lines run; 80 of 115 mutants killed, 35 survived; :nullaway:test and :nullaway:buildWithNullAway passed), family-sweep (wildcard-bound swept, root cause F23); skipped: problem-fit (a bug fix; the description claims no speed, capacity or usability benefit and answers no feature request), security (no trust boundary, input handling, secret or dependency changed), concurrency-lifecycle (no thread, lock, shared state or resource ownership changed), formats (no hand-written format changed), helm-charts (no Helm chart changed), agent-instructions (no instruction file or decision record changed); failed: none
Not checked: Tests and probes did not run on JDK 21, so how the change handles wildcards read from class files without their formal type variables (JDKs before 23) is unchecked

## Class C1: Wildcard and capture bounds are computed differently by each consumer

Root cause: No single computation derives a wildcard's or capture's effective upper bound and its nullness from the type as written (F23), so each consumer uses the containing type, the capture, direct annotations, or the mutable `WildcardType.bound`.

### F1 major: The `isSameType` guard drops a declared bound's nullability whenever substitution changes the bound type, so NullAway now misses real errors and reports a new false one (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:276-278` · Confidence: high

- Problem: With `class B<T, U extends @Nullable T>`, the wildcard in `B<String, ?>` now gets the bound `String` instead of `@Nullable String`. The default nullable bound of `@NullUnmarked` declarations is lost the same way, including for self-referential bounds such as `T extends Comparable<T>`.
- Evidence:
  - fact: `GenericsUtils.java:276-277` returns the computed bound unchanged when `!state.getTypes().isSameType(upperBound, formalTypeVar.getUpperBound())`, so neither the declared annotation nor `upperBoundIsNullable` is consulted.
  - fact: Compiled with NullAway in JSpecify mode at base and head: `f` reports `incompatible types: B<String, ?> cannot be converted to B<String, ? extends String>` at base and nothing at head; `g` reports nothing at base and `incompatible types: B<String, ? extends @Nullable String> cannot be converted to B<String, ?>` at head; `h` reports `incompatible types: C<?> cannot be converted to C<? extends Object>` at base and nothing at head.
  - fact: The new test `unboundedWildcardUsesSubstitutedDependentFormalBound` covers `U extends T` in marked code and `UnmarkedPair<?, ?>`, but no `@Nullable` dependent bound and no `UnmarkedPair<String, ?>`.
- Reproducer:

  ```java
  @NullMarked class Test {
    static class B<T, U extends @Nullable T> {}
    static void f(B<String, ?> p) {
      B<String, ? extends String> t = p; // head: no error; base: error (expected)
    }
    static void g(B<String, ? extends @Nullable String> p) {
      B<String, ?> t = p; // head: error; base: no error (expected)
    }
    @NullUnmarked static class C<T extends Comparable<T>> {}
    static void h(C<?> p) {
      C<? extends Object> t = p; // head: no error; base: error
    }
  }
  ```

- Proposed solution: Fixed by F23: the one computation has to combine the declared bound's nullness with the substituted bound, whatever Java type substitution gives it. If F23 is deferred, the change takes out the `isSameType` early return's effect, so that declared and default nullness apply as at the base.
- Retest: In JSpecify mode: `f` reports an error, `g` reports none, and `C<?>` to `C<? extends Object>` with `@NullUnmarked class C<T extends Comparable<T>>` reports an error. `Pair<String, ?>` to `Pair<String, ? extends String>` with marked `U extends T` still reports none.

### F2 major: Generic method inference still reads the mutable `WildcardType.bound`, so passing a `SeparatelyCompiledQueue<?>` to a generic method after another checker's type inspection still reports a false nullness error, which the description says wildcard containment no longer does (correctness,change-reach,intent-scope,change-description)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:220-234` · Confidence: high

- Problem: Only the identical-nullability check (`CheckIdenticalNullabilityVisitor`) takes bounds from the containing type. Inference still gets the rewritten bound, and a reader of the squash commit would take every containment check to be fixed.
- Evidence:
  - fact: Description: "Compute fresh capture conversions of the containing parameterized types when wildcard containment needs an implicit upper bound. Use the resulting capture variable upper bounds instead of the mutable wildcard field".
  - fact: `GenericsUtils.java:226`: `formalTypeVariable = wildcardType.bound != null ? wildcardType.bound : formalTypeVariable;`. `ConstraintSolverImpl.java:255`, `:288` and `:301` reach it through `GenericsUtils.wildcardUpperBound`.
  - fact: With the change's `TypeInspectionChecker` run before NullAway, `take(queue)` reports `inference failure: type variable T is constrained to be @Nullable, but its upper bound requires it to be @NonNull` for a parameter `SeparatelyCompiledQueue<T>` and for `SeparatelyCompiledQueue<? extends T>`. Both compile cleanly without that checker.
  - fact: The same two calls fail the same way at the base e12c544c, so the change leaves this path as it was.
- Reproducer:

  ```java
  // run with the TypeInspectionChecker added in BytecodeGenericsTests
  static <T> void take(SeparatelyCompiledQueue<T> q) {}
  static void f(SeparatelyCompiledQueue<?> queue) {
    take(queue); // actual: inference failure: type variable T is constrained to be @Nullable; expected: no error
  }
  ```

- Proposed solution: Fixed by F23: inference has to get the same contextual bound as the containment check. If F23 is deferred, narrow the description to the identical-nullability check, say that inference still reads `WildcardType.bound`, and file an issue for it.
- Retest: With the type-inspection checker running before NullAway, passing a `SeparatelyCompiledQueue<?>` to `<T> void take(SeparatelyCompiledQueue<T>)` and to `<T> void take(SeparatelyCompiledQueue<? extends T>)` reports nothing; or the description limits the fix to the identical-nullability check and names inference as not covered, with an issue that tracks it.

### F3 major: Correct code that compiled cleanly now gets `incompatible types` errors when a `? extends Object` value comes back from a generic method and the type parameter has a `@Nullable` declared bound (compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:191-199` · Confidence: high

- Problem: For a captured `? extends X`, the bound is now javac's capture upper bound, which can carry the declaration's `@Nullable` even where `X` is non-null. Even `N<? extends Object> y = id(n);` is rejected.
- Evidence:
  - fact: The reproducer's four statements report nothing at base e12c544c. At head all four report, for example `incompatible types: N<capture of ? extends Object> cannot be converted to N<? extends Object>`. The direct assignment `N<? extends Number> z = n;` is clean at both.
  - fact: `GenericsUtils.java:192-199` takes `capturedType.getUpperBound()` for a captured `extends` wildcard and only restores the explicit annotations of the extends bound onto it. Reverting `TypeSubstitutionUtils.java` and `GenericsChecks.java` to the base leaves the four errors.
  - inference: javac's capture bound would be the glb of `Object` and `@Nullable Number`, and restoring from an unannotated extends bound would leave the `@Nullable` in place.
- Reproducer:

  ```java
  @NullMarked
  class Test {
    static class N<E extends @Nullable Number> {}
    static class P<T extends @Nullable Object, U extends T> {}
    static <T> T id(T x) { return x; }
    static <T> void use(N<? extends Number> n) {}
    // base: no diagnostics; head: one incompatible-types error on each call of id
    static void a(N<? extends Object> n) { N<? extends Object> y = id(n); }
    static void d(N<? extends Object> n) { N<? extends Number> z = id(n); }
    static void g(P<@Nullable String, ? extends Object> p) { P<@Nullable String, ? extends Object> y = id(p); }
    static void h(N<? extends Object> n) { use(id(n)); }
  }
  ```

- Proposed solution: Fixed by F23: the bound of a captured `? extends X` has to be nullable only when both `X` and the declared bound permit `null`. If F23 is deferred, the change stops taking the bound of an explicit `extends` capture from javac's capture bound.
- Retest: The four statements report nothing, and so does `N<? extends Object> y = id(id(n));` with `E extends @Nullable CharSequence`; a `? extends @Nullable Object` source assigned to `N<? extends Number>` is still reported.

### F7 major: A `@Nullable` result of a generic method inferred from a wildcard argument is no longer reported when dereferenced, so NullAway now misses a real null dereference (intent-scope,correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:503-517` · Confidence: high

- Problem: The inferred `@Nullable` now lands on the capture's upper bound, while the return-nullness check reads only annotations directly on the substituted return type.
- Evidence:
  - fact: `TypeSubstitutionUtils.java:507-512` puts the synthetic annotation on `t.getUpperBound()` only; `GenericsChecks.java:2980-2981` tests `getTypeNullness(substitutedReturnType)`, which looks only at the type's own annotations (`GenericsChecks.java:3592-3598`).
  - fact: `unbox(b).hashCode()` with `Box<?>`, with `Box<? extends @Nullable String>`, with `var x = unbox(b); x.hashCode();`, and `unbox(make()).hashCode()` with `static Box<?> make()` report nothing at head; restoring only `TypeSubstitutionUtils.java` to base e12c544c brings the dereference errors back (the first three; the `make()` case was checked against all base main sources).
  - fact: With `TypeSubstitutionUtils.java` and `GenericsChecks.java` reverted to the base, `:nullaway:test` runs 1110 tests and only `GenericMethodTests.capturedTypeAtNullUnmarkedBoundary` fails, on the message text `Foo<capture of ?>` versus `Foo<@Nullable capture of ?>`.
  - fact: No commit message mentions synthetic or inferred annotations; the first one speaks of "preserving explicit nullness restored during type substitution".
  - fact: The `unbox(b).hashCode()` calls with `Box<?>` and `Box<? extends @Nullable String>`, also through `var x`, are reported at base e12c544c and with only `TypeSubstitutionUtils.java` taken from the base, and are silent at head.
- Reproducer:

  ```java
  @NullMarked class Test {
    static class Box<E extends @Nullable Object> { E get() { throw new RuntimeException(); } }
    static <V extends @Nullable Object> V unbox(Box<V> b) { return b.get(); }
    static void f(Box<?> b) { unbox(b).hashCode(); } // head: no error; base and expected: dereferenced expression is @Nullable
  }
  ```

- Proposed solution: Fixed by F23: the return-nullness check has to see the inferred nullability that now sits on the capture's upper bound. If F23 is deferred, take the `visitCapturedType` rewrite of the upper bound out of this change. Whatever stays of it needs a test that fails without it and a sentence in the description.
- Retest: `unbox(b).hashCode()` reports a dereference for `Box<?>` and `Box<? extends @Nullable String>`, also through `var x`; with `Box<? extends String>` it reports nothing. If the new branch in `visitCapturedType` stays, a test fails without it on something other than the printed annotation, and the description names its behavior.

### F23 major: The upper bound of a wildcard or capture, and its nullness, is decided in many places from different information (the containing type, the capture, direct annotations, or the mutable `WildcardType.bound`), so they disagree (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:183-189` · Confidence: high

- Problem: One value gets different nullness in assignment checks, reads, lambda target types, inference, and diagnostics, which produces both false errors and missed null dereferences. Changing one path alone moves the disagreement, as between lambda grounding and the containment check.
- Evidence:
  - fact: Containment uses a capture of the (super)type (`GenericsUtils.java:111-114`); reads, grounding, inference and the diagnostic use a lone wildcard and `wildcard.bound` (`GenericsUtils.java:226`); the return-nullness check reads only direct annotations (`GenericsChecks.java:2981`).
  - fact: Probes at head show false errors for `Q<?>` to `Base<? extends Object>`, `F<Object, ?>` lambdas and `Pair<String, ?>` reads, and a missed dereference for `unbox(b)` with `Box<?>`.
- Proposed solution: Compute the bound once, in `GenericsUtils`: capture each expression or target type as written, before any supertype or member lookup, and give each capture a bound that combines the substituted declared bound with explicit, default, library-model, and inferred nullness. For `? extends S`, that bound is nullable only when both `S` and the declared bound permit `null`. Library-model and substitution nullness has to be carried on the type itself, not only in `WildcardType.bound`, which javac can rewrite. Have every consumer ask this one computation, following type-variable bounds where a non-null value is required, instead of reading `WildcardType.bound`, a lone wildcard, or direct annotations. Sites: `nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:66`, `nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:101-105`, `nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:280`, `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:49`, `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:67`, `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:87`, `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:183`, `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:270`, `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:313`, `nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:416`, `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1169`, `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2922`, `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2981`, `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3566`, `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3625`, `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:518`, `nullaway/src/main/java/com/uber/nullaway/generics/ConstraintSolverImpl.java:253`, `nullaway/src/main/java/com/uber/nullaway/generics/ConstraintSolverImpl.java:288`, `nullaway/src/main/java/com/uber/nullaway/generics/ConstraintSolverImpl.java:301`, `nullaway/src/main/java/com/uber/nullaway/generics/ConstraintSolverImpl.java:460-481`, `nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:368`, `nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:394`, `nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:458`, `nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:502`, `nullaway/src/main/java/com/uber/nullaway/librarymodel/AddAnnotationToNestedTypeVisitor.java:92`, `nullaway/src/main/java/com/uber/nullaway/librarymodel/AddAnnotationToNestedTypeVisitor.java:138`.
- Retest: For each of `Q<?>` with `Q<E> extends Base<E>`, `Pair<String, ?>` with `U extends T`, and `Box<?>` with a nullable `E`: assignment, member read, enhanced-for, lambda target, and generic-method argument give the same nullness, in tests that include the type-inspection checker.

### F24 major: Passing a `Q<?>` where a wildcard of its supertype is expected is now rejected, because the implicit bound is taken from a capture of the supertype `Base<?>` and `Q`'s own non-null bound is lost (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:103-105` · Confidence: high

- Problem: It happens whenever a subclass declares a narrower bound than the supertype, such as `class Q<E> extends Base<E>` with `Base<E extends @Nullable Object>`, or any non-null generic queue passed as `AbstractQueue<? extends Object>`. Correct code that compiled before now fails.
- Evidence:
  - fact: `CheckIdenticalNullabilityVisitor.java:103-105` calls `effectiveUpperBoundsForTypeArguments` on `rhsTypeAsSuper`, so `GenericsUtils.java:113` runs `state.getTypes().capture(...)` on `Base<?>`, whose formal is `E extends @Nullable Object`, not on `Q<?>`.
  - fact: Both statements compile cleanly with the main sources of base e12c544c and report `incompatible types` at head; for `f`: `Q<?> cannot be converted to Base<? extends Object> (Q<?> is a subtype of Base<?>)`.
  - fact: `java.util.AbstractQueue<? extends Object> f(SeparatelyCompiledQueue<?> q) { return q; }` likewise is clean at base and rejected at head.
  - fact: An interface supertype with one intermediate class (`N<?>` to `I<? extends Object>`, where `N<E> extends M<E>` and `M<E> implements I<E>`) is also clean at base and rejected at head.
- Reproducer:

  ```java
  @NullMarked class Test {
    static class Base<E extends @Nullable Object> {}
    static class Q<E> extends Base<E> {}
    static Base<? extends Object> f(Q<?> q) { return q; } // head: incompatible types; base and expected: no error
    static <V> void take(Base<? extends V> b) {}
    static void g(Q<?> q) { take(q); }                    // head: incompatible types; base and expected: no error
  }
  ```

- Proposed solution: Fixed by F23: the implicit bound has to come from the source type as written, before it is viewed as the target's supertype. If F23 is deferred, the change stops capturing the supertype `rhsTypeAsSuper`, so that these conversions compile again.
- Retest: In JSpecify mode `f` and `g` report nothing, and so does the same hierarchy with an interface as the supertype and one more intermediate class; with `class Q<E extends @Nullable Object>` the return in `f` is still reported.

### F25 major: The containment check now ignores a nullness that a library model puts on the bound of an unbounded wildcard, because it recomputes the bound from a capture of the declaration (correctness,compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:111-114` · Confidence: high

- Problem: A library model that marks the bound of a returned `Foo<?>` as `@NonNull` (a `WILDCARD_BOUND` path entry) no longer lets the value flow into `Foo<? extends Object>`, a new error on code that compiled before. Library models and substitution record such annotations only in `WildcardType.bound`, which this path no longer reads.
- Evidence:
  - fact: `AddAnnotationToNestedTypeVisitor.java:104-116` writes the modeled annotation through `replaceUnboundedWildcardUpperBound`, which stores it in `wildcard.bound`.
  - fact: `GenericsUtils.java:111-114` takes the bound from `capture(classType)`, built from the class declaration's formals, and `GenericsUtils.java:147` passes the declaration formal, so `wildcard.bound` is never consulted.
  - fact: With that method and model added to the test library and run under `OnlyNullMarked=true`, the return reports `incompatible types: UnboundWildcards<capture of ?> cannot be converted to UnboundWildcards<? extends Object>` at head and nothing with the base main sources.
  - fact: Passing `UnboundWildcards.plainWildcard()` to a `UnboundWildcards<? extends Object>` parameter is likewise clean with the base main sources and rejected at head.
- Reproducer:

  ```java
  // unmarked library class UnboundWildcards<T>:
  //   static UnboundWildcards<?> plainWildcard();
  // library model: NONNULL at TYPE_ARGUMENT 0, WILDCARD_BOUND 0 of the return type
  @NullMarked class Test {
    UnboundWildcards<? extends Object> contain() {
      return UnboundWildcards.plainWildcard(); // head: incompatible types; base and expected: no error
    }
  }
  ```

- Proposed solution: Fixed by F23: nullness that a library model or substitution puts on a wildcard's bound has to reach the containment check. If F23 is deferred, the containment check goes back to reading the bound recorded on the wildcard for such wildcards.
- Retest: The reproducer reports nothing, and so does passing `UnboundWildcards.plainWildcard()` to a parameter of type `UnboundWildcards<? extends Object>`.

### F26 major: Lambdas and method references targeting a functional interface with a dependent bound, such as `F<Object, ?>`, now get a false `incompatible types` error (correctness,compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:427-431` · Confidence: high

- Problem: With `interface F<T extends @Nullable Object, U extends T>`, the ground target type takes `?` as `U`'s declared bound `T`, unsubstituted and therefore nullable, while the containment check now takes it as `Object` from the capture. The two no longer agree.
- Evidence:
  - fact: `GenericsUtils.java:431` calls `wildcardUpperBound`, which has no containing type and uses `formalTypeVariable.getUpperBound()` as declared (`GenericsUtils.java:226-230`); `CheckIdenticalNullabilityVisitor.java:101-105` computes the bound from the capture of `F<Object, ?>`.
  - fact: With `interface G<T extends @Nullable Object, U extends T> { void accept(U u); }`, at head the reproducer, `take(x -> {})` with `take(G<Object, ?> g)`, and `G<Object, ?> c = Test::use;` (`static void use(Object o)`) each report a `... @Nullable Object> cannot be converted to ...<Object, ?>` error; with the base main sources the first two are clean and the third reports only its parameter-nullness error.
- Reproducer:

  ```java
  @NullMarked class Test {
    interface F<T extends @Nullable Object, U extends T> { U get(); }
    static void f() {
      F<Object, ?> c = () -> new Object(); // head: F<Object, @Nullable Object> cannot be converted to F<Object, ?>; base and expected: no error
    }
  }
  ```

- Proposed solution: Fixed by F23: grounding and the containment check have to use the same bound, with the containing type's arguments substituted into dependent formal bounds. If F23 is deferred, the containment check stops taking dependent bounds from the capture, so that the two agree as at the base.
- Retest: With `F` as in the reproducer, the lambda return reports nothing. With `interface G<T extends @Nullable Object, U extends T> { void accept(U u); }`: `take(x -> {})` for `take(G<Object, ?> g)` reports nothing; `G<Object, ?> c = Test::use;` with `static void use(Object o)` reports no `incompatible types` error; `G<@Nullable Object, ?> c = x -> x.hashCode();` still reports the dereference.

### F4 minor: The wildcard-mismatch diagnostic computes its bounds separately from the check, so it can print bounds that contradict the rejection (result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:518-519` (outside the diff) · Confidence: medium

- Problem: The check now uses `effectiveUpperBoundsForTypeArguments`, while the message still calls `wildcardUpperBound` on each wildcard. A user reads `source wildcard upper bound is Object` for a value rejected because its bound was taken as nullable.
- Evidence:
  - fact: At head, `N<? extends Number> z = id(n);`, with `n` of type `N<? extends Object>` and `E extends @Nullable Number`, reports `(target wildcard upper bound is Number; source wildcard upper bound is Object; ...)`. At base it reports nothing.
  - fact: `N<? extends Object> y = id(n);` reports `N<capture of ? extends Object> cannot be converted to N<? extends Object>` with no parenthetical.
  - inference: The observed contradictions are on rejections that are themselves wrong. Correct rejections of dependent bounds (`Pair<T, U extends T>`) that were probed print the same bounds at base and head, but the two computations can still diverge for other inputs.
- Proposed solution: Fixed by F23: the message has to print the bounds that the containment check compared. If F23 is deferred, this is deferred with it.
- Retest: No rejected assignment prints a source wildcard bound that the printed target bound admits, and a rejection caused by bounds names the bounds the check compared: for `N<? extends Number> z = id(n);` above, either no error or bounds that explain it.

## Class C3: The synthetic-annotation branch for captures is unexplained and unguarded

Root cause: The new branch in `visitCapturedType` was added without a stated behavior that a test or comment pins down.

### F12 minor: No test fails if the synthetic-annotation rewrite of captures also runs with wildcard handling off (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:503-504` · Confidence: medium

- Problem: Wildcard handling is off unless experimental JSpecify support or its flag is set, so the guard decides what most JSpecify-mode users get, and nothing checks it.
- Evidence:
  - fact: PIT: line 504 survived with `config.handleWildcardGenerics()` forced true, reached by 45 tests.
  - fact: ErrorProneCLIFlagsConfig.java:313: `flags.getBoolean(FL_HANDLE_WILDCARD_GENERICS).orElse(jspecifyExperimental)`.
- Proposed solution: Add a case with HandleWildcardGenerics=false whose diagnostics differ if the capture's upper bound is rewritten, or show that no input can tell.
- Retest: A test with wildcard handling off fails when the guard is removed, or the guard is shown to have no observable effect.

### F14 minor: Can a synthetic annotation from a library model or a declaration default reach `visitCapturedType`, which treats every one as inferred nullability? (question) (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:507-509` · Confidence: medium

- Problem: The comment there, and the method's Javadoc, justify moving the annotation to the capture's upper bound only for inferred nullability. The Javadoc also omits that the branch applies only with wildcard handling enabled.
- Evidence:
  - fact: `getSyntheticNullableAnnotType` is used at `LibraryModelsHandler.java:592` and `:610` (library models) and `GenericsUtils.java:294` (declaration upper-bound default), besides inference.
  - fact: `TypeSubstitutionUtils.java:504`: `config.handleWildcardGenerics() ? getDirectSyntheticNullnessAnnotation(other) : null`.
- Retest: The answer: either these annotations cannot reach the branch, with the reason stated in the comment, or they can, and the comment and Javadoc cover every source and the wildcard-handling condition.

## Findings without a class

### F5 minor: No test fails if an explicit annotation on a capture is no longer restored onto its upper bound (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:203-209` · Confidence: high

- Problem: The commit message says explicit nullness restored during type substitution is preserved. Without this restore NullAway misses a real mismatch, and the whole suite stays green.
- Evidence:
  - fact: PIT over the full `:nullaway:test`: the condition at `GenericsUtils.java:204` survived replacement by false (58 tests reach it).
  - fact: With `if (false)` at `GenericsUtils.java:204`, the diagnostic on the `wrap(bar)` line of the reproducer disappears; at head it is reported.
- Reproducer:

  ```java
  static class Foo<E extends @Nullable Object> {}
  static class Bar<E> {}
  static <T> Foo<@Nullable T> wrap(Bar<T> b) { throw new RuntimeException(); }

  static void f(Bar<?> bar) {
    // BUG: Diagnostic contains: incompatible types
    Foo<? extends Object> x = wrap(bar); // head: reported; with the restore removed: silent, suite passes
  }
  ```

- Proposed solution: Add a test in which the annotation on the capture is the only source of nullability: the capture's own formal is non-null and the type-variable use is `@Nullable T`.
- Retest: A test with the reproducer's source passes at the head and fails when the capture's direct annotation is not applied to its effective upper bound.

### F6 minor: The new expectations of the two Flow tests pass on the base code, so nothing asserts that the second diagnostic is gone (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java:1475-1478` · Confidence: high

- Problem: Before the change the `return` reported an inference failure and an `incompatible types` follow-on; now only the first. The harness accepts extra diagnostics on a matched line, so the follow-on can come back unnoticed. The same holds for `identicalLookingWildcardNestedInArrayErrorMessage`.
- Evidence:
  - fact: Both Flow tests pass at head and also with `nullaway/src/main` taken from the base.
  - fact: On the base, the first test's source reports on the `return` statement both `inference failure: type variable V is constrained to be @Nullable` and `incompatible types: Flux<capture of ?> cannot be converted to Flux<?>`; at head only the first.
  - fact: With the statement split as in the reproducer, the base reports the `incompatible types` error on the `return (` line, which has no expected diagnostic.
- Reproducer:

  ```java
  return (
      // BUG: Diagnostic contains: inference failure: type variable V is constrained to be @Nullable
      asFlux((Flow<?>) source));
  ```

- Proposed solution: Put the return check's position on a line of its own, in both tests, so that the follow-on diagnostic is an unexpected error.
- Retest: Both Flow tests fail when run against the base main sources and pass at the head.

### F8 minor: For `asFlux((Flow<?>) source)`, no remaining diagnostic says which wildcard makes `V` `@Nullable` (telemetry)

`nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java:1475-1478` · Confidence: medium

- Problem: The cause is the implicit `@Nullable` bound of the unmarked `Flow`'s type parameter. The `incompatible types` follow-on that the change removes was the only line that named it.
- Evidence:
  - fact: At base the statement reports the `inference failure` and also `incompatible types: ... (target wildcard upper bound is Object; source wildcard upper bound is @Nullable Object; source wildcard is the type argument for type variable U of Flow)`. At head it reports only `inference failure: type variable V is constrained to be @Nullable, but its upper bound requires it to be @NonNull`.
  - inference: The test needs a new comment to explain the cause, which a user does not have.
- Proposed solution: Where a wildcard's bound forces the constraint, name it in the failure, which needs the solver to keep that wildcard with the constraint. For this input: `inference failure: type variable V is constrained to be @Nullable, but its upper bound requires it to be @NonNull (the wildcard in Flow<?> has upper bound @Nullable Object; it is the type argument for type variable U of Flow)`.
- Retest: The diagnostic for this input names the wildcard or `Flow`'s type parameter as the source of `@Nullable`.

### F9 minor: The description does not say that two diagnostics change even with no other checker running (change-description)

no line · Confidence: high

- Problem: It presents only a fix for a false report after another checker runs, so the squash commit does not record why these outputs change.
- Evidence:
  - fact: `asFlux((Flow<?>) source)` reported an `inference failure` and an `incompatible types` error at base and reports only the inference failure at head (`WildcardTests.weirdErrorMessageReducedFromSpring`, and the array variant after it).
  - fact: `GenericMethodTests.capturedTypeAtNullUnmarkedBoundary` now expects `Foo<capture of ?>` where the base expected `Foo<@Nullable capture of ?>`.
- Proposed solution: Add to the description, for example: `A call such as asFlux((Flow<?>) source) now reports only the inference failure, not also an incompatible types error. A mismatch message that printed Foo<@Nullable capture of ?> can now print Foo<capture of ?>.`
- Retest: The description states both changed diagnostics, or the base expectations of these tests pass again.

### F10 minor: Is there an input where the capture-to-formal map changes a result? No test fails when the map is left empty (question) (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:118-124` · Confidence: medium

- Problem: The map supplies the declaration formal for a dependent capture reached by recursion. Either it guards a case that needs a test, or it does nothing the backing wildcard's formal does not already do.
- Evidence:
  - fact: PIT over the full suite: all four mutants of the condition at `GenericsUtils.java:121` survived, and so did line 119 with the loop never entered, which leaves the map empty (77 tests reach it). No existing test, `unboundedWildcardUsesSubstitutedDependentFormalBound` included, depends on the map.
- Proposed solution: Add the test that needs the map, or remove the map if no input needs it.
- Retest: Either a test that fails when the map is empty, or the map is gone with the tests passing, or a stated reason why only a setup the suite cannot run (such as class files read on a JDK before 23) needs it.

### F11 minor: No test fails if the new captured-type branch of groundTypeArgument is removed, and its lower-bounded case never runs (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:418-424` · Confidence: medium

- Evidence:
  - fact: PIT: line 418 survived with the condition replaced by false (104 tests reach it); lines 419 and 422 survived too, each reached only by GenericLambdaTests.varAndGenericInferenceWithNonNullUpperBound.
  - fact: Diff coverage: lines 420 and 423 are not executed.
- Proposed solution: Add a lambda or method-reference case whose functional interface type has a captured argument, one from `? extends`/`?` and one from `? super`, with a diagnostic that depends on the grounded type.
- Retest: A test fails when a captured type argument is returned ungrounded, and another when a `? super` capture is grounded to its upper bound instead of its lower bound.

### F13 minor: The `lhsUpperBound`/`rhsUpperBound` docs say a non-wildcard argument is its own upper bound, but a captured argument gets its resolved bound (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:160-163` · Confidence: high

- Problem: A capture is not a `WildcardType`, so a maintainer relying on the text would treat `rhsUpperBound` as the argument itself for captures. The values are also NullAway's effective bounds, with declaration nullness applied, not javac's upper bound, which the words "effective" removed from this file used to say.
- Evidence:
  - fact: `GenericsUtils.java:132-135` sends a `CapturedType` argument to `resolveEffectiveUpperBound`, which returns the capture's bound. With wildcard handling disabled, `visitClassType` passes the arguments themselves, wildcards included (CheckIdenticalNullabilityVisitor.java:98-99).
- Suggestion:

  ```java
     * @param lhsUpperBound the effective upper bound of {@code lhsTypeArgument}, as computed by {@link
     *     GenericsUtils#effectiveUpperBoundsForTypeArguments}; unused when wildcard handling is off
     * @param rhsUpperBound the effective upper bound of {@code rhsTypeArgument}, computed the same way
  ```

- Retest: The two `@param` entries do not claim that a captured argument is returned unchanged.

### F15 nit: The new tests that expect no diagnostic have no control that still reports (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/BytecodeGenericsTests.java:23-38` · Confidence: high

- Problem: A silent result does not show that the check still runs on these types: the tests would pass if it suppressed every mismatch for them. The same holds for `capturedUnboundedWildcardAfterBackingWildcardTypeInspection` and, in `WildcardTests`, the two `inferredCapture...` tests.
- Evidence:
  - fact: None of the four sources contains a `// BUG: Diagnostic` line.
  - fact: The two bytecode tests fail with the base main sources; the two `inferredCapture...` tests pass with them.
- Proposed solution: In each source, add the nearest input that must still report, such as the same conversion with a `@Nullable` bound or argument.
- Retest: Each of these tests has one line with an expected diagnostic that differs from the silent input only in the nullability that decides it.

### F18 nit: The description says capture conversion is kept lazy, but it runs for both types before any bound is read, whenever either has an unbounded or `super` wildcard (intent-scope)

`nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:100-106` · Confidence: high

- Problem: The source side is captured even where the target argument is concrete or `super` and its bound is never used.
- Evidence:
  - fact: First commit message: `Keep capture conversion lazy and avoid it for explicit extends wildcards.`
  - fact: CheckIdenticalNullabilityVisitor.java:100-106 computes both lists before the loop; GenericsUtils.java:105-116 captures when any argument is a wildcard of a kind other than EXTENDS.
- Proposed solution: Drop `lazy` from the description, or compute a bound only where containment reads it.
- Retest: The description matches when capture runs.

### F19 nit: The `effectiveUpperBoundsForTypeArguments` doc does not say what an explicit `? extends` argument yields, and leaves unclear whether a capture counts as a "non-wildcard argument" (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:75-79` · Confidence: high

- Problem: The first sentence says a non-wildcard argument is its own bound, and the third says captures "likewise use their structural upper bounds", a term the comment does not define. A caller also cannot tell that the returned bound may carry a nullness annotation added from the declaration.
- Evidence:
  - fact: `GenericsUtils.java:131-149` resolves a `CapturedType` through `getUpperBound()` and an `EXTENDS` wildcard through its extends bound; `GenericsUtils.java:291-294` can add a synthetic `@Nullable` to a bound.
- Suggestion:

  ```java
     * <p>A type argument that is neither a wildcard nor a capture is its own upper bound. An explicit
     * {@code ? extends S} yields {@code S}, and a capture yields the bound javac records for it ({@link
     * CapturedType#getUpperBound()}). For an unbounded or {@code super} wildcard, the bound comes from
     * capture conversion of the whole containing type, not from {@link WildcardType#bound}, which javac
     * can mutate while computing an unrelated supertype. A returned bound may carry a nullness
     * annotation taken from the declaration.
  ```

- Retest: The doc comment states the result for an explicit `? extends` argument and for a capture, and uses no undefined term for the capture's bound.

### F20 nit: `structural upper bound` is an undefined coined term for the capture's upper bound (vocabulary)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:75-79` · Confidence: medium

- Problem: Neither JLS capture conversion, javac (`CapturedType.getUpperBound()`), nor the existing code uses `structural` for this, and it is not defined, so a reader cannot tell which bound it excludes.
- Evidence:
  - fact: Used at `GenericsUtils.java:78, 133, 165, 167, 169, 195, 202` (there also `structural bound`) and `TypeSubstitutionUtils.java:487, 509`.
- Proposed solution: Say `the capture's upper bound` (`CapturedType.getUpperBound()`), and contrast it with `WildcardType.bound` where that is the point.
- Retest: No comment uses `structural` for a capture's bound.

### F21 nit: `effectiveWildcardUpperBound` repeats the type dispatch and formal fallback that `resolveEffectiveUpperBound` already does. (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:51-60` · Confidence: high

- Evidence:
  - fact: `resolveEffectiveUpperBound` returns other types unchanged, ignores the formal for captured `extends`, and falls back to `capturedType.wildcard.bound` when the formal is null (`GenericsUtils.java:209-213`). With the suggestion applied, `:nullaway:test` and `:nullaway:buildWithNullAway` pass.
- Suggestion:

  ```java
      return resolveEffectiveUpperBound(typeArg, null, Map.of(), state, config, handler);
  ```

- Retest: The method has no dispatch of its own that duplicates the resolver.

### F22 nit: `groundTypeArgument` now has two near-identical branches for captures and wildcards that `asWildcard` covers in one. (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:418-433` · Confidence: high

- Evidence:
  - fact: `asWildcard` returns the wildcard, the capture's backing wildcard, or null, and `effectiveWildcardUpperBound` dispatches on the argument. With the suggestion applied, `:nullaway:test` and `:nullaway:buildWithNullAway` pass.
- Suggestion:

  ```java
      WildcardType wildcardType = asWildcard(typeArgument);
      if (wildcardType == null) {
        return typeArgument;
      }
      if (wildcardType.kind == BoundKind.SUPER) {
        return castToNonNull(wildcardType.getSuperBound());
      }
      return effectiveWildcardUpperBound(typeArgument, state, config, handler);
  ```

- Retest: Grounding handles the SUPER case once.

## Held until the code is settled

### F16 nit: The title names the javac mechanism and not the effect a user sees, a false generic nullness error when another Error Prone checker runs. (change-description)

no line · Confidence: high

- Problem: In `git log --oneline` a user who hit the false error cannot recognize this as the fix.
- Evidence:
  - fact: Title (first commit subject): `Avoid stale wildcard bounds after javac supertype inspection`.
  - fact: The description gives the effect: "report an incompatibility between types that otherwise appear identical".
- Proposed solution: For example: `Fix false generic nullness errors when another checker inspects supertypes`.
- Retest: The title names the observable symptom and its trigger.

### F17 nit: The description, which becomes the squash commit body, carries a test narrative and two Gradle commands that the diff and CI already show. (change-description)

no line · Confidence: high

- Evidence:
  - fact: The description has "Add regression coverage using a separately compiled generic queue and a companion checker ...", "Tests: ./gradlew :nullaway:test --tests ..." and "Tests: ./gradlew :nullaway:buildWithNullAway".
  - fact: AGENTS.md: the pull request description is the body of the single commit that lands on the target branch.
- Proposed solution: Drop the paragraph starting `Add regression coverage` and both `Tests:` lines; keep the problem, the approach, `Fixes #1840`, and the `Assisted-by` trailer.
- Retest: The description has no list of added tests and no commands CI runs.

## Older than this change

### F27 major, pre-existing: Reading through a wildcard receiver uses the declared bound of the wrong type variable, so non-null values are reported as `@Nullable` dereferences (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3630-3634` (outside the diff) · Confidence: high

- Problem: It happens for an inherited member (`Q<?>` with `Q<E> extends Base<E>`) and for a dependent bound (`Pair<String, ?>` with `U extends T`). The assignment check now gets these bounds from the containing type, but method returns and enhanced-for elements do not.
- Evidence:
  - fact: `GenericsChecks.java:3630-3634` and `:1169` call `effectiveWildcardUpperBound` on the type argument alone; for a wildcard that goes to `GenericsUtils.java:226-230`, which uses the bound of `wildcardType.bound` without the containing type.
  - fact: Both dereferences, and the enhanced-for forms of both, are reported at base e12c544c and at head. `id(q).element().hashCode()`, where the receiver is already captured, is clean at both.
  - fact: `q.element()` on a `SeparatelyCompiledQueue<?>` is reported at base and head, with no other checker running.
- Reproducer:

  ```java
  @NullMarked class Test {
    static class Pair<T extends @Nullable Object, U extends T> { U second() { throw new RuntimeException(); } }
    static class Base<E extends @Nullable Object> { E element() { throw new RuntimeException(); } }
    static class Q<E> extends Base<E> {}
    static void f(Pair<String, ?> p) { p.second().hashCode(); } // base and head: error; expected: none
    static void g(Q<?> q) { q.element().hashCode(); }           // base and head: error; expected: none
  }
  ```

- Proposed solution: Capture the receiver or iterable type before looking up the member or `Iterable` supertype, so that reads see the same contextual bound as the assignment check.
- Retest: `f` and `g` report nothing, and neither do the enhanced-for forms; with `Pair<@Nullable String, ?>` the dereference in `f` is still reported.
- Disposition: follow_up
- Follow-up: not filed

### F28 major, pre-existing: `? extends X` with `X extends @Nullable Object` is accepted where `? extends Object` is required, although a read of the same value is treated as `@Nullable` (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:280-286` (outside the diff) · Confidence: medium

- Problem: The wildcard's bound resolves to the type variable `X`, and the containment check looks only at annotations on it, not at `X`'s own bound, so the value can be read back as a non-null `Object`.
- Evidence:
  - fact: `CheckIdenticalNullabilityVisitor.java:281-285` compares `isNullableAnnotated` of the two bounds; `GenericsChecks.java:3636-3641` does follow a type variable's upper bound on reads, where `b.get().hashCode()` is reported.
  - fact: `g` and `h` report nothing at base e12c544c and at head.
  - fact: A concrete argument, `Box<X>` returned as `Box<? extends Object>`, is also accepted at both, so the gap covers type variables generally.
  - inference: JSpecify would treat `X` with a nullable bound as not a subtype of `Object`; the specification was not available to quote.
- Reproducer:

  ```java
  @NullMarked class Test {
    static class Box<E extends @Nullable Object> { E get() { throw new RuntimeException(); } }
    static <X extends @Nullable Object> Box<? extends Object> g(Box<? extends X> b) { return b; } // base and head: no error; expected: error
    static <X extends @Nullable Object> void h(Box<? extends X> b) { g(b).get().hashCode(); }     // no error, can throw
  }
  ```

- Proposed solution: Where the bound of the actual argument is a type variable, decide its nullness from that variable's bound, as the read path does, unless the required bound admits `null`.
- Retest: `g` is reported, and so is the same method with `X extends Y, Y extends @Nullable Object`; with `X extends Object` it is not.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- Issue #1840, which the change says it fixes, could not be read, so whether the reporter's own case is fixed is unknown.
