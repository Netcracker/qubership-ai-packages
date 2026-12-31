# Review ledger: Avoid stale wildcard bounds after javac supertype inspection

/var/tmp/eval-247/tmp/tmp.12gKljCWPV/repo · revision 808427ba636e0b00dcebf8e7cc7dd9cc56870ef8

Result: REQUEST_CHANGES (10 major, 13 minor, 9 nit)
Axes run: correctness (single, profile medium; not read: 0 of 328 lines (0%), scanned only: 0, shards/unread.md), result-fidelity (single, profile medium), tests (single, profile medium; shards/unread.md counts 145 of 518 lines (28%) as unread, only because four coverage entries add a context range after `all`; those entries say every added line was read; not in the read-gap pass), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 328 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 328 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 328 lines (0%), scanned only: 0, shards/unread.md), family-sweep (FAM1 (effective upper bound of a type argument): root-cause finding F35; 21 sites, 15 wrong); skipped: problem-fit (a bug fix; the description claims no gain in speed, memory, capacity, or usability), concurrency-lifecycle (no thread, lock, shared state, or resource ownership changed), security (no trust boundary, input handling, secret, or dependency changed), reliability (no timeout, retry, limit, or resumption changed), formats (no hand-written format changed), helm-charts (no Helm chart changed), agent-instructions (no instruction or decision-record file changed); failed: measurements (the diff mutation run of :test-java-lib failed because that module has no tests; the :nullaway reports are complete (124 of 129 changed lines and 94 of 108 branches covered, 80 of 115 mutants killed))
Not checked: Mutation testing of the new test fixture in `test-java-lib` did not run, because that module has no tests of its own; the `nullaway` module was measured in full

## Class C1: The upper bound of a wildcard or capture is decided from different sources

Root cause: No single place decides the bound and keeps it with the wildcard or capture: some sites read the field that javac overwrites, and others use the type parameter at the argument's current position (F35).

### F1 major: Generic method inference still takes an implicit wildcard bound from the mutable `WildcardType.bound`, so the false positive of #1840 remains for calls to generic methods (correctness,result-fidelity,architecture,intent-scope)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:224-226` · Confidence: high

- Problem: A correct call gets an inference failure after javac has looked up a supertype of the argument's type, which another Error Prone checker or an earlier assignment in the same method can cause. For a dependent bound such as `U extends T`, it happens without either.
- Evidence:
  - fact: With the change's own `TypeInspectionChecker` before NullAway, `first(queue)` reports `inference failure: type variable T is constrained to be @Nullable, but its upper bound requires it to be @NonNull`; with NullAway alone it reports nothing. The base gives the same two results. Run as a case on `BytecodeGenericsTests.makeTypeInspectionHelper()`, JDK 25.
  - fact: With NullAway alone, `afterAssignment` and `dependent` report the same inference failure for `X` at the head and at the base. Without the assignment, `g(q)` reports nothing.
  - fact: With NullAway alone, `target` reports `inference failure: type variable E constrained to be both @NonNull and @Nullable` and `passing @Nullable parameter 'null' where @NonNull is required`, at the head and at the base. Without the assignment in `take`, neither revision reports anything. Here the stale bound is the target's, read at `ConstraintSolverImpl.java:255`.
  - fact: `ConstraintSolverImpl.java:253-255` and `:301` call `effectiveWildcardUpperBound` and `wildcardUpperBound` with a lone type argument, and both end in the `bound` field of the wildcard. Only `CheckIdenticalNullabilityVisitor` uses `effectiveUpperBoundsForTypeArguments`.
  - fact: javac overwrites the field in place: `Type.WildcardType.withTypeVar` runs `bound = (TypeVar)t`.
  - fact: The first commit message says the change will `Use the resulting capture variable upper bounds instead of the mutable wildcard field` and `Fixes #1840`. It names no path as left out.
  - fact: Passing bounds from `effectiveUpperBoundsForTypeArguments` for `subtypeAsSuper` and `supertype` into the solver makes all four cases of the reproducer clean, and `:nullaway:test` passes. It also adds an inference failure for `g(sub)` with `Sub<?> sub`, `Sub<T> extends Sup<T>`, `Sup<E extends @Nullable Object>`, and `<X> void g(Sup<? extends X> s)`, which the base accepts.
- Reproducer:

  ```java
  // 1. on makeTypeInspectionHelper() of BytecodeGenericsTests
  static <T> T first(SeparatelyCompiledQueue<? extends T> q) { throw new RuntimeException(); }
  static Object use(SeparatelyCompiledQueue<?> queue) {
    return first(queue); // current: inference failure for T; expected: no diagnostic
  }

  // 2. NullAway alone, in @NullMarked code
  static abstract class Q<E> extends AbstractQueue<E> {}
  static <X> void g(Q<? extends X> q) {}
  static void afterAssignment(Q<?> q) {
    Collection<?> b = q;
    g(q); // current: inference failure for X; expected: no diagnostic
  }

  // 3. NullAway alone, in @NullMarked code
  static class Pair<T extends @Nullable Object, U extends T> {}
  static <X extends String> X get(Pair<String, ? extends X> p) { throw new RuntimeException(); }
  static String dependent(Pair<String, ?> pair) {
    return get(pair); // current: inference failure for X; expected: no diagnostic
  }

  // 4. NullAway alone, in @NullMarked code
  interface Root<R> {}
  interface Top<A> extends Root<A> {}
  @NullUnmarked interface Leaf<E> extends Top<E> {}
  static <E extends @Nullable Object> Leaf<E> make(E e) { throw new RuntimeException(); }
  static void take(Leaf<?> leaf) { Root<?> root = leaf; }
  static void target() {
    take(make(null)); // current: inference failure for E; expected: no diagnostic
  }
  ```

- Proposed solution: The solver should take the bounds of both sides from the mechanism F35 asks for. Computing the subtype's bounds in `ConstraintSolverImpl.visitClassType` from `subtypeAsSuper` is not a substitute: it adds a new false inference failure for a subclass whose type parameter is non-null. If F35 is deferred, this finding is deferred with it: the description then says that calls to generic methods keep the false positive, and `Fixes #1840` becomes a link that leaves the issue open.
- Retest: The four cases of the reproducer report nothing. Neither does `static <T> W<T> wrap(SeparatelyCompiledQueue<T> q)` called with a `SeparatelyCompiledQueue<?>` after the type inspection, which also fails at the reviewed head. `get(pair)` for a `Pair<@Nullable String, ?>` and a `Pair<@Nullable String, ? extends X>` parameter still reports the inference failure. If the handling is deferred instead, the description says that calls to generic methods are not covered, and no commit message or description closes #1840.

### F2 major: A wildcard passed through a subclass takes its nullness from the superclass's type variable, so `Sub<?>` is no longer accepted as `Sup<? extends Object>` (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:98-106` · Confidence: high

- Problem: This is a new false positive whenever the superclass or interface parameter allows `@Nullable` and the subclass parameter does not, including every `@NullMarked` class that implements an unannotated JDK interface such as `Iterable`.
- Evidence:
  - fact: The reproducer reports `incompatible types: Sub<?> cannot be converted to Sup<? extends Object> (Sub<?> is a subtype of Sup<?>)` at the head and nothing at the base. Run as a temporary `CompilationTestHelper` case (JSpecify mode, `OnlyNullMarked=true`) with `./gradlew --offline :nullaway:test --tests <case>` at both revisions, JDK 25.
  - fact: The head also reports, and the base accepts, `L<?>` assigned to `Iterable<? extends Object>` for `abstract class L<T> implements Iterable<T>`.
  - fact: `rhsUpperBounds` is computed from `rhsTypeAsSuper`, and `effectiveUpperBoundsForTypeArguments` pairs each argument with the type variable of that supertype (`GenericsUtils.java:130`).
  - inference: The wildcard stands for a `Sub.T`, whose bound is the non-null `Object`, so every `Sub<?>` is a `Sup` of a non-null type. The check gives the wildcard the bound of `Sup.E`, `@Nullable Object`.
- Reproducer:

  ```java
  static class Sup<E extends @Nullable Object> {}
  static class Sub<T> extends Sup<T> {}
  static void m(Sub<?> s) {
    Sup<? extends Object> x = s; // current: incompatible types; expected (and at the base): no diagnostic
  }
  ```

- Proposed solution: F35 asks for a bound that is decided where the wildcard was written and stays with it through `asSuper`, which fixes this case. If F35 is deferred, the change has to take out the new decision for arguments that reached the supertype through `asSuper`, so that they get the answer of the base again.
- Retest: The reproducer reports nothing. Neither does `S2<?>` returned as `S0<String, ? extends Object>` with `S2<T> extends S1<T>`, `S1<T> extends S0<String, T>`, and `S0<A, E extends @Nullable Object>`, nor `List<? extends Sub<?>>` assigned to `List<? extends Sup<? extends Object>>`; both fail at the reviewed head. With `class Sub<T> extends Sup<@Nullable T>`, the assignment is still rejected.

### F3 major: An existing capture takes its nullness from the type parameter it is now an argument for, not the one it was captured from, so `Result<? extends Object> r = source.result()` is rejected for a non-null `Source<?>` (result-fidelity,tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:130-135` · Confidence: high

- Problem: This is a new false positive for any field or method of a wildcard-parameterized type that has another generic type over the same type variable, such as a `List<E>` getter, in an assignment and as an argument of a generic call. In the other direction, a report is lost.
- Evidence:
  - fact: `sourceToResult` reports `incompatible types: Result<capture of ?> cannot be converted to Result<? extends Object>` at the head and nothing at the base. Run as a temporary `CompilationTestHelper` case (JSpecify mode, `OnlyNullMarked=true`) with `./gradlew --offline :nullaway:test --tests <case>` at both revisions, JDK 25.
  - fact: The same new report appears for a field `Result<E> f`, for `Source<? super String>`, and for a method that returns `List<E>`, assigned to `List<? extends Object>`.
  - fact: It also reaches generic calls: with `static <X> void g(Result<? extends X> r)`, the call `g(source.result())` reports `incompatible types: Result<capture of ?> cannot be converted to Result<? extends capture of ?>` at the head and nothing at the base.
  - fact: `flowToFlux` reports `incompatible types: Flux<capture of ?> cannot be converted to Flux<?> (target wildcard upper bound is Object; source wildcard upper bound is @Nullable Object; source wildcard is the type argument for type variable U of Flow)` at the base and nothing at the head.
  - fact: For a capture that came from `Source<?>` and now sits in `Result<...>`, `correspondingTypeVariables.get(i)` is `Result.R`, and `resolveEffectiveUpperBound` uses the capture's own type variable only when none was passed (`GenericsUtils.java:209`).
  - fact: The change's test `inferredCaptureRetainsOriginFormalNullabilityAcrossGenericTypes` states the intended rule: `The capture keeps Source.E's @NonNull upper bound when it moves into Result<X>.` It and `inferredCaptureBoundTakesPrecedenceOverDestinationFormalBound` cover only captures that pass through inference, and both pass on the base's main sources.
  - inference: The lost report in `flowToFlux` is wrong by the project's own convention: `GenericMethodTests.capturedTypeAtNullUnmarkedBoundary` still expects a report where a capture from `@NullUnmarked` code reaches `Foo<?>` of a non-null `Foo<T>`.
- Reproducer:

  ```java
  static class Source<E> {
    Result<E> result() { throw new RuntimeException(); }
  }
  static class Result<R extends @Nullable Object> {}
  static void sourceToResult(Source<?> source) {
    // current: incompatible types; expected (and at the base): no diagnostic
    Result<? extends Object> r = source.result();
  }

  static class Flux<T> {}
  @NullUnmarked static class Flow<U> {
    Flux<U> flux() { throw new RuntimeException(); }
  }
  static void flowToFlux(Flow<?> flow) {
    // current: no diagnostic; expected (and at the base): incompatible types
    Flux<?> f = flow.flux();
  }
  ```

- Proposed solution: F35 asks for a bound that travels with the capture when it moves into another type, which fixes this case. If F35 is deferred, the change has to take out the new decision for captures that were not captured from the type they are now in, so that they get the answer of the base again. In both cases, add the member-access case to the tests.
- Retest: `sourceToResult` reports nothing and `flowToFlux` reports `incompatible types`. A method that returns `List<E>`, called on a `Source<?>` and assigned to `List<? extends Object>`, reports nothing; it fails at the reviewed head. Neither does `g(source.result())` with `static <X> void g(Result<? extends X> r)`. `sourceToResult` is still reported when `Source` declares `E extends @Nullable Object`.

### F4 major: An explicit `@NonNull` or `@Nullable` on a type variable in a method's return type is ignored once the variable is a capture, so `Foo<@NonNull T>` is rejected and `Foo<@Nullable T>` accepted for a non-null target (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:201-208` · Confidence: high

- Problem: The comment says such an annotation takes precedence. For a method result it is not on the capture, so this branch is skipped and the declared bound decides.
- Evidence:
  - fact: `nonNullUse` reports `incompatible types: Foo<capture of ?> cannot be converted to Foo<? extends Object>` at the head and nothing at the base. Run as a temporary `CompilationTestHelper` case (JSpecify mode, `OnlyNullMarked=true`) with `./gradlew --offline :nullaway:test --tests <case>` at both revisions, JDK 25.
  - fact: `nullableUse` reports `incompatible types: Foo<capture of ?> cannot be converted to Foo<? extends String> (target wildcard upper bound is String; source wildcard upper bound is @Nullable String; source wildcard is the type argument for type variable T of Limited)` at the base and nothing at the head.
  - fact: The false report also reaches generic calls: with `static <X> void g(Foo<? extends X> f)`, `g(h.value())` for the first `Holder<?>` reports `incompatible types: Foo<capture of ?> cannot be converted to Foo<? extends capture of ?>` at the head and nothing at the base.
  - fact: With a field `Foo<@NonNull T> value` or `Foo<@Nullable T> value` in place of the method, the head gives the right answer in both cases, and the message prints `Foo<@Nullable capture of ?>`, with the annotation on the capture.
  - inference: For the method result, the annotation is only on the bound of the capture's backing wildcard. The base read that bound; `effectiveUpperBoundsForTypeArguments` does not.
- Reproducer:

  ```java
  static class Foo<T extends @Nullable Object> {}
  abstract static class Holder<T extends @Nullable Object> {
    abstract Foo<@NonNull T> value();
  }
  static void nonNullUse(Holder<?> h) {
    Foo<? extends Object> r = h.value(); // current: incompatible types; expected (and at the base): no diagnostic
  }

  abstract static class Limited<T extends String> {
    abstract Foo<@Nullable T> value();
  }
  static void nullableUse(Limited<?> h) {
    Foo<? extends String> r = h.value(); // current: no diagnostic; expected (and at the base): incompatible types
  }
  ```

- Proposed solution: F35 asks for a bound that includes the annotation on the type-variable use and travels with the capture, which fixes this case; the declaration of the original type parameter alone does not give the right answer here. If F35 is deferred, the change has to take out the new decision for these captures, so that they get the answer of the base again.
- Retest: `nonNullUse` reports nothing and `nullableUse` reports `incompatible types`. `g(h.value())` with `static <X> void g(Foo<? extends X> f)` and the `Holder<?>` of the first method reports nothing; it fails at the reviewed head. With a plain `Foo<T> value()` in both classes, the first is reported and the second is not.

### F5 major: A type parameter's nullable bound is dropped when the bound mentions another type parameter, so `P<String, @Nullable String>` is rejected for `P<String, ?>` (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:276-278` · Confidence: high

- Problem: Substitution changes the bound's Java type, so the comparison fails and the `@Nullable` or unannotated status of the declaration is ignored, at the top level of the bound and inside its type arguments. Correct code gets a new error, and unsafe code in the other direction is no longer reported.
- Evidence:
  - fact: The first assignment of the reproducer reports `incompatible types: P<String, @Nullable String> cannot be converted to P<String, ?>` at the head and nothing at the base. The second reports `incompatible types: P<String, ?> cannot be converted to P<String, ? extends String>` at the base and nothing at the head. Run as a temporary `CompilationTestHelper` case (JSpecify mode, `OnlyNullMarked=true`) with `./gradlew --offline :nullaway:test --tests <case>` at both revisions, JDK 25.
  - fact: The head also rejects, and the base accepts, `F<@Nullable String>` assigned to `F<?>` for a `@NullUnmarked` `F<T extends Comparable<T>>`, and `F<String, @Nullable String>` assigned to `F<String, ?>` for a `@NullUnmarked` `F<T, U extends T>`.
  - fact: With an annotation nested in the bound, `nestedOk` reports `incompatible types: capture of ? cannot be converted to Foo<@Nullable String>` at the head and nothing at the base, and `nestedBad` reports `incompatible types: capture of ? cannot be converted to Foo<String>` at the base and nothing at the head. With the bound `Foo<@Nullable String>`, which mentions no type parameter, both revisions give the right results. These two pass through `CheckIdenticalNullabilityVisitor.java:66`.
  - fact: Older than this change, for the same `H`: assigning `H<String, ?>` to `H<String, ? extends Foo<String>>` is accepted, and assigning it to `H<String, ? extends Foo<@Nullable String>>`, or `H<String, Foo<@Nullable String>>` to `H<String, ?>`, is rejected, at both revisions.
  - fact: `GenericsUtils.java:276-278` returns the computed bound unchanged when it is not the same type as `formalTypeVar.getUpperBound()`.
  - fact: Applying `@Nullable` to the substituted bound when the declared bound has it or the class is unannotated gives the expected result for the cases with a top-level annotation, and `:nullaway:test` passes. It also reports `Foo<? extends String> r = holder.plain()` for `Foo<T> plain()` in `Holder<T extends String>` and `Foo<T extends @Nullable Object>`, which is correct code, because an existing capture is paired with `Foo.T`. `nestedOk` and `nestedBad` stay wrong with it.
- Reproducer:

  ```java
  static class P<T extends @Nullable Object, U extends @Nullable T> {}
  static void ok(P<String, @Nullable String> p) {
    P<String, ?> x = p; // current: incompatible types; expected (and at the base): no diagnostic
  }
  static void bad(P<String, ?> p) {
    P<String, ? extends String> x = p; // current: no diagnostic; expected (and at the base): incompatible types
  }

  static class Foo<T extends @Nullable Object> {}
  abstract static class H<A, T extends Foo<@Nullable A>> { abstract T get(); }
  static void nestedOk(H<String, ?> h) {
    Foo<@Nullable String> x = h.get(); // current: incompatible types; expected (and at the base): no diagnostic
  }
  static void nestedBad(H<String, ?> h) {
    Foo<String> x = h.get(); // current: no diagnostic; expected (and at the base): incompatible types
  }
  ```

- Proposed solution: F35 asks for a bound that keeps the nullness of the declaration, nested annotations included, when type arguments are substituted into it, which fixes these cases. Copying only a top-level annotation to the substituted bound does not: it misses the nested case, and it adds false reports for a capture that has moved into another type. A bare `U extends T` in annotated code keeps the nullness of the substituted argument. If F35 is deferred, the change has to take out the new decision for a bound that carries an annotation or comes from unannotated code and mentions another type parameter, so that it gets the answer of the base again.
- Retest: The four assignments of the reproducer give the expected result. `List<P<String, @Nullable String>>` returned as `List<? extends P<String, ?>>`, and `F<@Nullable String>` assigned to `F<?>` for a `@NullUnmarked` `F<T extends Comparable<T>>`, report nothing; both fail at the reviewed head.

### F7 major: `List<? super Object>` loses its nullable upper bound, so assigning it to `List<? extends Object>` is no longer reported (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:235-238` · Confidence: high

- Problem: A `null` element can then be read as non-null without a diagnostic. It happens for an unannotated class when the `super` bound is the same type as the type parameter's bound; `F<? super String>` is still reported.
- Evidence:
  - fact: The assignment in the reproducer reports `incompatible types: List<? super Object> cannot be converted to List<? extends Object>` at the base and nothing at the head. A `@NullUnmarked` `F<T>` gives the same two results. Run as a temporary `CompilationTestHelper` case (JSpecify mode, `OnlyNullMarked=true`) with `./gradlew --offline :nullaway:test --tests <case>` at both revisions, JDK 25.
  - fact: NullAway accepts `List<@Nullable Object>` as a `List<? super Object>`, at both revisions.
  - fact: When a capture's upper and lower bounds are the same type, javac's `Types.capture` replaces the capture with the bound: `currentS.head = Si.getUpperBound();`. The result is then neither a wildcard nor a capture, and this branch returns it without consulting `formalTypeVariable`.
  - fact: Applying `applyDeclarationUpperBoundNullabilityIfApplicable` here when a type variable was passed restores the report, and `:nullaway:test` passes.
- Reproducer:

  ```java
  static void m(List<@Nullable Object> list) {
    List<? super Object> p = list; // accepted, correctly
    List<? extends Object> x = p;  // current: no diagnostic; expected (and at the base): incompatible types
  }
  ```

- Proposed solution: Whether to apply the declaration's nullness should be decided from the original argument, not from the class of the capture result: an unbounded or `super` wildcard has an implicit bound even when capture conversion returns a plain type. This fix does not depend on F35, whose mechanism gives the same result.
- Retest: The second assignment of the reproducer reports `incompatible types`, and so does `F<? super CharSequence>` assigned to `F<? extends CharSequence>` for a `@NullUnmarked` `F<T extends CharSequence>`, which is also silent at the reviewed head.

### F31 major: A lambda passed to a `Cb<?>` parameter is now rejected with "incompatible types" after javac has looked up a supertype of that parameter's type (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:427-432` · Confidence: high

- Problem: No other checker is needed: an assignment to a supertype in the called method, compiled earlier in the same file, is enough. The check now takes the bound of `?` from the containing type, but the lambda's own type is still built from the mutable `WildcardType.bound`, so the two disagree. The report is new even for a lambda that never uses its parameter.
- Evidence:
  - fact: `ignored` reports `incompatible types: Cb<@Nullable Object> cannot be converted to Cb<?>`, and `supplied` reports `incompatible types: S2<@Nullable Object> cannot be converted to S2<?>`, at the head; the base reports neither. Run as a temporary `CompilationTestHelper` case (JSpecify mode, `OnlyNullMarked=true`) with `./gradlew --offline :nullaway:test --tests <case>` at both revisions, JDK 25.
  - fact: `register(e -> e.toString())` gives the same new error at the head. It also reports `dereferenced expression 'e' is @Nullable`, at the head and at the base, and `register(Test::use)` with `static void use(Object o)` reports a `@Nullable` parameter at both; that part is older than this change and has the same cause.
  - fact: With `Cb<? extends Object>` as the parameter type, or without the assignment in `register`, neither revision reports anything.
  - fact: `GenericsUtils.java:425` and `:431` ground the argument with `effectiveWildcardUpperBound` and `wildcardUpperBound`, which get no containing type. `groundTargetType` (`:386`) holds that type.
  - inference: The assignment makes javac overwrite the shared wildcard's `bound` with the type variable of `Mid`, whose bound is `@Nullable Object`.
- Reproducer:

  ```java
  interface Src<A extends @Nullable Object> { default void put(A a) {} }
  interface Mid<B extends @Nullable Object> extends Src<B> {}
  interface Cb<E> extends Mid<E> { void on(E e); }
  static void register(Cb<?> cb) { Src<?> s = cb; }
  static void ignored() {
    register(e -> {}); // current: incompatible types; expected (and at the base): no diagnostic
  }

  interface S0<A extends @Nullable Object> {}
  interface S1<X extends @Nullable Object> extends S0<X> {}
  interface S2<E> extends S1<E> { E own(); }
  static void supply(S2<?> s) { S0<?> b = s; }
  static void supplied() {
    supply(() -> "a"); // current: incompatible types; expected (and at the base): no diagnostic
  }
  ```

- Proposed solution: `groundTypeArgument` should use the same bound for an implicit wildcard as the compatibility check. F35 asks for that one source. If F35 is deferred, the change has to take out the disagreement it adds: a lambda whose target has an implicit wildcard is accepted again, as at the base. The lower bound of a `? super` argument stays as it is.
- Retest: `ignored` and `supplied` report nothing, and `register(e -> e.toString())` reports no `incompatible types` error, which it does at the reviewed head.

### F32 major: A bound that a library model annotates on a `?` or on a capture is now ignored, so `Foo<@Nullable String>` is accepted for a parameter modeled as `Foo<?>` with a `@NonNull` bound (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:140-144` · Confidence: high

- Problem: This affects models with a `WILDCARD_BOUND` entry on an unbounded wildcard, and models that annotate a type variable which is a capture at the call. A report is lost, or a false one appears.
- Evidence:
  - fact: `viaParameter` reports `incompatible types: Foo<@Nullable String> cannot be converted to Foo<?>` at the base and nothing at the head. `viaReturn` reports `incompatible types: Foo<capture of ?> cannot be converted to Foo<? extends Object>` at the head and nothing at the base. The models were supplied by a temporary `LibraryModels` service provider. Run as a temporary `CompilationTestHelper` case (JSpecify mode, `OnlyNullMarked=true`) with `./gradlew --offline :nullaway:test --tests <case>` at both revisions, JDK 25.
  - fact: A model that annotates `T` in `Foo<T>` as `@Nullable` for `viaCapture` is reported at the base and not at the head. The opposite case, a `@NonNull` model on `Foo<T>` with `T extends @Nullable Object` assigned to `Foo<? extends Object>`, is reported at the head and not at the base.
  - fact: `AddAnnotationToNestedTypeVisitor.java:104-117` and `:138-168` support these entries on purpose: they store the annotated bound in a copy of the wildcard's formal type variable, through `replaceUnboundedWildcardUpperBound`.
  - fact: `effectiveUpperBoundsForTypeArguments` captures the containing type and takes the bound from the declaration of `Foo.T`. It does not read the copy that carries the model.
  - fact: `CustomLibraryModelsTests.nestedAnnotationsOnUnboundedWildcardBounds` does not cover the `?` case: `literalWildcard()` is declared as `UnboundWildcards<? extends /* @Nullable */ Object>`.
- Reproducer:

  ```java
  static class Foo<T extends @Nullable Object> {}
  static class Lib {
    // library model: WILDCARD_BOUND 0 of the argument is @NonNull, for the parameter and for the return type
    static void param(Foo<?> f) {}
    static Foo<?> wild() { throw new RuntimeException(); }
  }
  static void viaParameter(Foo<@Nullable String> f) {
    Lib.param(f); // current: no diagnostic; expected (and at the base): incompatible types
  }
  static void viaReturn() {
    Foo<? extends Object> r = Lib.wild(); // current: incompatible types; expected (and at the base): no diagnostic
  }

  abstract static class LM<T extends String> {
    abstract LM<T> self();
    abstract Foo<T> value(); // library model: TYPE_ARGUMENT 0 of the return type is @Nullable
  }
  static void viaCapture(LM<?> m) {
    Foo<? extends String> r = m.self().value(); // current: no diagnostic; expected (and at the base): incompatible types
  }
  ```

- Proposed solution: F35 asks for a bound that includes the annotation of a library model and is kept apart from the field that javac overwrites, which fixes this case. If F35 is deferred, the change has to take out the new decision for a wildcard or capture whose bound a model has set, so that the modeled bound wins as at the base.
- Retest: `viaParameter` and `viaCapture` report `incompatible types`, and `viaReturn` reports nothing. `Lib.param(f)` with a `Foo<? extends @Nullable String> f` also reports, and it is silent at the reviewed head.

### F35 major: The upper bound of a wildcard or capture, with its nullness, is computed or stored at 21 places that use different sources, so the check, inference, lambdas, loops, and reads disagree on the same type (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:87-88` · Confidence: high

- Problem: 15 of the places give a wrong bound for some input. This change corrects one consumer, the compatibility check, for a wildcard written directly in the type; the others still read the mutable field, and the check itself is wrong once the wildcard has moved to a supertype or another type.
- Evidence:
  - fact: For one `Cb<?>`, the compatibility check uses the bound `Object` and the lambda's type uses `@Nullable Object`, which gives the new error `incompatible types: Cb<@Nullable Object> cannot be converted to Cb<?>`. For one `Pair<String, ?>` with `U extends T`, the check accepts `Pair<String, ? extends String> t = pair`, while `pair.get().length()` is reported as a dereference of a `@Nullable` value. Run as a temporary `CompilationTestHelper` case (JSpecify mode, `OnlyNullMarked=true`) with `./gradlew --offline :nullaway:test --tests <case>` at both revisions, JDK 25.
  - fact: The sources differ: `effectiveUpperBoundsForTypeArguments` uses capture conversion and the declaration of the type it is given, `wildcardUpperBound` uses `WildcardType.bound`, and `effectiveWildcardUpperBound` uses the capture's bound together with `WildcardType.bound`.
  - fact: Each site listed as wrong gives a wrong diagnostic, or drops one, for an input that F1 to F5, F7, F8, F31 to F34, or F36 shows.
  - inference: Passing the containing type to the remaining callers is not enough: after `asSuper` or member-type substitution, the containing type at hand is no longer the one the wildcard was written for.
- Proposed solution: Decide the bound once, in `GenericsUtils`, from the parameterized type in which the wildcard was written: its declared type parameter with dependent bounds substituted, the nullness of that declaration (nested annotations included), and any annotation from a type-variable use or a library model. The result has to travel with the wildcard or capture through `asSuper`, member-type substitution, and capture conversion, and every consumer reads it. `WildcardType.bound` cannot hold it, because javac overwrites that field, so it needs a representation of its own, such as a field on NullAway's detached wildcard and capture copies or a map kept with the type. For a capture that javac made during attribution, it has to be restored from the receiver's type, where NullAway already restores annotations. Sites that give a wrong bound: `GenericsUtils.java:49`, `:67`, `:87`, `:183`, `:270`, `:416`; `CheckIdenticalNullabilityVisitor.java:66`, `:101-105`; `GenericsChecks.java:518-519`, `:1169`, `:3632`; `ConstraintSolverImpl.java:253`, `:255`, `:301`; `AddAnnotationToNestedTypeVisitor.java:92`. Sites where no wrong result was found: `ConstraintSolverImpl.java:288`; `GenericsUtils.java:313`; `TypeSubstitutionUtils.java:394`, `:458`, `:502`; `AddAnnotationToNestedTypeVisitor.java:138`. The loop (`GenericsChecks.java:1169`), the reads (`:3632`), and the model of a type variable (`AddAnnotationToNestedTypeVisitor.java:92`) were wrong before this change and can move to the mechanism in a follow-up. If the mechanism is larger than this change, defer it, and take out of this change the decisions that need it, as F2 to F5, F31, and F32 describe.
- Retest: With the mechanism: a `Sub<?>` with `Sub<E> extends Sup<E>` and `Sup<A extends @Nullable Object>` is accepted for `Sup<? extends Object>` in an assignment and for `static <X> void g(Sup<? extends X> s)` in a call; both fail at the reviewed head. A `Pair<String, ?>` with `Pair<T extends @Nullable Object, U extends T>` is accepted for `Pair<String, ? extends X>` with `X extends String` in a call, which fails at the reviewed head, and still in an assignment. A lambda for a `Cb<?>` parameter gives the same result before and after the parameter is assigned to a supertype. Where the type parameter the wildcard was written for has a `@Nullable` bound, the assignments are still rejected. If the mechanism is deferred: the reproducers of F2 to F5, F31, and F32 give the results of the base.

### F8 minor: The "incompatible types" message computes its bounds differently from the check, so it can blame a type argument that the check accepted (result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:518-524` (outside the diff) · Confidence: high

- Problem: With a dependent bound such as `U extends T`, the message states a wrong upper bound and names the wrong type variable, so the user changes the wrong argument.
- Evidence:
  - fact: The reproducer prints, at the head and at the base, `incompatible types: D<String, capture of ?, capture of ?> cannot be converted to D<String, ? extends String, ? extends Object> (target wildcard upper bound is String; source wildcard upper bound is @Nullable String; source wildcard is the type argument for type variable U of D)`. Run as a temporary `CompilationTestHelper` case (JSpecify mode, `OnlyNullMarked=true`) with `./gradlew --offline :nullaway:test --tests <case>` at both revisions, JDK 25.
  - fact: At the base the check rejected `U` for the same reason, so message and check agreed. At the head the check accepts `U`: with only the first two parameters, `Pair<String, ? extends String> t = id(p)` for `Pair<String, ?> p` reports nothing.
  - fact: `GenericsChecks.java:518-519` calls `wildcardUpperBound` on each backing wildcard, without the containing type.
- Reproducer:

  ```java
  static class D<T extends @Nullable Object, U extends T, W extends @Nullable Object> {}
  static <I> I id(I i) { return i; }

  static void f(D<String, ?, ?> d) {
    // current: "... source wildcard upper bound is @Nullable String; ... type variable U of D"
    // expected: "... source wildcard upper bound is @Nullable Object; ... type variable W of D"
    D<String, ? extends String, ? extends Object> t = id(d);
  }
  ```

- Proposed solution: `firstWildcardBoundMismatch` should use the bounds the check compared instead of computing them again from the backing wildcards. The reproducer then prints: `incompatible types: D<String, capture of ?, capture of ?> cannot be converted to D<String, ? extends String, ? extends Object> (target wildcard upper bound is Object; source wildcard upper bound is @Nullable Object; source wildcard is the type argument for type variable W of D)`.
- Retest: The reproducer's message names `W` with the bounds `Object` and `@Nullable Object`, and does not mention `U`. The same holds when both types are the element type of an array, which also names `U` at the reviewed head.

## Class C2: Inferred nullness moved to the capture's upper bound

Root cause: `visitCapturedType` stores a synthetic annotation on the capture's upper bound, while the code that reads a value's nullness and the message printer look only at the capture itself.

### F6 major: A value whose type is inferred as a nullable capture is no longer treated as nullable, so `head(names).hashCode()` and `new ArrayList<>(names).forEach(n -> n.length())` are not reported for `List<? extends @Nullable String>` (correctness,compatibility,tests)

`nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:503-517` · Confidence: high

- Problem: With wildcard handling on (`JSpecifyExperimental`), NullAway misses a possible `NullPointerException` that it reports at the base. No other checker is needed, and no test notices.
- Evidence:
  - fact: The base reports `dereferenced expression 'head(names)' is @Nullable`, `dereferenced expression 'n' is @Nullable`, and `unbound instance method reference cannot be used, as first parameter of functional interface method java.util.function.Consumer.accept(@Nullable capture of ? extends @Nullable String) is @Nullable`. The head reports none of the three. Run as a temporary `CompilationTestHelper` case (JSpecify mode, `OnlyNullMarked=true`) with `./gradlew --offline :nullaway:test --tests <case>` at both revisions, JDK 25.
  - fact: The same reports are lost for `get(box).toString()` with `<T extends @Nullable Object> T get(Box<T> box)` and a `Box<?>`, and for `var x = head(list); return x.hashCode();` with a `List<?>`.
  - fact: The inferred `@Nullable` is now only on the capture's upper bound. `GenericsChecks.java:2981` still tests the type itself: `Objects.equals(getTypeNullness(substitutedReturnType), Nullness.NULLABLE)`.
  - fact: With the synthetic-annotation branch disabled at the head, all these reports return, and the full `:nullaway:test` run fails only in the expected text of `GenericMethodTests.capturedTypeAtNullUnmarkedBoundary`, which this change edited. The regression tests for #1840 pass.
- Reproducer:

  ```java
  static <T extends @Nullable Object> T head(List<T> list) { return list.get(0); }
  static void m(List<? extends @Nullable String> names) {
    // current: no diagnostic on any of the three; expected (and at the base): a warning on each
    head(names).hashCode();
    new ArrayList<>(names).forEach(n -> n.length());
    Collections.unmodifiableList(names).forEach(String::length);
  }
  ```

- Proposed solution: Keep an inferred annotation where the readers of a value's nullness look for it. The smallest change is to remove the synthetic-annotation branch, so that `visitCapturedType` calls `updateDirectNullabilityAnnotationsForType` for every annotation, and to restore the old text in `capturedTypeAtNullUnmarkedBoundary`. If the new representation stays, every read of a return or functional interface parameter type has to use the capture's effective upper bound, as `getTypeNullnessForRead` does. Add the reproducer to the tests.
- Retest: Tests exist in which all three statements of the reproducer are reported, and so is `Collections.unmodifiableList(l).forEach(x -> x.toString())` for a `List<?> l`, which is also silent at the reviewed head. `head(names).hashCode()` for a `List<? extends String>` still reports nothing.

### F9 minor: The message for a capture nested under `? extends` no longer shows that the capture is nullable (result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:505-517` · Confidence: high

- Problem: The inferred `@Nullable` moves from the capture to its upper bound, which is not printed, and no bound details are added when the target argument is `? extends Foo<?>`. The user sees an error with no nullness in it.
- Evidence:
  - fact: The reproducer prints `incompatible types: List<Foo<@Nullable capture of ?>> cannot be converted to List<? extends Foo<?>>` at the base and `incompatible types: List<Foo<capture of ?>> cannot be converted to List<? extends Foo<?>>` at the head. Run as a temporary `CompilationTestHelper` case (JSpecify mode, `OnlyNullMarked=true`) with `./gradlew --offline :nullaway:test --tests <case>` at both revisions, JDK 25.
  - fact: `firstWildcardBoundMismatch` (`GenericsChecks.java:459`) compares two wildcards, two class types, or two arrays, and returns `null` for a wildcard target with a class-type source.
  - fact: With the synthetic-annotation branch of `visitCapturedType` disabled at the head, the text of the base returns.
- Reproducer:

  ```java
  static class Foo<T> {}
  @NullUnmarked static class Box<T> {}
  @NullUnmarked static class Api {
    static Box<?> wildcard() { return null; }
    static <T> List<Foo<T>> convert(Box<T> box) { return null; }
  }
  static void f() {
    var r = Api.convert(Api.wildcard());
    // current: List<Foo<capture of ?>> cannot be converted to List<? extends Foo<?>>
    // expected: the message says that the capture's upper bound is @Nullable
    List<? extends Foo<?>> t = r;
  }
  ```

- Proposed solution: Removing the branch, as F6 proposes, brings the annotation back. If the branch stays, the message has to show the capture's bound in another way: `incompatible types: List<Foo<capture of ?>> cannot be converted to List<? extends Foo<?>> (target wildcard upper bound is Object; source wildcard upper bound is @Nullable Object; source wildcard is the type argument for type variable T of Box)`.
- Retest: The reproducer's message shows that the source capture is nullable, on the capture or as its upper bound. So does the message for the target `List<? extends Foo<? extends Object>>`, which shows no nullness at the reviewed head.

## Findings without a class

### F11 minor: The description does not mention that inferred nullness is now stored on a capture's upper bound, or that this change removes and rewords diagnostics when no other checker runs (intent-scope,change-description)

no line · Confidence: high

- Problem: The description becomes the squash commit body, so a user whose warnings change finds no explanation there.
- Evidence:
  - fact: The description covers only `fresh capture conversions of the containing parameterized types when wildcard containment needs an implicit upper bound`. The later messages are of the form `cleanup`, `fix issue with captures`, and `update test expectations`.
  - fact: The code of `weirdErrorMessageReducedFromSpring` reports an inference failure and `incompatible types` at the base, and only the inference failure at the head. With `-XepOpt:NullAway:WarnOnGenericInferenceFailure=false`, the base reports `incompatible types` and the head reports nothing.
  - fact: `GenericMethodTests.capturedTypeAtNullUnmarkedBoundary` had to change its expected text from `Foo<@Nullable capture of ?>` to `Foo<capture of ?>`.
  - fact: With the synthetic-annotation branch of `TypeSubstitutionUtils.visitCapturedType` disabled at the head, `:nullaway:test` fails only in that test, so the fix of #1840 does not need the branch.
- Proposed solution: For whatever part of this stays after the code findings are settled, add the outcome to the description: where inferred nullness on a capture is stored and why the fix needs it, that a mismatch already reported as an inference failure is not reported a second time and is therefore silent when `WarnOnGenericInferenceFailure` is `false`, and that `@Nullable` is no longer printed on such a capture.
- Retest: The description names each of these diagnostic changes that the head still makes, or the head no longer makes them.

### F12 minor: The description says capture conversion is kept lazy, but both types are captured before any argument needs the bound (intent-scope)

`nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:100-106` · Confidence: high

- Evidence:
  - fact: The first commit's body says `Keep capture conversion lazy and avoid it for explicit extends wildcards.`
  - fact: `visitClassType` calls `effectiveUpperBoundsForTypeArguments` for both types up front, and that method captures the whole type when any argument is an unbounded or `super` wildcard (`GenericsUtils.java:110-113`).
  - fact: For a target `Foo<? super String>` the bounds are never read: the `SUPER` case in `wildcardContains` calls `superWildcardContains(lhsWildcard, rhsTypeArgument)`.
- Proposed solution: Describe what the code does: a parameterized type is captured only when it has a direct unbounded or `super` wildcard argument.
- Retest: The description's statement about when capture conversion runs matches `effectiveUpperBoundsForTypeArguments` and its caller.

### F13 minor: No test covers an implicit bound that depends on another capture after javac has changed the wildcard's bound, so `captureToFormalTypeVar` can be removed with every test green (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:118-125` · Confidence: high

- Problem: Removing it brings the false report of #1840 back for dependent bounds. The dependent-bound test runs without the type inspection, and the inspection tests use a class with one type parameter.
- Evidence:
  - fact: With `captureToFormalTypeVar.get(capturedUpperBound)` replaced by `null` at the head, the full `:nullaway:test` run passes.
  - fact: The reproducer reports `incompatible types: Pair<?, ?> cannot be converted to Pair<?, ? extends Object>` at the base and with that replacement, and nothing at the head.
- Reproducer:

  ```java
  // on makeTypeInspectionHelper()
  static class Root<R extends @Nullable Object> {}
  static class Base<A extends @Nullable Object> extends Root<A> {}
  static class Pair<T, U extends T> extends Base<T> {}
  static void test(Pair<?, ?> pair) {
    Pair<?, ? extends Object> target = pair; // no diagnostic expected
  }
  ```

- Proposed solution: Add the case to `BytecodeGenericsTests`. It needs no separately compiled class.
- Retest: A test runs the type inspection before NullAway on a class whose second type parameter is bounded by its first, and it fails when the type variable of the first capture is taken from `WildcardType.bound`.

### F14 minor: The type-inspection tests cover only an unbounded wildcard that must stay silent, not `? super` or the missed report (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/BytecodeGenericsTests.java:31-35` · Confidence: high

- Problem: The stale bound also affects a `? super` wildcard, and it works in the other direction: where the supertype's parameter is non-null and the class's own is nullable, an error goes missing. The change fixes both, and no test would notice if either came back. Without a case that must report, the two silent tests also do not show that NullAway still checks these types.
- Evidence:
  - fact: With the type inspection before NullAway, `SeparatelyCompiledQueue.producerIndex(queue)` for a `SeparatelyCompiledQueue<? super String>` is reported at the base and accepted at the head.
  - fact: The reproducer's expected report is missing at the base and present at the head.
  - fact: Both new inspection tests expect no diagnostic.
- Reproducer:

  ```java
  // on makeTypeInspectionHelper()
  static class Root<R> {}
  static class Top<A> extends Root<A> {}
  static class Sub<T extends @Nullable Object> extends Top<T> {}
  static void test(Sub<?> sub) {
    // BUG: Diagnostic contains: incompatible types
    Sub<? extends Object> target = sub; // base: no diagnostic; head: reported
  }
  ```

- Proposed solution: Add both cases to `BytecodeGenericsTests`.
- Retest: After the type inspection, one test accepts a `? super String` argument for `SeparatelyCompiledQueue<?>`, and one expects the report for a nullable type parameter under a non-null supertype parameter. Both fail on the base commit.

### F15 minor: No test fails when the rule that an annotation directly on a capture takes precedence is removed (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:201-208` · Confidence: high

- Problem: Without the rule, a field of type `Foo<@NonNull T>` gets a false report and one of type `Foo<@Nullable T>` loses its report.
- Evidence:
  - fact: With `captureHasDirectNullnessAnnotation` always `false` at the head, the full `:nullaway:test` run passes, and both cases of the reproducer give the wrong result.
  - fact: `GenericMethodTests.capturedTypeGetsDirectNullableAnnotationFromTypeVariableUse` covers `@Nullable` only, with a target class whose own bound is `@Nullable Object`.
  - inference: That bound makes the result nullable without the annotation, so the test cannot see the rule.
- Reproducer:

  ```java
  static class Foo<T extends @Nullable Object> {}
  static class Holder<T extends @Nullable Object> {
    Foo<@NonNull T> value = new Foo<@NonNull T>();
  }
  static void nonNullUse(Holder<?> h) {
    Foo<? extends Object> r = h.value; // no diagnostic expected
  }
  static class Limited<T extends String> {
    Foo<@Nullable T> value = new Foo<@Nullable T>();
  }
  static void nullableUse(Limited<?> h) {
    // BUG: Diagnostic contains: incompatible types
    Foo<? extends String> r = h.value;
  }
  ```

- Proposed solution: Add both cases.
- Retest: Tests assert both results of the reproducer, and each fails when annotations directly on a capture are ignored.

### F16 minor: `identicalLookingWildcardNestedInArrayErrorMessage` no longer checks a message about a wildcard nested in an array (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java:1501-1506` · Confidence: high

- Problem: Its new expectation is an inference failure that mentions no array and no wildcard bounds, so the array branch of `firstWildcardBoundMismatch` has lost its only test. The base already reported the same inference failure on this line, so the expectation does not show the change either.
- Evidence:
  - fact: With the array branch of `GenericsChecks.firstWildcardBoundMismatch` disabled at the head, the full `:nullaway:test` run passes. The reproducer then prints the message without the part in parentheses.
  - fact: The rewritten test passes on the base's main sources.
- Reproducer:

  ```java
  static class Foo<T> {}
  @NullUnmarked static class Box<T> {}
  @NullUnmarked static class Api {
    static Box<?> wildcard() { return null; }
    static <T> Foo<T>[] convert(Box<T> box) { return null; }
  }
  static Foo<?>[] test() {
    var result = Api.convert(Api.wildcard());
    // BUG: Diagnostic contains: incompatible types: Foo<capture of ?> [] cannot be converted to Foo<?> [] (target wildcard upper bound is Object; source wildcard upper bound is @Nullable Object; source wildcard is the type argument for type variable T of Box)
    return result;
  }
  ```

- Proposed solution: Give the test a source that still reaches the array message, as in the reproducer, and keep the inference-failure expectation in a test named for it.
- Retest: A test asserts the wildcard-bound details of an `incompatible types` message for array types, and it fails when the array branch of `firstWildcardBoundMismatch` returns null.

### F17 minor: The `visitCapturedType` Javadoc says wildcard-aware checks ignore annotations directly on the captured type, but `resolveEffectiveUpperBound` now gives them precedence (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:497-499` (outside the diff) · Confidence: high

- Problem: A maintainer who relies on the sentence would treat the direct annotation this method restores as having no effect on containment.
- Evidence:
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/TypeSubstitutionUtils.java:498-499: `Wildcard-aware checks use these bounds rather than annotations directly on the captured type.`
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:201-208: `An explicit annotation on the capture is a use-site projection and takes precedence over both the capture's structural bound and declaration-level fallback information.`, followed by the code that applies it.
- Proposed solution: Replace the last sentence of this paragraph, for example: `For these wildcards, a nullness annotation directly on the captured type takes precedence over that bound in wildcard-aware checks.`
- Retest: The Javadoc of `visitCapturedType` and the code of `resolveEffectiveUpperBound` agree on whether a direct annotation on a capture of an unbounded or super wildcard decides the bound.

### F18 minor: The `@param` text says an argument that is not a wildcard is its own upper bound, which is false for a captured type (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:160-167` · Confidence: high

- Problem: A capture is a type variable, as the comment inside this method points out, and its bound is passed as a different type.
- Evidence:
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:160-163: `({@code rhsTypeArgument} itself if not a wildcard)`.
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:175: `A captured LHS is a type variable, not a wildcard formal`.
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:132-135 and 150-157 resolve a `CapturedType` argument to its structural upper bound.
- Suggestion:

  ```java
     * @param lhsUpperBound the upper bound of {@code lhsTypeArgument} ({@code lhsTypeArgument} itself
     *     if neither a wildcard nor a capture)
     * @param rhsUpperBound the upper bound of {@code rhsTypeArgument} ({@code rhsTypeArgument} itself
     *     if neither a wildcard nor a capture)
     * @return whether {@code rhsTypeArgument} is contained by {@code lhsTypeArgument}
     */
    private boolean typeArgumentContainedBy(
        Type lhsTypeArgument, Type rhsTypeArgument, Type lhsUpperBound, Type rhsUpperBound) {
  ```

- Retest: The `@param` text for both bounds is true for a wildcard, a capture, and a concrete type argument.

### F19 minor: The Javadoc of the bound computation uses "contextual bound" and "structural upper bound" without a definition or an example, so its rules cannot be followed without the body (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:72-88` · Confidence: high

- Problem: The Javadoc of `resolveEffectiveUpperBound` builds on the same terms when it says that the formal stops supplying nullability once capture substitution replaced its declared bound. A reader cannot tell for which types that happens.
- Evidence:
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:75-79: `recover the contextual bound` and `use their structural upper bounds`; neither term is defined in the file.
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:167-171: `Nullability from the corresponding declaration formal is consulted only when its declared upper bound has the same underlying Java type as the compiler-computed structural bound.` No example follows.
  - fact: `WildcardTests.unboundedWildcardUsesSubstitutedDependentFormalBound` has the example: `Pair<T extends @Nullable Object, U extends T>` with `Pair<String, ?>`.
- Proposed solution: Say what each term means and give the example once: for `class Pair<T, U extends T>`, the second argument of `Pair<String, ?>` has the upper bound `String`, the declared bound `T` after substitution, and because `String` is not `T`, the nullability of the declared bound is not applied. The structural upper bound is the one javac stores on the capture, `CapturedType.getUpperBound()`.
- Retest: From the Javadoc alone, a reader can state the upper bound of the second argument of `Pair<String, ?>` and whether the declaration of `U` contributes nullability to it.

### F20 minor: The new comments call a type variable a `declaration formal` or just `formal`, which in the neighboring class means the type argument on the left side (vocabulary)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:167-177` · Confidence: high

- Evidence:
  - fact: `GenericsUtils.java` uses `declaration formal` or a bare `formal` for a type variable at lines 133-134, 142, 168-176, 196, 210, 225, and 257, and so do the test names `inferredCaptureRetainsOriginFormalNullabilityAcrossGenericTypes` and `inferredCaptureBoundTakesPrecedenceOverDestinationFormalBound`.
  - fact: In `CheckIdenticalNullabilityVisitor.java:213-216`, `a formal {@code ?}` is the type argument on the left side, not a type variable. The phrase `declaration formal` occurs nowhere at the base.
  - fact: This method's own parameters are named `formalTypeVariable` and `captureToFormalTypeVar`.
- Proposed solution: Write `formal type variable` in each of these places, and `type variable` in the two test names.
- Retest: No comment or test name that the change adds uses `formal` as a noun for a type variable.

### F22 nit: The comments call an annotation on a capture a `use-site projection`, a term that Java defines for something else (vocabulary)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:201-203` · Confidence: medium

- Evidence:
  - fact: The phrase is used twice, here and at `TypeSubstitutionUtils.java:509`, and neither place defines it. `projection` occurs nowhere in the sources at the base revision.
  - inference: In the Java Language Specification (section 4.10.5, Type Projections), a projection maps a type that mentions captured type variables to one that does not. No annotation is involved. The section was not available locally and is cited from memory.
- Proposed solution: Name what the code checks, here and at `TypeSubstitutionUtils.java:509`: an annotation directly on the capture.
- Retest: No comment the change adds uses `projection` for an annotation on a capture.

### F23 nit: `effectiveWildcardUpperBound` repeats the case split and the fallback that `resolveEffectiveUpperBound` already has (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:51-60` · Confidence: high

- Evidence:
  - fact: `resolveEffectiveUpperBound` uses `capturedType.wildcard.bound` when `formalTypeVariable` is `null` (`GenericsUtils.java:209-213`), handles a `WildcardType`, and returns any other type unchanged (`:235-238`).
  - fact: With this simplification and the two others in this file applied together, `:nullaway:test` passes.
- Suggestion:

  ```java
      return resolveEffectiveUpperBound(typeArg, null, Map.of(), state, config, handler);
  ```

- Retest: `effectiveWildcardUpperBound` does not compute the fallback type variable itself, and `:nullaway:test` passes.

### F24 nit: `groundTypeArgument` has the same three steps twice, once for captures and once for wildcards (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:418-433` · Confidence: high

- Evidence:
  - fact: Both branches return the super bound for `BoundKind.SUPER` and the effective upper bound otherwise. `asWildcard` returns the wildcard for both kinds of type and `null` for a capture without one.
  - fact: With this simplification and the two others in this file applied together, `:nullaway:test` passes.
- Proposed solution: Unwrap the argument with `asWildcard`, return the lower bound for `BoundKind.SUPER` once, and get the upper bound with one call for both kinds of type, from the source that F31 settles on.
- Retest: `groundTypeArgument` handles `BoundKind.SUPER` in one place, and `:nullaway:test` passes.

### F25 nit: The fallback to the `formalTypeVariable` parameter in the wildcard branch can never supply a type variable (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:226` · Confidence: high

- Evidence:
  - fact: With this simplification and the two others in this file applied together, `:nullaway:test` passes.
- Proposed solution: Remove the fallback. If F35 replaces this read of `bound`, the fallback goes with it.
- Retest: The wildcard branch has no fallback that every caller leaves `null`, or a caller passes a type variable for an unbounded wildcard.

### F26 nit: The Javadoc no longer says that `WildcardType.bound` can be null for types read from class files before JDK 23, which is a second reason for the capture conversion (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:75-79` · Confidence: high

- Problem: The remaining text gives only the mutation as the reason. A maintainer who finds a javac version without the mutation could go back to reading `bound`, which passes on a recent JDK and brings #1732 back on JDK 17 and 21.
- Evidence:
  - fact: The base documented it on `wildcardUpperBound`: `Before JDK 23, javac does not associate wildcard type arguments read from classfiles with their corresponding formal type variables.` The change deletes this and every mention of #1732 under `nullaway/src/main`.
  - fact: CI still runs JDK 17 and 21 (`.github/workflows/continuous-integration.yml:39-40`).
- Proposed solution: Add to this paragraph that before JDK 23 `WildcardType.bound` is not set for wildcards read from class files (#1732).
- Retest: The Javadoc or an inline comment at the capture conversion names both reasons not to read `WildcardType.bound`: it can be stale, and before JDK 23 it can be null for types from class files.

### F27 nit: The Javadoc of `effectiveUpperBoundsForTypeArguments` does not say that `classType` must not be raw, and a raw type fails the size check (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:81` · Confidence: high

- Evidence:
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:91-94 verifies `typeArguments.size() == correspondingTypeVariables.size()`.
  - fact: The only caller returns earlier for raw types (nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:87).
  - inference: A raw `Pair` has no type arguments and two declared type variables, so the check would throw `VerifyException`.
- Suggestion:

  ```java
     * @param classType the parameterized type whose arguments are being inspected; must not be raw
  ```

- Retest: The `@param classType` text states what happens for, or excludes, a raw type.

### F28 nit: The `visitClassType` Javadoc says "when wildcard handling is enabled" but no longer names the option that enables it (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/generics/CheckIdenticalNullabilityVisitor.java:45-47` · Confidence: high

- Evidence:
  - fact: The base text was `When {@link Config#handleWildcardGenerics()} is enabled`; the method still tests `config.handleWildcardGenerics()` at line 59.
- Suggestion:

  ```java
     * <p>The RHS is aligned with the LHS's base type before comparing type arguments. When {@link
     * Config#handleWildcardGenerics()} is enabled and the RHS itself is a wildcard or capture, the
     * comparison continues with its upper bound.
  ```

- Retest: The Javadoc names or links the configuration option.

### F29 nit: The comment in the `asFluxArray` test names `asFlux`, a method this test does not declare (comments,tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java:1503` · Confidence: high

- Evidence:
  - fact: nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java:1498 declares `asFluxArray`; line 1503 says `asFlux requires V to be @NonNull`.
- Suggestion:

  ```java
                  // asFluxArray requires V to be @NonNull
  ```

- Retest: The comment names the method the test calls.

## Held until the code is settled

### F21 minor: The title names a javac mechanism and not the effect, so a reader of the history cannot tell that it fixes false incompatible-type errors (change-description)

no line · Confidence: high

- Evidence:
  - fact: Title: `Avoid stale wildcard bounds after javac supertype inspection`.
  - fact: The effect is stated only at the end of the first paragraph: `report an incompatibility between types that otherwise appear identical`.
- Proposed solution: For example: `Fix false incompatible-type errors for wildcards after another checker inspects supertypes`.
- Retest: The title names the effect a NullAway user sees.

### F30 nit: The two `Tests: ./gradlew ...` lines repeat what CI runs and would land in the squash commit body; drop them (change-description)

no line · Confidence: high

- Evidence:
  - fact: The description ends with `Tests: ./gradlew :nullaway:test --tests ...` and `Tests: ./gradlew :nullaway:buildWithNullAway`; the repository squash-merges with the description as the commit body (AGENTS.md, "Pull requests").
- Retest: The description has no command that only repeats CI.

## Older than this change

### F33 major, pre-existing: An enhanced `for` over a `Sub<?>` reads its elements as `@Nullable` when only the supertype's type parameter allows null (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1167-1170` (outside the diff) · Confidence: high

- Problem: The loop variable gets a false "dereferenced expression is @Nullable" error. This includes every `@NullMarked` class that reaches `Iterable` through an unannotated type such as `Collection`.
- Evidence:
  - fact: `overSub`, `overCollection`, and `dependent` report `dereferenced expression 'o' is @Nullable` (`'s'` in the last) at the head and at the base. With `Sub<? extends Object>` or with a type variable `T` in place of `?`, neither revision reports anything. Run as a temporary `CompilationTestHelper` case (JSpecify mode, `OnlyNullMarked=true`) with `./gradlew --offline :nullaway:test --tests <case>` at both revisions, JDK 25.
  - fact: `GenericsChecks.java:1160-1169` converts the expression's type to `Iterable` first, and then calls `effectiveWildcardUpperBound` with the lone type argument.
  - inference: The conversion replaces the wildcard's formal type variable with that of a supertype, and a dependent bound is not substituted, so both give the bound of another type parameter.
- Reproducer:

  ```java
  interface Items<A extends @Nullable Object> extends Iterable<A> {}
  static abstract class Sub<E> implements Items<E> {}
  static void overSub(Sub<?> q) {
    for (Object o : q) { o.toString(); } // current: 'o' is @Nullable; expected: no diagnostic
  }
  static abstract class Coll<E> implements Collection<E> {}
  static void overCollection(Coll<?> q) {
    for (Object o : q) { o.toString(); } // current: 'o' is @Nullable; expected: no diagnostic
  }
  static abstract class Dep<T extends @Nullable Object, U extends T> implements Iterable<U> {}
  static void dependent(Dep<String, ?> q) {
    for (String s : q) { s.length(); } // current: 's' is @Nullable; expected: no diagnostic
  }
  ```

- Proposed solution: The element's upper bound should be the one the wildcard had in the expression's type, before the conversion to `Iterable`, with dependent bounds substituted. Once a bound travels with its wildcard, as F35 asks, the loop only has to read it.
- Retest: The three loops report nothing. A loop over `Dep<@Nullable String, ?>` and one over `Items<?>` still report the dereference.
- Disposition: follow_up
- Follow-up: not filed

### F34 major, pre-existing: A value returned by an inherited method of a `Sub<?>`, or by a method whose type variable has a dependent bound, is read as `@Nullable` when the wildcard's bound is non-null (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3630-3634` (outside the diff) · Confidence: high

- Problem: Correct code gets a dereference, argument, or return error. The assignment check now computes the dependent bound correctly, and this read does not.
- Evidence:
  - fact: `inherited` reports `dereferenced expression 'q.get()' is @Nullable` and `dependent` reports `dereferenced expression 'p.get()' is @Nullable`, at the head and at the base. With `? extends Object` and `? extends String`, neither revision reports anything. Run as a temporary `CompilationTestHelper` case (JSpecify mode, `OnlyNullMarked=true`) with `./gradlew --offline :nullaway:test --tests <case>` at both revisions, JDK 25.
  - fact: `return q.get();` from a method that returns `Object` and passing `q.get()` to an `Object` parameter are rejected in the same way at both revisions.
  - fact: `GenericsChecks.java:3631-3632` calls `effectiveWildcardUpperBound` on the method's return type, without the receiver's type.
  - inference: Viewing the method as a member of the receiver replaces the wildcard's formal type variable with that of the class that declares the method.
- Reproducer:

  ```java
  static abstract class Base<A extends @Nullable Object> { abstract A get(); }
  static abstract class Sub<E> extends Base<E> {}
  static void inherited(Sub<?> q) {
    q.get().toString(); // current: 'q.get()' is @Nullable; expected: no diagnostic
  }
  static abstract class Pair<T extends @Nullable Object, U extends T> { abstract U get(); }
  static void dependent(Pair<String, ?> p) {
    p.get().length(); // current: 'p.get()' is @Nullable; expected: no diagnostic
  }
  ```

- Proposed solution: The nullness of the value should come from the receiver's type argument, decided from the parameterized type the wildcard was written in, before the method is viewed as a member of it. Once a bound travels with its wildcard, as F35 asks, the read only has to use it.
- Retest: Both methods report nothing. `q.iterator().next().toString()` for a `Coll<?> q` with `abstract class Coll<E> implements Iterable<E>` also reports nothing; it fails at the reviewed head. `p.get().length()` for a `Pair<@Nullable String, ?>` still reports.
- Disposition: follow_up
- Follow-up: not filed

### F36 major, pre-existing: A library model that annotates a type variable nested in a return type is ignored when the receiver's type argument is `?` (correctness)

`nullaway/src/main/java/com/uber/nullaway/librarymodel/AddAnnotationToNestedTypeVisitor.java:93-98` (outside the diff) · Confidence: high

- Problem: A `@Nullable` model loses its report, and a `@NonNull` model gives a false one.
- Evidence:
  - fact: `nullable` reports nothing, and `nonNull` reports `incompatible types: Foo<capture of ?> cannot be converted to Foo<? extends Object>`, at the head and at the base. With an `LM<String>` receiver, the first is reported at both. The models were supplied by a temporary `LibraryModels` service provider. Run as a temporary `CompilationTestHelper` case (JSpecify mode, `OnlyNullMarked=true`) with `./gradlew --offline :nullaway:test --tests <case>` at both revisions, JDK 25.
  - fact: `AddAnnotationToNestedTypeVisitor.java:93-98` returns the wildcard unchanged when the path ends at it: `leave the wildcard unchanged and rely on the dedicated top-level parameter/return model.` No such model exists for a nested position.
  - fact: Applying the annotation to the implicit bound of the unbounded wildcard there, when the path is not empty, gives the expected result for both methods at the base. At the head it does not, because the compatibility check ignores a modeled bound, which F32 reports.
- Reproducer:

  ```java
  static class Foo<T extends @Nullable Object> {}
  abstract static class LMNullable<T extends String> {
    abstract Foo<T> value(); // library model: TYPE_ARGUMENT 0 of the return type is @Nullable
  }
  abstract static class LMNonNull<T extends @Nullable Object> {
    abstract Foo<T> value(); // library model: TYPE_ARGUMENT 0 of the return type is @NonNull
  }
  static void nullable(LMNullable<?> m) {
    Foo<? extends String> r = m.value(); // current: no diagnostic; expected: incompatible types
  }
  static void nonNull(LMNonNull<?> m) {
    Foo<? extends Object> r = m.value(); // current: incompatible types; expected: no diagnostic
  }
  ```

- Proposed solution: Where a nested path ends at an unbounded wildcard that replaced a type variable, the annotation should go to the wildcard's implicit upper bound, as `visitCapturedType` does for a capture. The compatibility check has to read that bound, which F32 asks for.
- Retest: `nullable` reports `incompatible types` and `nonNull` reports nothing. Passing `m.value()` of `nullable` to a `Foo<? extends String>` parameter also reports; it is silent at the reviewed head.
- Disposition: follow_up
- Follow-up: not filed

### F10 minor, pre-existing: After another checker inspects supertypes, the "is the type argument for type variable" note names a type variable of a supertype (result-fidelity,telemetry)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:555-564` (outside the diff) · Confidence: high

- Problem: The user is sent to a class that occurs nowhere in the reported types.
- Evidence:
  - fact: With the change's `TypeInspectionChecker` before NullAway, the reproducer's message ends in `source wildcard is the type argument for type variable E of AbstractQueue`; with NullAway alone it ends in `type variable E of NQ`. The base prints the same two texts. Run as a temporary `CompilationTestHelper` case, JDK 25.
  - fact: `GenericsChecks.java:555`: `Type.TypeVar formalTypeVariable = capturedType.wildcard.bound;`.
  - fact: The position in the containing type is not a substitute: for `Result<? extends Object> r = source.result()` with `Source<E extends @Nullable Object>`, the note correctly says `type variable E of Source`, while the position would give `R of Result`.
- Reproducer:

  ```java
  // TypeInspectionChecker runs before NullAway
  static abstract class NQ<E extends @Nullable Object> extends AbstractQueue<E> {}
  static <X> X id(X x) { return x; }
  static void m(NQ<?> q) {
    // current: "... type variable E of AbstractQueue"; expected: "... type variable E of NQ"
    NQ<? extends Object> r = id(q);
  }
  ```

- Proposed solution: The note should take the type variable whose wildcard was captured from a source that javac does not overwrite, or be left out where only the mutable field is available. The reproducer then prints, with or without the other checker: `incompatible types: NQ<capture of ?> cannot be converted to NQ<? extends Object> (target wildcard upper bound is Object; source wildcard upper bound is @Nullable Object; source wildcard is the type argument for type variable E of NQ)`.
- Retest: With the type inspection first, the reproducer's message does not name `AbstractQueue`. The message for `P<?, ? extends Object> t = id(p)` with `P<K, W extends @Nullable Object> extends AbstractSet<K>` does not name `AbstractSet`, as it does at the reviewed head.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- Behavior on JDK 17 with Error Prone 2.42.0 was not run, because that version is not in the offline cache; before JDK 23 wildcards read from class files have no formal type variable, so results there could differ.
- The text of issues #1840 and #1732 was not available, so the reproducers were not compared with the original reports.
- User documentation lives in a wiki outside the repository, so whether a page there is now wrong was not checked.
