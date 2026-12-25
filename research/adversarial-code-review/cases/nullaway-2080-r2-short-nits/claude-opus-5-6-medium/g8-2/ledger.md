# Review ledger: Check method references consistently across target contexts

https://github.com/uber/NullAway/pull/2080 · revision 158d0ff2e717c5866808d123e1b6851a9e16d2cc

Result: REQUEST_CHANGES (14 major, 13 minor, 6 nit)
Axes run: correctness (single, profile medium; not read: 0 of 498 lines (0%), scanned only: 0, shards/unread.md), performance (single, profile medium; not read: 0 of 498 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 2341 lines (0%), scanned only: 0, shards/unread.md), change-description (single after a rerun, first in group-1, profile medium), comments (single after a rerun, first in group-1, profile medium), naive-reader (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 498 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 498 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), measurements (coverage 212/212 lines, 139/146 branches; mutation 89 of 92 killed with PIT 1.30.2, because the pinned 1.30.1 is not cached offline; testErrorProneOldest and other-JDK test tasks not run), family-sweep (FAM1 (root cause F39) and FAM2 (root cause F40), one sweep because they share sites); skipped: security (no trust boundary, input handling, secret or dependency changes), reliability (no timeout, retry, limit or resumption changes), concurrency-lifecycle (no threads, locks, shared state or resource ownership change), formats (no hand-written format changes), helm-charts (no Helm chart changes), agent-instructions (no instruction or decision-record file changes); failed: none
Not checked: The new checks on JDK 17 and 21 and with the oldest supported Error Prone, which the last commit is about: Error Prone 2.36.0 was not available offline, so testErrorProneOldest did not run, and the other results come from JDK 25

## Class C1: Type arguments whose nullness is not specified are compared as if it were

Root cause: No recovered target or stored type says whether the nullness of its type arguments is specified, so checks and inference rely on type arguments that an unmarked declaration writes or that javac's instantiation has stripped of `@Nullable`; F39 carries the fix, and F7 and F8 cover the same question for the referenced method and for joint inference (F1, F2, F7, F8, F31, F32, F33, F39).

### F1 major: Conditional and switch results are checked against type arguments that `@NullUnmarked` code declares, where the same plain value is accepted (correctness,compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2762-2773` · Confidence: high

- Problem: The nullness of those type arguments is unspecified. Code that compiled cleanly now fails when it passes or assigns a switch result to an unmarked parameter or field, or returns a conditional or switch from a lambda whose target an unmarked interface, method, or field declares.
- Evidence:
  - fact: Compiled in JSpecify mode with `OnlyNullMarked=true`: the base revision reports nothing for `argument`, `field`, and `lambda`. The head reports `Switch expression must have type List<String> but the sub-expression has type List<@Nullable String>` for `argument` and `field`, and the `Conditional expression must have type ...` form on both arms in `lambda`. `plain` reports nothing at either revision.
  - fact: `NullAway.java:608-611` returns before the generics check when the assigned symbol is unannotated, and `NullAway.java:1434-1438` says "Type arguments of an unannotated method's return type are unspecified, so they are not compared".
  - fact: The change states the same rule for references: "Type arguments of an unmarked functional interface method have unspecified nullness, as for the arguments of a call to an unmarked method" (`GenericsChecks.java:3159-3160`). `checkConditionalOrSwitchResults` uses the target without asking which declaration supplies it.
  - fact: A conditional (not a switch) passed to an unmarked method or assigned to an unmarked field is already reported at the base revision; the switch and lambda-return cases are new.
  - fact: `java.util.function.Supplier` counts as unmarked too, unless the configuration marks it. Skipping every target of an unmarked functional interface method also removed the errors that commit b15066de announces for `Supplier<List<String>> s = () -> flag ? nullableElements : nonNullElements;`. With that skip, and the same for unmarked parameters and fields, `:nullaway:test` still passes.
  - fact: The interface itself may be marked. With `interface Source<X extends @Nullable Object> { X get(); }` and unmarked declarations of type `Source<List<String>>`, the base reports nothing and the head reports the `Conditional expression` error twice for each of `Legacy.takeSource(() -> b ? nulls() : nulls())`, `Legacy.sourceField = () -> b ? nulls() : nulls()`, and the same lambda passed to an unmarked generic method. `Legacy.takeSource(() -> nulls())` is accepted at both.
  - fact: For `Map<String, List<String>> o` in marked code, `o.computeIfAbsent("", k -> k.isEmpty() ? nulls() : nulls())` is reported at the head. Marked code writes that `List<String>`, so this report is right although `Map` is unmarked.
- Reproducer:

  ```java
  @NullMarked class Test {
    @NullUnmarked static class Legacy {
      static List<String> field;
      static void take(List<String> l) {}
    }
    @NullUnmarked interface LegacyFn { List<String> get(); }
    static List<@Nullable String> nulls() { return new ArrayList<>(); }

    void plain() { Legacy.take(nulls()); Legacy.field = nulls(); LegacyFn f = () -> nulls(); } // no error
    // current: "Switch expression must have type List<String> ..."; expected: no error
    void argument(int k) { Legacy.take(switch (k) { default -> nulls(); }); }
    void field(int k) { Legacy.field = switch (k) { default -> nulls(); }; }
    // current: "Conditional expression must have type List<String> ..." twice; expected: no error
    void lambda(boolean b) { LegacyFn f = () -> b ? nulls() : nulls(); }
  }
  ```

- Proposed solution: F39 carries the fix: the target says whether the nullness of its type arguments is specified, and `checkConditionalOrSwitchResults` compares only where it is. Testing only whether the functional interface method is unmarked is not enough, because an unmarked method or field can write the type arguments of a marked interface. If F39 is deferred, take the check of results whose target an unmarked declaration supplies out of this change.
- Retest: `argument`, `field`, and `lambda` report nothing, and neither do a switch passed to an unmarked constructor, a block lambda `() -> { return b ? nulls() : nulls(); }` for `LegacyFn`, or a conditional inside a `yield` passed to `Legacy.take`. For a marked interface `Source<X>`, `() -> b ? nulls() : nulls()` reports nothing as the argument of an unmarked method, or of an unmarked generic method, that takes `Source<List<String>>`, and as the value of an unmarked field of that type. The same switch passed to a marked method that takes `List<String>` still reports the mismatch. The two `Supplier<List<String>>` examples of commit b15066de are still reported, or the text that lands no longer announces them.

### F2 major: A lambda passed to a generic method gets a false error when it returns a conditional or switch whose type has nested `@Nullable` type arguments (compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2920-2929` · Confidence: high

- Problem: The lambda's recorded type is then javac's instantiation of the type variable, which has lost the nested `@Nullable`. Correct code such as `optional.map(v -> flag ? v : other)` compiled cleanly before.
- Evidence:
  - fact: Compiled in JSpecify mode with `OnlyNullMarked=true`: the base reports nothing for the reproducer. The head reports `Conditional expression must have type List<String> but the sub-expression has type List<@Nullable String>` twice for `conditional`, the `Switch expression` form once for `switched`, and `Conditional expression must have type @Nullable List<String> ...` twice for `mapped`.
  - fact: `run(() -> box.values())` and `n.map(v -> v)` report nothing at the head.
  - fact: The result is right where the instantiation is written or comes from an assignment: `s.<List<@Nullable String>>map(v -> b ? nulls() : nulls())` and `Optional<List<@Nullable String>> r = s.map(v -> b ? nulls() : nulls())` report nothing.
  - fact: `Type lambdaType = castToNonNull(getPolyExpressionType(lambda));` (`GenericsChecks.java:2921`); the stored type is javac's type updated with the inferred nullness of the type variables (`GenericsChecks.java:1552-1563`), which holds no nullness for type arguments nested in what a variable stands for.
- Reproducer:

  ```java
  @NullMarked class Test {
    static class Box<T> { List<@Nullable T> values() { throw new RuntimeException(); } }
    static <U extends @Nullable Object> U run(Supplier<U> s) { return s.get(); }

    void conditional(Box<String> box, boolean flag) {
      run(() -> flag ? box.values() : box.values()); // current: 2 errors; expected: none
    }
    void switched(Box<String> box, int key) {
      run(() -> switch (key) { default -> box.values(); }); // current: 1 error; expected: none
    }
    void mapped(Optional<List<@Nullable String>> n, List<@Nullable String> other, boolean flag) {
      n.map(v -> flag ? v : other); // current: 2 errors; expected: none
    }
  }
  ```

- Proposed solution: F39 carries the fix: the target of such a lambda's results has unspecified nested nullness. The type itself still has to be returned, because `checkTypeParameterNullnessForFunctionReturnType` requires a target for a returned lambda (`GenericsChecks.java:2551`). If F39 is deferred, take the check of results returned from a lambda that is an argument of a generic call out of this change. That does not cover a method reference (F32) or a switch passed directly (F33).
- Retest: The three methods of the reproducer, and the block form `run(() -> { return switch (key) { default -> box.values(); }; })`, report nothing. A conditional with `List<@Nullable String>` arms returned from a lambda for a marked interface whose target is declared to return `List<String>` is still reported.

### F7 major: References to `@NullUnmarked` methods now report nested parameter mismatches in assignments and returns, though calling the method does not (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3183-3199` · Confidence: high

- Problem: A reference to a legacy or library method is rejected where the equivalent lambda is accepted. The check exempts an unmarked functional interface method, but not an unmarked referenced method.
- Evidence:
  - fact: Compiling the reproducer in JSpecify mode with `OnlyNullMarked=true`: the base revision reports nothing. The head reports `parameter type of referenced method is List<String>, but parameter in functional interface method has type List<@Nullable String>` for `local`, `returned`, and each arm of `conditional`. The lambda in `lambda` is accepted by both.
  - fact: The base revision already reports this for a reference passed directly as an argument to a marked method; the other contexts are new.
  - fact: `GenericsChecks.java:3159-3160` exempts an unmarked functional interface method "as for the arguments of a call to an unmarked method". `NullAway.java:2577` performs the generics check only "for calls to annotated methods".
  - fact: With the parameter relations skipped for an unannotated referenced method, `local`, `returned`, and `conditional` report nothing and `:nullaway:test` passes.
- Reproducer:

  ```java
  @NullMarked class Test {
    interface Sink<E extends @Nullable Object> { void accept(E e); }
    @NullUnmarked static class Legacy { static void take(List<String> l) {} }

    void lambda() { Sink<List<@Nullable String>> s = l -> Legacy.take(l); } // no error
    // current: "parameter type of referenced method is List<String> ..."; expected: no error
    void local() { Sink<List<@Nullable String>> s = Legacy::take; }
    Sink<List<@Nullable String>> returned() { return Legacy::take; }
    void conditional(boolean b) { Sink<List<@Nullable String>> s = b ? Legacy::take : Legacy::take; }
  }
  ```

- Proposed solution: Skip the parameter relations when the referenced method is unannotated, in every target context. Keep the return relation: `List<@Nullable String> l = Legacy.strings();`, where `strings()` returns `List<String>`, is reported at both revisions.
- Retest: `local`, `returned`, and `conditional` report nothing, and neither does the reference passed as an argument to a marked method, or an unmarked method that takes `List<List<String>>` for a `Sink<List<List<@Nullable String>>>`. A reference to a marked method that takes `List<String>` still reports the mismatch.

### F8 major: Commit f922e358 says inference-failure warnings are suppressed for references to unmarked functional interfaces, but a reference passed to a generic method still gets them (change-description)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1880-1882` · Confidence: high

- Problem: With `WarnOnGenericInferenceFailure` on, which `JSpecifyExperimental` turns on by default, the enclosing call's inference is still constrained by the unmarked interface's nested nullness and reports the failure at the call.
- Evidence:
  - fact: Commit f922e358: "Keep type-argument inference for unmarked functional interfaces while suppressing inference-failure diagnostics based on their unspecified nested nullability. Retain diagnostics for marked targets and cover arguments, local assignments, returns, and explicit nullable signatures."
  - fact: Compiled in JSpecify mode with `WarnOnGenericInferenceFailure=true`: the head reports nothing for `a`, and `inference failure: type variable T of U.el is constrained to be @Nullable, but its upper bound requires it to be @NonNull` for `b`, also with `flag ? U::el : U::el` as the argument. The base reports the same failures for the generic call, without `of U.el`.
  - fact: The exemption is computed only in `inferAndCheckMethodReferenceNullability`, which passes `!unannotatedTarget` as `reportFailure`. `GenericsChecks.java:1880-1882` adds the reference's constraints to the enclosing call's solver without that test.
- Reproducer:

  ```java
  // JSpecify mode, -XepOpt:NullAway:WarnOnGenericInferenceFailure=true
  @NullMarked class U {
    @NullUnmarked interface UCon<R> { void accept(R r); }
    static <T> void el(List<T> v) {}
    static void plain(UCon<List<@Nullable String>> f) {}
    static <V> void generic(UCon<List<@Nullable String>> f, V w) {}

    void a() { plain(U::el); }       // no error
    void b() { generic(U::el, ""); } // current: inference failure ... T of U.el; the message says: no error
  }
  ```

- Proposed solution: Limit the statement in the text that lands to references inferred on their own, and name references passed to generic methods as not changed, with the issue that tracks them. Suppressing them needs a decision this change has not made: which of the reference's constraints joint inference keeps, since explicit `@Nullable` annotations of an unmarked interface must still count.
- Retest: Either `generic(U::el, "")` and `generic(flag ? U::el : U::el, "")` report no inference failure for the unmarked `UCon`, or the text that lands with the change says that references passed to generic methods still report it.

### F31 major: Method references passed or assigned to `@NullUnmarked` code are checked against the type arguments that code writes, though the equivalent lambda is accepted (correctness,compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3159-3166` · Confidence: high

- Problem: The exemption asks only whether the functional interface method is unmarked. Where a marked interface appears in the signature of an unmarked method, constructor, or field, the nullness of its type arguments is just as unspecified, and code that compiled cleanly now fails.
- Evidence:
  - fact: Compiled in JSpecify mode with `OnlyNullMarked=true`: the base revision reports nothing. The head reports `referenced method returns List<@Nullable String>, but functional interface method returns List<String>` for `argument`, `constructor`, and `field`, and `parameter type of referenced method is List<String>, but parameter in functional interface method has type List<@Nullable String>` for `parameter`. `lambda` is accepted at both.
  - fact: The head reports the same for a conditional of two such references, for references passed to an unmarked varargs parameter or an unmarked generic method, and for a reference that a lambda returns to an unmarked interface method declared to return `Source<List<String>>`. The base reports none of them.
  - fact: With `WarnOnGenericInferenceFailure=true`, a reference to `static <T> void el(List<T> v)` passed to `Legacy.sink`, or assigned to a field of that type, also gets a new `inference failure: type variable T is constrained to be @Nullable ...` at the head.
  - fact: `NullAway.java:608-611` returns before the generics check for an assignment to an unannotated symbol, and `NullAway.java:2577` does the check only "for calls to annotated methods". The check at the reference's own visit is not behind either guard.
- Reproducer:

  ```java
  @NullMarked class Test {
    interface Source<X extends @Nullable Object> { X get(); }
    interface Sink<X extends @Nullable Object> { void accept(X x); }
    @NullUnmarked static class Legacy {
      static Source<List<String>> field;
      Legacy(Source<List<String>> s) {}
      static void take(Source<List<String>> s) {}
      static void sink(Sink<List<@Nullable String>> s) {}
    }
    static List<@Nullable String> nulls() { return new ArrayList<>(); }
    static void takeStrings(List<String> l) {}

    void lambda() { Legacy.take(() -> nulls()); } // no error
    // current: "referenced method returns List<@Nullable String>, but functional
    //          interface method returns List<String>"; expected: no error
    void argument() { Legacy.take(Test::nulls); }
    void constructor() { new Legacy(Test::nulls); }
    void field() { Legacy.field = Test::nulls; }
    // current: "parameter type of referenced method is List<String> ..."; expected: no error
    void parameter() { Legacy.sink(Test::takeStrings); }
  }
  ```

- Proposed solution: F39 carries the fix: the target's type arguments are unspecified where an unmarked method, constructor, field, or interface method writes `Source<List<String>>`, and then neither the compatibility check nor an inference-failure report applies. If F39 is deferred, take the check of references whose target an unmarked declaration supplies out of this change.
- Retest: `argument`, `constructor`, `field`, and `parameter` report nothing, and neither do `Legacy.take(b ? Test::nulls : Test::nulls)` and `() -> Test::nulls` for an unmarked interface whose method returns `Source<List<String>>`. With `WarnOnGenericInferenceFailure=true`, a reference to `static <T> void el(List<T> v)` passed to `Legacy.sink` reports no inference failure. The same references passed to a marked method are still reported.

### F32 major: `stream.map(Box::values)` gets a false mismatch where `values()` returns `List<@Nullable T>`, though `stream.map(b -> b.values())` is accepted (compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3245-3250` · Confidence: high

- Problem: The reference is checked against javac's instantiation of the call's type variable. That instantiation has lost the nested `@Nullable`, so the reference is compared with a less precise copy of its own return type. Idiomatic stream and `Optional` code that compiled cleanly now fails.
- Evidence:
  - fact: Compiled in JSpecify mode with `OnlyNullMarked=true`: the base revision reports nothing. The head reports `referenced method returns List<@Nullable String>, but functional interface method returns List<String>` for `stream`, and the same with `@Nullable List<String>` for `optional`. `lambda` is accepted at both.
  - fact: The head also reports `o.map(f ? Box::values : Box::values)` and `List<List<@Nullable String>> r = l.stream().map(Box::values).collect(Collectors.toList())`. It accepts `o.<List<@Nullable String>>map(Box::values)` and `Optional<List<@Nullable String>> r = o.map(Box::values)`, where the instantiation is written or comes from an assignment.
  - fact: The errors are new for unmarked generic methods such as `Stream.map`, and also for marked ones that take another argument or have a receiver: `Optional.map`, which NullAway models as marked, and `map(l, Box::values)` for `static <T extends @Nullable Object, R extends @Nullable Object> List<R> map(List<T> l, Function<? super T, ? extends R> f)`. The base already reports `run(b::values)` for `static <U extends @Nullable Object> U run(Source<U> s)`.
  - fact: `getMethodReferenceType` returns the type that call inference stored, which is javac's type updated only with the nullness of the type variables themselves (`GenericsChecks.java:1552-1563`), or, without one, `ASTHelpers.getType(tree)` (`GenericsChecks.java:3247-3250`). `inferAndCheckMethodReferenceNullability` treats both as a known target.
  - fact: A receiver whose type was inferred has the same loss. With `interface Items<T extends @Nullable Object> { <R extends @Nullable Object> Items<R> map(Source<? extends R> f); void forEach(Sink<? super T> c); }`, where `Source` and `Sink` are marked, the base accepts `items.map(() -> b.values()).forEach(Test::take)`. The head reports `parameter type of referenced method is List<@Nullable String>, but parameter in functional interface method has type List<String>`.
- Reproducer:

  ```java
  @NullMarked class Test {
    static class Box<T> { List<@Nullable T> values() { return new ArrayList<>(); } }
    static void take(List<@Nullable String> l) {}

    void lambda(List<Box<String>> l) { l.stream().map(b -> b.values()).forEach(Test::take); }
    // current: "referenced method returns List<@Nullable String>, but functional
    //          interface method returns List<String>"; expected: no error
    void stream(List<Box<String>> l) { l.stream().map(Box::values).forEach(Test::take); }
    void optional(Optional<Box<String>> o) { o.map(Box::values); }
  }
  ```

- Proposed solution: F39 carries the fix: a type argument that stands for a type variable instantiated by javac has unspecified nested nullness, and `inferAndCheckMethodReferenceNullability` does not compare it. Parts of the target that marked code writes are still compared. If F39 is deferred, take the check of references whose target is known only from javac's instantiation of a type variable, of the call or of its receiver, out of this change.
- Retest: `stream` and `optional` report nothing, and neither do `o.map(f ? Box::values : Box::values)`, `run(b::values)` with a marked `run`, and `items.map(() -> b.values()).forEach(Test::take)` from the evidence. `o.<List<String>>map(Box::values)` is still reported as a mismatch.

### F33 major: A switch expression passed to a generic method gets a false mismatch where the same value passed directly is accepted (compatibility,correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3101-3104` · Confidence: high

- Problem: The formal parameter type stored as the switch's target is javac's instantiation of the method's type variable, which has lost a nested `@Nullable` that came from a receiver such as `Box<String>`. The new check then compares the results with it.
- Evidence:
  - fact: Compiled in JSpecify mode with `OnlyNullMarked=true`: the base revision reports nothing for `call` and `library`. The head reports `Switch expression must have type List<String> but the sub-expression has type List<@Nullable String>` for each, also with a `yield` or with parentheses around the switch. `plain` is accepted at both.
  - fact: A conditional in the same position, `id(f ? b.values() : b.values())` or `Optional.of(f ? b.values() : b.values())`, gets the same false error at both revisions.
  - fact: The switch passed to a diamond constructor, `new Holder<>(switch (k) { default -> b.values(); })`, is a new error too, but there the plain value is also reported at both revisions.
  - fact: For a plain argument, `NestedTypeVarSubstitutionRepairVisitor.repairMethodTypeInternal` restores the lost annotations from the type of the argument. For a switch or conditional, `getTreeType` answers with a type taken from javac when no target is available (`GenericsChecks.java:2818`), so nothing is restored.
  - fact: `library` takes the same path: NullAway models `java.util.Optional` as marked (`LibraryModelsHandler.java:1329-1335`), so the call is checked like a call to a marked method.
- Reproducer:

  ```java
  @NullMarked class Test {
    static class Box<T> { List<@Nullable T> values() { return new ArrayList<>(); } }
    static <U extends @Nullable Object> U id(U u) { return u; }

    void plain(Box<String> b) { id(b.values()); } // no error
    // current: "Switch expression must have type List<String> but the sub-expression has
    //          type List<@Nullable String>"; expected: no error
    void call(Box<String> b, int k) { id(switch (k) { default -> b.values(); }); }
    void library(Box<String> b, int k) { Optional.of(switch (k) { default -> b.values(); }); }
  }
  ```

- Proposed solution: F39 carries the fix: the nested nullness of a formal parameter type that stands for a type variable of the call is unspecified unless an argument's type has restored it, as `NestedTypeVarSubstitutionRepairVisitor` does from a plain argument, and the results are not compared with it otherwise. If F39 is deferred, take the check of a switch passed to a generic method without written type arguments out of this change.
- Retest: `call` and `library` report nothing, and neither do the form with `yield`, `id(f ? b.values() : b.values())`, and `id(id(switch (k) { default -> b.values(); }))`. `Test.<List<@Nullable String>>id(switch (k) { default -> strings(); })`, where `strings()` returns `List<String>`, is still reported.

### F39 major: Whether a target's type arguments have a specified nullness is decided at 14 places from different facts, and ten of them get it wrong (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2862-2863` (outside the diff) · Confidence: high

- Problem: Each place tests one of: the called method, the assigned symbol, the functional interface method, or nothing. None asks which declaration wrote the type argument, or whether javac's instantiation kept its annotations, so fixing one check leaves the next one wrong.
- Evidence:
  - fact: No unmarked declaration considered: a conditional or switch result, a lambda or method reference argument, and a reference or explicitly typed lambda in a field assignment are compared with `List<String>` that an unmarked method or field writes.
  - fact: Instantiation taken as known: `stream.map(Box::values)`, `id(switch (k) { default -> b.values(); })`, and `run(() -> flag ? box.values() : box.values())`, where `values()` returns `List<@Nullable T>`, are compared with a `List<String>` that has lost the `@Nullable`.
  - fact: The target types travel as a bare `Type`: `TargetTypeAndAssignmentKind` holds a type and `assignedToLocal`, and `inferredPolyExpressionTypes` maps a tree to a `Type`. Neither can say that the nested nullness is unknown.
  - fact: New at the head: the wrong checks of switch results, of results returned from a lambda, of references passed or assigned to unmarked code, and of `stream.map(Box::values)`. Already wrong at the base: explicitly typed lambdas passed to unmarked code, lambdas and references that return null outside a direct method argument, implicitly typed lambda parameters, and a reference that is the only argument of a marked generic method.
- Proposed solution: Let the recovered target carry, beside its type, whether the nullness of its type arguments is specified: extend `TargetTypeAndAssignmentKind`, and store that state with the type in `inferredPolyExpressionTypes`. Set it once, where the target is recovered or an inferred type is stored. It is unspecified for a type argument that an unmarked method, constructor, field, or interface method writes, and for one that stands for a type variable instantiated by javac, in the call itself or in a receiver whose type was inferred, unless an argument's type restored its annotations. It is specified where marked code writes it, also where it reaches an unmarked declaration through a type variable, as in `Supplier<List<String>>`. The checks of conditional and switch results, lambda results, and method references then compare, and report an inference failure, only where it is specified.
  
  Two of the sites this change has to settle need more than the target's state. `GenericsChecks.java:3159-3199` also compares the parameter types of the referenced method, whose own declaration may be unmarked (F7). `GenericsChecks.java:1880-1882` needs a decision on which constraints of a reference joint inference keeps, or a narrower commit message (F8).
  
  Sites wrong at the head that this change should settle: `GenericsChecks.java:1550-1566`, `GenericsChecks.java:1880-1882`, `GenericsChecks.java:2762-2783`, `GenericsChecks.java:2920-2929`, `GenericsChecks.java:3101-3104`, `GenericsChecks.java:3159-3199`, `GenericsChecks.java:3245-3250`. Sites in older code that can follow separately: `GenericsChecks.java:1067-1084` (F38, where a value's type and not only a target has to carry the state), `GenericsChecks.java:3378-3386` (F36), `GenericsChecks.java:4940-4945` (F37). Sites that are right for the declaration they test: `NullAway.java:608-611`, `NullAway.java:1438`, `NullAway.java:2577`, `GenericsChecks.java:3353-3357`.
  
  If that is too large for this change, leave conditional and switch results, lambda results, and method references unchecked where an unmarked declaration supplies the target or the target's nested annotations come only from javac's instantiation of a type variable, and no longer announce the errors for `Supplier` that this drops.
- Retest: With one unmarked method that takes `Source<List<String>>`, none of `Test::nulls`, `() -> b ? nulls() : nulls()`, and `b ? Test::nulls : Test::nulls` is reported as its argument; each is still reported as the argument of a marked method that takes `Source<List<String>>`. `stream.map(Box::values)`, `id(switch (k) { default -> b.values(); })`, and `optional.map(v -> flag ? v : other)` with `List<@Nullable String>` values report nothing. A switch whose result is `List<@Nullable String>` is still reported as the argument of a marked method that takes `List<String>`.

## Class C3: The target of an expression is computed in several places that disagree

Root cause: Several methods each map an expression's parent to its target, or read a cached type in place of that target, and handle different cases; F40 carries the fix (F3, F4, F5, F6, F9, F34, F40).

### F3 major: A value returned from a lambda is compared with the uninstantiated return type, so a conditional with inferred arms gets a new false error and a real mismatch returned directly gets none (correctness,least-surprise)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2920-2929` · Confidence: high

- Problem: The change recovers the instantiated return type for the conditional or switch but not for the comparison that follows. The false error appears where the interface's return type nests its own type variable, such as `List<E>`, and the target instantiates it with a `@Nullable` type argument.
- Evidence:
  - fact: Compiled in JSpecify mode with `OnlyNullMarked=true`: the base reports nothing for `conditional` and `block`; the head reports `incompatible types: List<@Nullable String> cannot be converted to List<E>` for each.
  - fact: For `mismatch`, the head reports nothing, while `() -> flag ? n : n` with the same target is reported twice as `Conditional expression must have type List<String> ...`. The base reports neither.
  - fact: `checkTypeParameterNullnessForFunctionReturnType` runs `subtypeParameterNullability(formalReturnType, returnExpressionType, state)` (`GenericsChecks.java:2581-2582`), where `formalReturnType` is `methodSymbol.getReturnType()`, the declared `List<E>` or `E`.
  - fact: A switch with inferred results, `() -> switch (k) { default -> new ArrayList<>(); }`, and a method reference, `() -> Test::nulls` for an interface that returns `Supplier<List<E>>`, get the same false error at both revisions.
  - fact: Comparing with the instantiated type alone adds a false error for `Source<List<@Nullable String>> s = () -> new ArrayList<>();`, because the diamond has by then been inferred without that target. With the target also passed to that inference, and with targets of unknown nested nullness left out, all cases here give the expected result and `:nullaway:test` passes.
- Reproducer:

  ```java
  @NullMarked class Test {
    interface Factory<E extends @Nullable Object> { List<E> make(); }
    interface Source<E extends @Nullable Object> { E get(); }

    // current: "List<@Nullable String> cannot be converted to List<E>"; expected: no error
    Factory<@Nullable String> conditional(boolean b) {
      return () -> b ? new ArrayList<>() : new ArrayList<>();
    }
    Factory<@Nullable String> block(boolean b) {
      return () -> { return b ? List.of() : List.of(); };
    }
    void mismatch(List<@Nullable String> n) {
      Source<List<String>> s = () -> n; // current: no error; expected: reported, as () -> flag ? n : n is
    }
  }
  ```

- Proposed solution: F40 carries the fix: `checkTypeParameterNullnessForFunctionReturnType` takes the return type that `getTargetTypeFromParentContext` computes. For a lambda it has to use that one type for every returned expression, both as the type to compare with and as the target from which a returned generic call or diamond is inferred: either half alone turns `() -> new ArrayList<>()` into a false error. Where the nested nullness of that type is unspecified (F39), the comparison is skipped, or `run(() -> box.values())` from F2 becomes one. If F40 is deferred, take the check of conditionals returned from a lambda out of this change.
- Retest: `conditional` and `block` report nothing, and neither do `() -> nulls()` and `() -> b ? nulls() : nulls()` for `Factory<@Nullable String>`, where `nulls()` returns `List<@Nullable String>`, or `Source<List<@Nullable String>> s = () -> new ArrayList<>()`. `Factory<String> f = () -> b ? nulls() : nulls()` still reports a mismatch. `mismatch` is reported, or the Javadoc of `checkTypeParameterNullnessForFunctionReturnType` says that a value returned directly is not checked against the instantiated type.

### F4 major: A parenthesized generic call or diamond as a switch result is inferred without the switch's target and gets a false mismatch (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2774-2783` · Confidence: high

- Problem: The same result without parentheses, and the same parenthesized call as a conditional arm, are accepted.
- Evidence:
  - fact: Compiling the reproducer in JSpecify mode with `OnlyNullMarked=true`: the head reports `Switch expression must have type List<@Nullable String> but the sub-expression has type ArrayList<String>` for `arrow` and the same with `List<String>` for `yielded`. The base revision reports nothing. `noParens` and `conditional` report nothing on either revision.
  - fact: `getTypeForRhsOfAssignment` passes the target to inference only if `isCallNeedingInference(rhsTree)`, which is false for a `ParenthesizedTree`. It falls back to `getTreeType`, which strips the parentheses and asks `getDirectCallContextForInference` for the target.
  - fact: `getDirectCallContextForInference` handles a `ConditionalExpressionTree` parent (`GenericsChecks.java:4084`) but no `CaseTree` or `YieldTree` parent, so it returns no assignment context and inference picks `ArrayList<String>`.
  - fact: With `getDirectCallContextForInference` asking `getTargetTypeFromParentContext` for a call below a `CaseTree`, `YieldTree`, conditional, or lambda, the reproducer reports nothing, `switch (k) { default -> (nonNullStrings()); }` is still reported, and `:nullaway:test` passes.
- Reproducer:

  ```java
  @NullMarked class Test {
    // current: "Switch expression must have type List<@Nullable String> ..."; expected: no error
    List<@Nullable String> arrow(int k) {
      return switch (k) { default -> (new ArrayList<>()); };
    }
    List<@Nullable String> yielded(int k) {
      return switch (k) { default -> { yield ((Collections.emptyList())); } };
    }
    List<@Nullable String> noParens(int k) { return switch (k) { default -> new ArrayList<>(); }; }
    List<@Nullable String> conditional(boolean b) { return b ? (new ArrayList<>()) : List.of(); }
  }
  ```

- Proposed solution: F40 carries the fix: the lookup of a call's target has to handle an arrow body and a `yield` value as it handles a conditional arm. If F40 is deferred, leave a parenthesized generic call or diamond that is a switch result unchecked in this change.
- Retest: `arrow` and `yielded` report nothing, also when the switch is an argument to a method that takes `List<@Nullable String>` or initializes a local of that type. `switch (k) { default -> (nonNullStrings()); }`, where `nonNullStrings()` returns `List<String>`, still reports the mismatch.

### F5 major: A switch expression used as the condition of `?:` is checked against the target type of the whole conditional (architecture,comments,correctness,intent-scope)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2991-2992` · Confidence: high

- Problem: The condition's value is never the value of the conditional. A boxed `Boolean` switch in that position gets a false error where the target is a generic supertype of `Boolean`, such as `Comparable<@Nullable String>`.
- Evidence:
  - fact: Compiled in JSpecify mode with `OnlyNullMarked=true`: the base reports nothing for `pick`; the head reports `Switch expression must have type Comparable<@Nullable String> but the sub-expression has type Boolean`. As the condition of a conditional passed as an argument, the switch is reported as well.
  - fact: A conditional as the condition, `(b ? c : c) ? r : r`, gets the same false error at both revisions.
  - fact: `GenericsChecks.java:2991` climbs from any child of a `ConditionalExpressionTree`, while the switch branch at 2993-2996 accepts only case bodies and yield values.
  - fact: The Javadoc at `GenericsChecks.java:2974` promises an expression `whose result contains {@code tree}`; the one at 2875 lists `the arms and condition of a conditional expression`.
  - fact: Commit f8d03c6 fixed the same leak for labels and guards, and `GenericsTests.boxedConditionalGuardsDoNotInheritSwitchResultTargets` tests it for guards.
  - fact: With the climb stopped at the condition, all the cases above report nothing and `:nullaway:test` passes.
- Reproducer:

  ```java
  @NullMarked class Test {
    Comparable<@Nullable String> pick(int k, Boolean flag, Comparable<@Nullable String> r) {
      // current: Switch expression must have type Comparable<@Nullable String>
      //          but the sub-expression has type Boolean
      // expected: no diagnostic
      return (switch (k) { default -> flag; }) ? r : r;
    }
  }
  ```

- Proposed solution: Climb out of a conditional only from its true or false expression, with parentheses stripped, so that a condition has no target. In the Javadoc of `getTargetTypeFromParentContext`, move the condition to the positions that do not inherit the target.
- Retest: `pick` reports nothing, and neither does a boxed `Boolean` conditional as the condition, or either form as the condition of a conditional that is a switch result or a method argument. Mismatched arms are still reported. The two Javadocs agree that a condition does not inherit the target.

### F6 major: A compatible method reference is reported as a nested nullability mismatch when another argument, or an anonymous diamond's target, supplies the type variable's nested `@Nullable` (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3085-3098` · Confidence: high

- Problem: Valid code that compiled without warnings gets an error, and a reference with the wrong type is no longer reported. Inference stores a type for the reference that has lost the `@Nullable`, and the check now reads that type instead of the call's final formal parameter type.
- Evidence:
  - fact: Compiled in JSpecify mode with `OnlyNullMarked=true`: the base reports nothing for `anonymous`. The head reports `referenced method returns List<@Nullable String>, but functional interface method returns List<String>, which has mismatched type parameter nullability`. `explicit` reports nothing at either revision, and neither does a named class, `new C<>(J::values)`.
  - fact: The opposite case is lost: `new Task<>(J::nonNullValues) {}`, where the method returns `List<String>`, is reported at the base and not at the head, while `new Task<String>(J::nonNullValues) {}` is reported at both.
  - fact: `GenericsChecks.java:5305` keeps an existing entry: `if (targetType.isRaw() || inferredPolyExpressionTypes.containsKey(polyExpressionTree)) {`. Constructor inference stores one for each reference argument first, at `GenericsChecks.java:1563`.
  - fact: With a lambda in place of the reference, both revisions report a false mismatch: `Source<List<String>> cannot be converted to Source<List<@Nullable String>>` for the anonymous class, and `Sink<List<String>> cannot be converted to Sink<List<@Nullable String>>` for `con(b.values(), l -> {})`.
  - fact: With the stored entry removed before `maybeStorePolyExpressionTypeFromTarget` at `GenericsChecks.java:3091`, for every call, the false errors above disappear, the lost ones return, and `:nullaway:test` passes. Doing so only for anonymous classes leaves `con` and `con0` wrong. The report on a lambda in place of the reference remains.
  - fact: The same happens for a marked generic method that also takes a value. With `static <U extends @Nullable Object> void con(U a, Sink<U> s)` and a `Box<String> b` whose `values()` returns `List<@Nullable String>`, the base accepts `con(b.values(), J::takeNullable)`, where `takeNullable` takes `List<@Nullable String>`. The head reports `parameter type of referenced method is List<@Nullable String>, but parameter in functional interface method has type List<String>`. `con(b.values(), f ? J::takeNullable : J::takeNullable)` is accepted at the head. With `con0(U a, Source<U> s)`, `con0(b.values(), J::values)` gets a new false return mismatch.
  - fact: The lost report too: `con(b.values(), J::takeStrings)`, where `takeStrings` takes `List<String>`, is reported at the base and not at the head.
- Reproducer:

  ```java
  @NullMarked class J {
    interface Source<X extends @Nullable Object> { X get(); }
    static abstract class Task<P> { Task(Source<List<@Nullable P>> source) {} }
    static List<@Nullable String> values() { return List.of(); }

    // current: referenced method returns List<@Nullable String>, but functional
    //          interface method returns List<String>
    // expected: no diagnostic
    Task<String> anonymous() { return new Task<>(J::values) {}; }

    // no diagnostic, current and expected
    Task<String> explicit() { return new Task<String>(J::values) {}; }

    interface Sink<X extends @Nullable Object> { void accept(X x); }
    static class Box<T> { List<@Nullable T> values() { return new ArrayList<>(); } }
    static <U extends @Nullable Object> void con(U a, Sink<U> s) {}
    static void takeNullable(List<@Nullable String> l) {}
    static void takeStrings(List<String> l) {}

    // current: parameter type of referenced method is List<@Nullable String>, but ... List<String>
    // expected: no diagnostic
    void generic(Box<String> b) { con(b.values(), J::takeNullable); }
    // current: no diagnostic; expected: a mismatch, as before the change
    void lost(Box<String> b) { con(b.values(), J::takeStrings); }
  }
  ```

- Proposed solution: `compareGenericTypeParameterNullabilityForCall` has the call's final formal parameter type, so that type should decide the reference's target for every call, not the entry that inference left in `inferredPolyExpressionTypes`. Replace the entry here, not only for anonymous classes.
- Retest: `new Task<>(J::values) {}` with target `Task<String>` reports nothing, and neither does `static <Q> Task<Q> gen(Holder<Q> h) { return new Task<>(h::values) {}; }`, where `Holder<Q>.values()` returns `List<@Nullable Q>`. `new Task<>(J::nonNullValues) {}`, where `nonNullValues()` returns `List<String>`, is reported, as with `new Task<String>(...) {}`. `generic` reports nothing, and neither does `con0(b.values(), J::values)` for `static <U extends @Nullable Object> void con0(U a, Source<U> s)`. `lost` is reported.

### F9 major, pre-existing: Lambdas as conditional or switch results still lose the target's nested `@Nullable` that method references now keep (correctness,intent-scope)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:803-809` · Confidence: high

- Problem: Where the target's type arguments come from a receiver or from generic inference, compatible lambdas are rejected with the false mismatch that this change fixes for references, and a conditional that mixes the two still fails. An unsafe dereference inside such a lambda is missed.
- Evidence:
  - fact: Compiled in JSpecify mode with `OnlyNullMarked=true`: the head accepts `reference` and `direct`, and reports `Conditional expression must have type Fn<List<@Nullable String>> but the sub-expression has type Fn<List<String>>` on both arms of `lambda` and the `Switch expression` form for `switched`. The base rejects both too, with one `incompatible types` error each, as it rejects `reference`.
  - fact: The same happens after generic inference: with `static <Q extends @Nullable Object> void two(Supplier<Q> f, List<Q> l)`, `two(switch (k) { default -> () -> null; }, nulls())` is reported and `two(() -> null, nulls())` is not.
  - fact: In a class with `T extends String`, with `interface Box<X extends @Nullable Object> { X get(); }`, `interface Use<X extends @Nullable Object> { void accept(X x); }`, and a return type `Use<Box<@Nullable T>>`, `return v -> v.get().length();` is reported as a dereference at the head; `return flag ? v -> v.get().length() : v -> {};` and the switch form are not.
  - fact: `GenericsChecks.java:805-807` recovers the target for a `MemberReferenceTree` with `getMethodReferenceType`, but uses `getPolyExpressionType` for a lambda, which falls back to javac's type when nothing is cached.
- Reproducer:

  ```java
  @NullMarked class Test<T> {
    interface Fn<E extends @Nullable Object> { E get(); }
    static List<@Nullable String> nulls() { return new ArrayList<>(); }
    void set(Fn<List<@Nullable T>> f) {}

    static void reference(Test<String> t, boolean b) { t.set(b ? Test::nulls : Test::nulls); } // no error
    static void direct(Test<String> t) { t.set(() -> nulls()); }                               // no error
    // current: "... must have type Fn<List<@Nullable String>> but the sub-expression has type
    // Fn<List<String>>"; expected: no error
    static void lambda(Test<String> t, boolean b) { t.set(b ? () -> nulls() : () -> nulls()); }
    static void switched(Test<String> t, int k) { t.set(switch (k) { default -> () -> nulls(); }); }
  }
  ```

- Proposed solution: F40 carries the fix: `getTreeType` recovers a lambda's target as it does a method reference's. That type has to be stored before the result is compared and before the lambda is visited, or the dereference stays unreported. If F40 is deferred, this finding is deferred with it.
- Retest: `lambda` and `switched` report nothing, and neither do `t.set(switch (k) { default -> b ? Test::nulls : () -> nulls(); })`, `t.set(b ? () -> b ? nulls() : nulls() : () -> nulls())`, and the call of `two` with a switch from the evidence. The dereference in `flag ? v -> v.get().length() : v -> {}` is reported.
- Disposition: extend_scope
- Follow-up: not filed

### F34 major: A generic call or diamond that is a switch result gets a false mismatch when an outer generic call is inferred together with it (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2774-2783` · Confidence: high

- Problem: This happens whether the generic call encloses the switch, as in `one(switch ...)`, or is the switch's own result, as in `id(one(""))`. The inner call keeps the solution of the outer inference, which did not see the nested `@Nullable` of the switch's target.
- Evidence:
  - fact: Compiled in JSpecify mode with `OnlyNullMarked=true`: the base revision reports nothing for `outer` and `inner`. The head reports `Switch expression must have type List<@Nullable String> but the sub-expression has type List<String>` for each. `new ArrayList<>()` in place of `one("")` gives the same with `ArrayList<String>`.
  - fact: `plain` is accepted at both revisions. A conditional in place of the switch, `one(b ? one("") : one(""))`, is reported at both.
  - fact: For `inner`, a direct return has the same limitation already: `return id(new ArrayList<>());` is reported at both revisions.
  - fact: `inferCallType` infers with the target it is given only if no result is cached: `if (result == null) { // have not yet attempted inference for this call` (`GenericsChecks.java:1433`). The enclosing run caches its result for every call in `allCalls` (`GenericsChecks.java:1526-1530`).
  - fact: With the target lookup for calls extended to arrow bodies and `yield` values, which corrects the reproducer of F4, `outer` and `inner` are still reported.
- Reproducer:

  ```java
  @NullMarked class Test {
    static <Z extends @Nullable Object> Z id(Z z) { return z; }
    static <Z extends @Nullable Object> List<Z> one(Z z) { return new ArrayList<>(); }

    List<List<@Nullable String>> plain() { return one(one("")); } // no error
    // current: "Switch expression must have type List<@Nullable String> but the
    //          sub-expression has type List<String>"; expected: no error
    List<List<@Nullable String>> outer(int k) { return one(switch (k) { default -> one(""); }); }
    List<@Nullable String> inner(int k) { return switch (k) { default -> id(one("")); }; }
  }
  ```

- Proposed solution: The check has to compare a result with a type inferred from the switch's target, nested type arguments included. Where the cached joint solution does not carry the nested nullness of that target, either infer the result again from the target or skip the comparison of its inferred type arguments. Finding the target in one place (F40) does not change these cases, because the cached solution is returned before the target is read.
- Retest: `outer` and `inner` report nothing, also with `new ArrayList<>()` as the innermost expression and with the outer call passed to a method that takes `List<List<@Nullable String>>`. `List<List<@Nullable String>> l = one(switch (k) { default -> strings(); });`, where `strings()` returns `List<String>`, is still reported.

### F40 major: The target type of an expression is computed at 12 places that handle different parents, and eight of them give a wrong or incomplete target (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2886-2893` · Confidence: high

- Problem: The same expression gets a different target depending on whether a check, a generic call, a returned value, or a lambda asks for it. A parent handled in one place is missing in another, which gives false mismatches in compatible code.
- Evidence:
  - fact: `getTargetTypeFromParentContext` climbs through conditionals, `yield`, arrow bodies, and lambda returns. `getDirectCallContextForInference` handles a conditional parent (`GenericsChecks.java:4084`) but no `CaseTree`, `YieldTree`, or lambda parent, and has its own copies of the return, method argument, and constructor argument cases.
  - fact: `checkTypeParameterNullnessForFunctionReturnType` recovers the instantiated target for a returned lambda (`GenericsChecks.java:2548`) but infers and compares other values with the declared `formalReturnType` (`GenericsChecks.java:2565-2582`).
  - fact: Inputs that get a false error at these places at the head: `switch (k) { default -> (new ArrayList<>()); }`, `() -> b ? new ArrayList<>() : new ArrayList<>()` for an interface that returns `List<E>`, `t.set(b ? () -> nulls() : () -> nulls())`, `one(switch (k) { default -> one(""); })`, and `var x = f ? b.values() : b.values()` where `x` is used.
  - inference: `addPolyNullResultConstraintsFromDirectAssignmentContext` lists the same parents and also leaves out switch results. No failing input was found, since the built-in PolyNull models link only the top-level nullness of a result.
  - fact: The base revision already reports false errors for `var x = f ? b.values() : b.values()`, for lambdas as conditional arms, and for a conditional used as a condition. The false errors for switch results and for conditionals returned from a lambda are new at the head.
  - fact: With `getDirectCallContextForInference` asking `getTargetTypeFromParentContext` for a call below a conditional, arrow body, `yield`, or lambda, the first of these inputs is accepted and `:nullaway:test` passes. `one(switch (k) { default -> one(""); })` is still reported, and `() -> new ArrayList<>()` for an interface that returns `List<E>` becomes a false error until `checkTypeParameterNullnessForFunctionReturnType` compares with the instantiated type as well.
- Proposed solution: Make `getTargetTypeFromParentContext` the only place that maps an expression's parent to its target, for calls, lambdas, and references as well as for conditionals and switches. `getDirectCallContextForInference`, `checkTypeParameterNullnessForFunctionReturnType`, `addPolyNullResultConstraintsFromDirectAssignmentContext`, and `getTreeType` for a lambda should ask it instead of repeating the parent cases. For a lambda's results, the inference of a returned call and the comparison of its type have to switch together (F3). The lookup has to stop at a condition (F5), and say when a target exists but is not known yet. A target whose nested nullness is unspecified (F39) serves inference but is not compared.
  
  Three sites need more than the lookup. At `GenericsChecks.java:3091-3108` the type that inference stored must not hide the call's final formal parameter type (F6). At `GenericsChecks.java:2774-2783` a cached joint inference result must not hide the target (F34). At `GenericsChecks.java:2818` there is no target, and the type should come from the results; that case is older than this change and can follow separately (F35).
  
  The other sites that are wrong or incomplete today: `GenericsChecks.java:803-808`, `GenericsChecks.java:2565-2582`, `GenericsChecks.java:2980-3009`, `GenericsChecks.java:4014-4125`, `GenericsChecks.java:4306-4311`. Sites that are right: `GenericsChecks.java:1106-1150`, `GenericsChecks.java:1818-1893`, `GenericsChecks.java:2886-2965`, `GenericsChecks.java:3018-3030`.
- Retest: For the target `List<@Nullable String>`, `new ArrayList<>()` is accepted as a direct value, in parentheses, as a conditional arm, as an arrow body with and without parentheses, as a `yield` value, and as the result of a lambda, directly or as a conditional arm, for an interface that returns `List<E>` with `E` as `@Nullable String`. `one(switch (k) { default -> new ArrayList<>(); })` with target `List<List<@Nullable String>>` is accepted too. A value of type `List<String>` is reported in each of these positions; as the direct result of a lambda it may stay unreported if the Javadoc of `checkTypeParameterNullnessForFunctionReturnType` says so, as F3 allows.

## Class C2: Text that lands with the squash commit

Root cause: The commit messages describe the steps of the work; no single text describes the whole change and its new errors (F15, F16).

### F15 minor: The commit messages do not say that a method reference assigned to a variable or field, or returned, is now rejected for nested nullability, and one says that switch results were rejected before (change-description)

no line · Confidence: high

- Problem: In JSpecify mode, code that compiled without NullAway errors fails on upgrade, and the text gives neither the condition nor the error.
- Evidence:
  - fact: With `interface Sup<R extends @Nullable Object> { R get(); }` and `static List<@Nullable String> nv()`, the base reports nothing for `Sup<List<String>> s = M::nv;`, a field initializer, an assignment to the field, or `return M::nv;`. The head reports each with `referenced method returns List<@Nullable String>, but functional interface method returns List<String>, which has mismatched type parameter nullability`.
  - fact: Commit e8cf3687: "Apply the same checks to assignments, arguments, and returns while preserving joint inference results."
  - fact: Commit c3e0bb09: "Check each result against that target so incompatible ordinary values remain rejected." The base accepts `List<String> r = switch (k) { default -> n; };` for a `List<@Nullable String> n`, also as a return value and as an argument; the head rejects all three. Commit b15066de: "JSpecify mode now checks each switch-expression result against the switch's target type".
  - fact: Commit 1fe3335a on the target branch opens with "**Breaking changes.** Projects in JSpecify mode that read a `@Nullable` array element after a null test get new errors", so breaks lead the text in this repository's recent history.
- Reproducer:

  ```java
  interface Sup<R extends @Nullable Object> { R get(); }
  static List<@Nullable String> nv() { return new ArrayList<>(); }

  Sup<List<String>> field = M::nv;               // base: no error, head: error
  Sup<List<String>> returned() { return M::nv; } // base: no error, head: error
  ```

- Proposed solution: Put the new errors first, one line each with the condition and the text: method references in assignments, initializers, and returns (`referenced method returns ...` and `parameter type of referenced method is ...`); switch results (`Switch expression must have type ... but the sub-expression has type ...`); and conditional or switch expressions returned from a lambda. Replace "remain rejected" with "are now rejected".
- Retest: The text that lands with the change opens with the new errors, including the one for a method reference in an assignment, an initializer, and a return, and nowhere says that incompatible switch results were rejected before.

## Findings without a class

### F10 minor: An inference failure of one type variable hides an independent mismatch on a parameter typed by another (correctness,comments)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:1102-1105` · Confidence: high

- Problem: With `WarnOnGenericInferenceFailure` on, the user sees the second error only after fixing the first.
- Evidence:
  - fact: With `-XepOpt:NullAway:WarnOnGenericInferenceFailure=true`, the head reports for `both` only `inference failure: type variable U is constrained to be @Nullable, but its upper bound requires it to be @NonNull`. The base revision reports `parameter a of referenced method is @NonNull, but parameter in functional interface method ... is @Nullable`.
  - fact: `swapped` behaves the same. With `List<String>` as the first type argument, so that `U` is inferred, the head reports the mismatch on `a`.
  - fact: The condition tests only that the parameter's type is some type variable of the method. The Javadoc gives as the reason that "that check would repeat the failure" (`NullAway.java:945-947`, repeated at 1564-1566).
  - fact: With the failed variable kept in the cached failure and only parameters of that variable skipped, here and in the nested check, the reproducer reports both errors and `:nullaway:test` passes, including the tests for duplicate reports.
- Reproducer:

  ```java
  // with -XepOpt:NullAway:WarnOnGenericInferenceFailure=true
  @NullMarked class Test {
    interface Two<X extends @Nullable Object, Y extends @Nullable Object> { void apply(X x, Y y); }
    static <A extends @Nullable Object, U> void both(List<U> b, @NonNull A a) {}
    static <T, U> void swapped(List<U> b, T a) {}
    // current:  only the inference failure of U
    // expected: also "parameter a of referenced method is @NonNull"
    void test() { Two<List<@Nullable String>, @Nullable String> t = Test::both; }
    void testSwapped() { Two<List<@Nullable String>, @Nullable String> t = Test::swapped; }
  }
  ```

- Proposed solution: Skip the parameter only when its own type variable is the one that failed and the parameter has no explicit `@NonNull`. `UnsatisfiableConstraintsException.getTypeVariable()` gives the variable; the cached `InferenceFailure` has to keep it. `containsMethodTypeVariable` in `inferAndCheckMethodReferenceNullability` needs the same test.
- Retest: `test` and `testSwapped` each report both the failure of `U` and the mismatch on `a`. A reference whose only mismatch is on the failed variable still reports once.

### F11 minor, pre-existing: Inference failures name the declaration of a foreign type variable only when a method declares it, not when a class or constructor does (architecture,telemetry)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1597-1601` · Confidence: high

- Problem: A failure in a nested diamond is reported on the enclosing call as a bare `T`. Where the called method also declares a `T`, the message reads as a claim about that one.
- Evidence:
  - fact: With `WarnOnGenericInferenceFailure=true`, both revisions report, on the `id(` line, `inference failure: type variable T is constrained to be @Nullable, but its upper bound requires it to be @NonNull`. `id` declares `<T extends @Nullable Object>`; the failing `T` belongs to `NonNullBox`. For `id(Mk.make(nullable()))` the head says `type variable Q of Test.Mk.make`.
  - fact: The condition is `owner.getKind() == ElementKind.METHOD && !owner.equals(reportedMethod)`; the owner of a diamond's variable is a class.
  - fact: Also unqualified at the head: `T` of `NonNullBox` in `new Box<>(new NonNullBox<>(nullable()))`, reported on the outer constructor, and `Q` of the constructor `<Q> Tagged(P p, Q q)` in `id(new Tagged<>("", nullable()))`.
- Reproducer:

  ```java
  // with -XepOpt:NullAway:WarnOnGenericInferenceFailure=true
  @NullMarked class Test {
    static class NonNullBox<T> { NonNullBox(T t) {} }
    static <T extends @Nullable Object> T id(T t) { return t; }
    static @Nullable String nullable() { return null; }
    void test() {
      // current:  type variable T is constrained to be @Nullable, ...
      // expected: type variable T of Test.NonNullBox is constrained to be @Nullable, ...
      id(
          new NonNullBox<>(nullable()));
    }
  }
  ```

- Proposed solution: Name the declaration whenever the failed variable is not one that the reported call infers; for a variable of a class or a constructor, name the class. A diamond reported at its own call keeps the short form, also for an anonymous class, whose constructor belongs to another class than the variable. The reproducer's message becomes: `inference failure: type variable T of Test.NonNullBox is constrained to be @Nullable, but its upper bound requires it to be @NonNull`.
- Retest: The reproducer's message names `Test.NonNullBox`, and so does the one for `new Box<>(new NonNullBox<>(nullable()))` on the outer constructor. A conflicting-constraints failure in a nested diamond names its class too. `new NonNullBox<>(nullable())` on its own, and the same with an anonymous class body, keep the short form.
- Disposition: extend_scope
- Follow-up: not filed

### F12 minor: Finding each result's path with `TreePath.getPath` rescans the switch from its start, so checking a switch is quadratic in its number of cases (performance)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2774-2775` · Confidence: high

- Problem: For each result, the search walks the selector and the full bodies of all earlier cases, lambda and anonymous-class bodies included. The cost is small for ordinary switches but quadruples each time the case count doubles.
- Evidence:
  - fact: `TreePath resultPath = castToNonNull(TreePath.getPath(state.getPath(), result));` (`GenericsChecks.java:2775`) runs inside `for (ExpressionTree result : results)`. `GenericsChecks.java:1860` has the same call in the loop over switch results during constraint generation.
  - fact: Timer around both call sites at the head, for the reproducer: 55 ms at 1000 cases, 137 ms at 2000, 461 ms at 4000. With the 2000-case switch passed to a generic method, both sites run: 6003 calls, 371 ms.
  - fact: At the base, the conditional arms' paths were built with `pathWithLeaf(state.getPath(), truePartTree)`, which does not scan the tree, and switch results were not checked.
  - fact: `AGENTS.md`, Performance: "NullAway must not repeat work on the same input once per lookup, nesting level, or link of a chain when its cost grows with the code it checks".
- Reproducer:

  ```java
  // Generate with N = 1000, 2000, 4000 cases and compile in JSpecify mode.
  List<String> m(int k, List<String> a, List<String> b) {
    List<String> r = switch (k) {
      case 0 -> a;
      case 1 -> a;
      // ... N cases
      default -> b;
    };
    return r;
  }
  // current: time in TreePath.getPath is 55, 137, 461 ms at 1000, 2000, 4000 cases
  // expected: path construction linear in the size of the switch
  ```

- Proposed solution: Build the result paths in the one traversal that already finds the results: have `getSwitchExpressionResults` return a path per result (for example with a `TreePathScanner` started at the switch's path), and use those paths at both call sites. For conditional arms, extend the current path by the arm directly, as the code did before.
- Retest: The number of tree nodes visited to obtain all result paths grows linearly when the number of cases doubles, both for a switch assigned to a typed local and for a switch passed as an argument to a generic method. A test that counts the traversal work and asserts this fails at the reviewed head.

### F13 minor: A conditional or switch argument's target is recomputed through the whole receiver chain even when its type is already cached (performance)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2764-2770` · Confidence: high

- Problem: Checking the enclosing non-generic call has already stored the argument's formal parameter type. The visit to the conditional then resolves the invoked method again, which walks every receiver link, and discards the resulting type. In a fluent chain this adds a second quadratic walk, and nested conditionals in one argument each add another.
- Evidence:
  - fact: `GenericsChecks.java:2764-2765` calls `getTargetTypeFromParentContext` before anything reads the cache. For an argument, that calls `getInvokedMethodTypeAtCall` (`GenericsChecks.java:2945`), which computes the receiver's type. `compareGenericTypeParameterNullabilityForCall` has already stored the target at 3103.
  - fact: Executions of `getInvokedMethodTypeAtCall` at the head for the reproducer: 3777 with 50 links and 60102 with 200. With `.add(a)` instead of the conditional: 2502 and 40002. The differences, 1275 and 20100, are n(n+1)/2.
  - fact: One argument of 50 nested conditionals on a single call gives 52 executions, against 2 for a plain argument.
  - fact: At the base, the recovery read `ASTHelpers.getType(parentInvocation.getMethodSelect())` and did not call `getInvokedMethodTypeAtCall`.
  - fact: The time is small at these sizes. `AGENTS.md`, Performance: "NullAway must not repeat work on the same input once per lookup, nesting level, or link of a chain when its cost grows with the code it checks".
- Reproducer:

  ```java
  static class B<X extends @Nullable Object> {
    B<X> add(List<X> l) { return this; }
  }
  static <X extends @Nullable Object> B<X> mk(X x) { return new B<X>(); }

  void m(boolean c, List<String> a, List<String> b) {
    mk("").add(c ? a : b).add(c ? a : b); // ... 50 links
  }
  // current: getInvokedMethodTypeAtCall runs 3777 times
  // expected: 2502 times, as with .add(a) or before the change
  ```

- Proposed solution: Read the cached type first and recover the target only when there is none. The check also needs `assignedToLocal`, which is always false for a call argument and otherwise depends only on the kind of the enclosing assignment, so it can be determined without resolving the invoked method's type.
- Retest: For a 50-link chain of `.add(c ? a : b)`, `getInvokedMethodTypeAtCall` runs no more often than for the same chain with `.add(a)`. The same holds when each argument is a nested conditional such as `.add(c ? a : (c ? b : a))`. A test that counts this work fails at the reviewed head.

### F14 minor: `inferConditionalExpressionType` and `getOutermostConditionalExpressionPath` duplicate the new shared target recovery and can be removed (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2795-2813` · Confidence: high

- Problem: Conditional expressions take one path and switch expressions the other, so a later fix to target recovery has to be made in both.
- Evidence:
  - fact: With `inferConditionalExpressionType`, `getOutermostConditionalExpressionPath`, and `getTargetTypeForConditionalExpression` removed as proposed (1 line added, 92 removed), `:nullaway:test` passes.
  - fact: The last caller of `getOutermostConditionalExpressionPath` (nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:4085) passes the result to `getTargetTypeForConditionalExpression`, which calls `getTargetTypeFromParentContext`, and that starts with `getEnclosingResultExpressionPath`.
  - fact: Switch expressions already reach the same callers through `getTreeType` alone.
- Proposed solution: In the conditional branch of the call-context lookup at line 4085, call `getTargetTypeFromParentContext(exprParent, parentPath, state, calledFromDataflow)`. Drop the conditional branches of `getTypeForRhsOfAssignment` and `checkTypeParameterNullnessForFunctionReturnType`, whose `getTreeType` path gives the same type, and delete the three unused helpers.
- Retest: Conditional and switch expressions obtain their type through one method, the climb to the outermost result expression exists once, and `:nullaway:test` passes.

### F17 minor: No test covers the new mismatch warning for plain values in a conditional or switch returned from a lambda (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/GenericsTests.java:1157-1165` · Confidence: high

- Problem: The commit messages announce this warning with two examples, but the check can stop reporting these values and the suite stays green.
- Evidence:
  - fact: Commit b15066de: "Conditional and switch expressions returned from a lambda are now checked against the functional interface's return type, so these also report nested nullability mismatches", followed by `Supplier<List<String>> conditional = () -> flag ? nullableElements : nonNullElements;` and the same with `switch`.
  - fact: The tests that return a switch from a lambda are `switchInLambda`, `switchYieldInLambda`, and `switchInBlockLambda` (GenericMethodLambdaOrMethodRefArgTests.java:303-311). All three return the compatible reference `Test::nullableElements` and expect no diagnostic.
  - fact: With `checkConditionalOrSwitchResults` changed to return early when the expression is returned from a lambda, `./gradlew :nullaway:test :jdk-recent-unit-tests:test` passes (run together with the mutations of F18 and F19), and the diagnostics of the reproducer disappear.
  - fact: The head reports the expected diagnostic on each method of the reproducer; the base reports none.
- Reproducer:

  ```java
  interface Source<E extends @Nullable Object> { E get(); }

  Source<List<String>> conditionalInLambda(
      boolean flag, List<@Nullable String> nullable, List<String> nonNull) {
    // BUG: Diagnostic contains: Conditional expression must have type List<String> but the sub-expression has type List<@Nullable String>
    return () -> flag ? nullable : nonNull;
  }
  Source<List<String>> switchInLambda(int selector, List<@Nullable String> nullable) {
    // BUG: Diagnostic contains: Switch expression must have type List<String> but the sub-expression has type List<@Nullable String>
    return () -> switch (selector) { default -> nullable; };
  }
  ```

- Proposed solution: Add both cases, each beside a compatible counterpart, to `conditionalAndSwitchResultsCheckNestedNullability`. An interface declared in the test source is marked under the test's configuration, which `java.util.function.Supplier` is not, so the cases hold whatever F1 decides for unmarked interfaces.
- Retest: Tests expect the mismatch diagnostic for a plain value in a conditional and in a switch returned from a lambda, and fail when `checkConditionalOrSwitchResults` skips expressions returned from a lambda.

### F18 minor: No test checks that a switch selector does not inherit the switch result target (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/GenericsTests.java:1189-1200` · Confidence: high

- Problem: The Javadoc names selectors, labels, and guards; the tests cover only labels and guards. A target that leaks into a selector would report a false mismatch on valid code.
- Evidence:
  - fact: GenericsChecks.java:2878: "Switch selectors, labels, and guards do not inherit the switch result". Lines 2975-2976 repeat it.
  - fact: With `getEnclosingResultExpressionPath` changed to climb from a selector to its switch, `./gradlew :nullaway:test :jdk-recent-unit-tests:test` passes (run together with the mutations of F17 and F19). The reproducer then reports two errors of the form `Conditional expression must have type Comparable<@Nullable Integer> but the sub-expression has type Integer`.
  - fact: The head reports nothing on the reproducer.
- Reproducer:

  ```java
  void conditionalSelector(boolean flag, Integer first, Integer second,
      @SuppressWarnings("NullAway") Comparable<@Nullable Integer> result) {
    // no diagnostic expected
    result = switch (flag ? first : second) { default -> result; };
  }
  ```

- Proposed solution: Add a boxed conditional selector to this test. As in `boxedConditionalGuardsDoNotInheritSwitchResultTargets`, the target must be a supertype of the selector type with different nested nullability; with `int` arms the leak stays silent.
- Retest: A test with a conditional selector of a boxed type expects no diagnostic, and fails when a selector takes the target of its switch.

### F19 minor: No test recovers the target of a method reference yielded from a nested statement (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/GenericMethodLambdaOrMethodRefArgTests.java:297-302` · Confidence: high

- Problem: Every method reference that the tests yield is a direct statement of its case block. If recovery missed a `yield` inside an `if` or a loop, compatible references would again be reported as mismatches.
- Evidence:
  - fact: GenericsChecks.java:2997 states the case: "A yield may occur inside blocks or other statements within its case."
  - fact: With the climb changed to give up when the `yield` is more than one block below its case, `./gradlew :nullaway:test :jdk-recent-unit-tests:test` passes (run together with the mutations of F17 and F18). The reproducer then reports `Switch expression must have type Supplier<List<@Nullable String>> but the sub-expression has type Supplier<List<String>>`.
  - fact: The base revision reports a false `incompatible types` error on the reproducer; the head reports nothing.
- Reproducer:

  ```java
  static void nestedYieldArgument(Test<String> target, int selector, boolean flag) {
    // no diagnostic expected
    target.accept(switch (selector) {
      default -> {
        if (flag) { yield target::nullableValues; }
        yield target::nullableValues;
      }
    });
  }
  ```

- Proposed solution: Add a `yield` inside an `if` to this test.
- Retest: A test yields a compatible method reference from inside an `if` or a loop, expects no diagnostic, and fails when only a `yield` directly in the case block finds its switch.

### F20 minor: `compatibleReference` passes a lambda, so no compatible method reference controls the two failure cases (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/GenericInferenceErrorReportingTests.java:365-367` · Confidence: high

- Problem: The case does not show what its name says: that a reference meeting the same target infers without a failure at the enclosing call.
- Evidence:
  - fact: Line 366 is `acceptList(values -> List.of(), "");`. The two reporting cases pass `Test::nonNullId` and `Test::idList`.
  - fact: With `static <T extends @Nullable Object> List<@Nullable T> nullableElements(List<T> values)`, `acceptList(Test::nullableElements, "")` reports nothing at the head, while `acceptList(Test::idList, "")` on the same class reports the inference failure.
- Proposed solution: Pass a reference to a method whose return type meets the target, such as `nullableElements` in the evidence, and keep the lambda only under a name that says it is one.
- Retest: The case named for a compatible reference passes a method reference and expects no diagnostic, or its name no longer says reference.

### F21 minor: The comment explains inference for unmarked targets by annotations on type arguments, but the test it cites annotates the interface method's parameter and return type (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3167-3168` · Confidence: high

- Problem: The comment that precedes it says that type arguments of such a target have unspecified nullness, so the two read as a contradiction, and a maintainer cannot tell which annotations inference has to keep.
- Evidence:
  - fact: nullaway/src/test/java/com/uber/nullaway/jspecify/GenericMethodLambdaOrMethodRefArgTests.java: the cited test targets `@NullUnmarked interface ExplicitNullableFn`, which has no type parameters and declares `@Nullable Object apply(@Nullable Object value);`.
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3159: `Type arguments of an unmarked functional interface method have unspecified nullness`
- Suggestion:

  ```java
      // Inference runs even for an unmarked target, because explicit @Nullable annotations on the
      // parameter and return types of its interface method can constrain it; see the test
  ```

- Retest: The comment names the annotations that the cited test uses, and does not contradict the comment on `unannotatedTarget`.

### F22 minor: The Javadoc limits the `null` target to a generic call `whose inference is pending`, but the method returns `null` after inference has completed too (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2882-2883` · Confidence: high

- Problem: A maintainer who calls this method after inference would expect the inferred parameter type and get `null`; that type is only in `inferredPolyExpressionTypes`.
- Evidence:
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2932: `if (isCallNeedingInference(parentInvocation))` leads to `return new TargetTypeAndAssignmentKind(null, false);` with no lookup of a cached inference result.
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2510: `isCallNeedingInference` is static and takes only the expression, so its answer does not change when inference completes.
- Suggestion:

  ```java
     * of a generic call whose type arguments are inferred, both before and after that inference;
     * once it completes, {@link #inferredPolyExpressionTypes} holds the target. A {@code
     * var}-declared local variable also supplies no target type; its type is inferred from the
     * initializer.
  ```

- Retest: The Javadoc gives a `null` condition that holds both before and after the enclosing call's inference.

### F23 minor, pre-existing: The Javadoc says that javac computes the conditional's type parameter nullability, while the check uses the target type NullAway recovers from the context (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2731-2732` (outside the diff) · Confidence: high

- Problem: javac's type is only the fallback, and the note sends a reader who debugs a mismatch to the wrong source of the type.
- Evidence:
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2753: the method it delegates to documents `their shared contextual type, preferring a cached inference result to the target recovered from the parent context`.
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2795: `getConditionalOrSwitchExpressionType` returns `ASTHelpers.getType(tree)` only after the cache and the parent context supply no type.
  - fact: The sentence and the recovery both exist at the base; this change rewrites the method's body and leaves the sentence.
- Proposed solution: Replace the start of the paragraph with: "Note that the type parameter nullability for <em>c</em> is that of its target type and reflects what is required of the surrounding context (an assignment, parameter pass, etc.)."
- Retest: The Javadoc attributes the conditional's nullability to its target type, not to javac.
- Disposition: extend_scope
- Follow-up: not filed

### F24 minor: The Javadoc of the public result check does not say that it reports nothing without a target type or with a raw one (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2754-2755` · Confidence: high

- Problem: `Checks ... against their shared contextual type` leaves open what happens for a `var` initializer. A reader could expect the results to be compared with each other or with javac's type.
- Evidence:
  - fact: `GenericsChecks.java:2766-2773` returns when neither the context nor the cache supplies a target, and when the target is raw.
  - fact: `GenericsTests.conditionalAndSwitchResultsCheckNestedNullability` relies on both: `switchWithoutTarget` assigns to `var`, and `rawSwitchReturn` returns a raw `List`.
- Suggestion:

  ```java
     * cached inference result to the target recovered from the parent context. Checks nothing when no
     * target type is available, as in the initializer of a {@code var} local, or when the target type
     * is raw. Only called in JSpecify mode.
  ```

- Retest: The Javadoc alone answers what the method does for `var result = switch (k) { default -> values; };` and for a raw target.

### F25 nit: `allCalls` now also holds method references, which are not calls (vocabulary)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1497-1500` · Confidence: high

- Evidence:
  - fact: The change adds `allCalls.add(memberReferenceTree)` (`GenericsChecks.java:1881`) and explains the name in four comments, three of which switch to the word "sites".
  - fact: The Java Language Specification defines method invocation expressions (15.12) and method reference expressions (15.13) as separate kinds of expression.
- Proposed solution: Rename the set and its parameters after what it holds, such as `inferenceSites`, in line with the existing `typeVarNullabilityForSite`.
- Retest: The name of the set covers both calls and method references.

### F26 nit: `compatibleLocals` and `compatibleArguments` each hold two cases, against the rule of one method per case (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/GenericMethodLambdaOrMethodRefArgTests.java:622-625` · Confidence: high

- Evidence:
  - fact: AGENTS.md, Testing: "with one method per case named for what it checks".
  - fact: `compatibleLocals` (lines 596-599) and `compatibleArguments` (lines 622-625) each combine a supplier and a consumer case. The incompatible and the return cases of the same test have one method each.
- Proposed solution: Split each into a supplier and a consumer method, like the incompatible cases beside them.
- Retest: Each compatible supplier or consumer case in this test has a method of its own.

### F27 nit: The `ReferenceEquality` comment on `getTargetTypeFromParentContext` still names case bodies, which only `getEnclosingResultExpressionPath` compares (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2885` · Confidence: high

- Evidence:
  - fact: The only reference comparison in the method is `ASTHelpers.stripParentheses(arg) == argumentTree` (`GenericsChecks.java:2941`); the case-body comparison is at line 2996, in `getEnclosingResultExpressionPath`.
- Suggestion:

  ```java
    @SuppressWarnings("ReferenceEquality") // Tree identity identifies arguments.
  ```

- Retest: The comment names only what the annotated method compares by identity.

### F28 nit: The step comment starts at `2.` although the change removed the comment for step 1 (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2899` · Confidence: high

- Evidence:
  - fact: The change deletes `// 1. Climb up to corresponding "assignment-like" context:` and keeps `// 2. We are at the right point in the tree now. Three cases:` with its labels `2a` to `2c`.
- Proposed solution: Drop the numbers and let each branch comment name its context.
- Retest: No comment in the method carries a step number whose predecessor is missing.

### F29 nit: `Otherwise, inference runs again` is wrong for its own example, where inference has not run before (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3259` · Confidence: high

- Problem: An argument of a non-generic method has no enclosing generic inference, so this is the first run for that reference.
- Evidence:
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1881: only constraint generation for an enclosing generic call records a reference before it is visited.
- Suggestion:

  ```java
     * this reference's type variables. Otherwise, runs inference now, e.g., if a reference to a
  ```

- Retest: The sentence holds for a reference with no cached result as well as for one whose cached result lacks its bindings.

### F30 nit: Two adjacent comments both explain that `inferAndCheckMethodReferenceNullability` checks the reference when it is visited (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3087-3096` · Confidence: high

- Evidence:
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3088: `Later, when we visit the MemberReferenceTree directly,` follows a semicolon and repeats what line 3095 states: `inferAndCheckMethodReferenceNullability reports mismatches when the reference is visited.`
- Suggestion:

  ```java
                  // its nullability annotations in the cached method reference expression type.
                  maybeStorePolyExpressionTypeFromTarget(
                      actualParameterWithoutParentheses, formalParameter, state);
                  // The cached type is derived from the formal parameter type, so a subtype check
                  // would compare that type with itself. inferAndCheckMethodReferenceNullability
                  // reports mismatches when the reference is visited.
  ```

- Retest: One comment states where the reference is checked, and the reason for skipping the subtype check remains.

## Held until the code is settled

### F16 minor: The commit messages do not state the false positive of issue #2063 that the change fixes, and record review rounds and undone steps instead (change-description)

no line · Confidence: high

- Problem: This review takes the description from the commit messages. As the body of the squash commit they would not lead a maintainer or a user who searches for the error to the symptom or the issue, and "F8 in the PR #2080 review" means nothing in `git log`.
- Evidence:
  - fact: Over `git log 26e047d6..158d0ff2 --format=%B`, `2063` matches only merge subjects such as "Merge branch 'master' into issue-2063", and `fixes` and `closes` match nothing. The first commit's message is "WIP".
  - fact: With `JSpecifyExperimental=true`, the base reports `register(Mono::from)` with `parameter type of referenced method is Publisher<? extends T>, but parameter in functional interface method has type Publisher<?>, which has mismatched type parameter nullability`; the head reports nothing.
  - fact: Sixteen messages carry a line such as "Address F8 in the PR #2080 review"; others are "fix bad merge", "another comment", and "address review comment". Commit b15066de changes no file and tells its author to "Update the PR title and description to cover the new warnings".
  - fact: Statements that no longer hold at the head: e8cf3687 says it updates "the varargs assignment test to expect the newly detected element mismatch", while `JSpecifyVarargsTests` expects no error for `NullableElementsFi elementsRef = Test::take;`; bafd2e58 adds a JUnit patch that 1453af90 reverts.
  - fact: `AGENTS.md`: "the description becomes the body of the single commit that lands on the target branch, so write it as the commit message for all the changes in the PR." `.github/PULL_REQUEST_TEMPLATE.md` asks for the issue number in the description.
  - inference: The description on the platform was not read. Where it already does this, nothing is left to do.
- Reproducer:

  ```java
  // JSpecify mode, -XepOpt:NullAway:JSpecifyExperimental=true
  static <T extends @Nullable Object> Mono<T> from(Publisher<? extends T> source) { ... }
  static void register(Fn<Publisher<?>, Object> adapter) {}

  void inline() { register(Mono::from); } // base: mismatched type parameter nullability; head: no error
  ```

- Proposed solution: Write one body for the whole change. Open with the problem, for example: "A generic method reference passed inline to a non-generic method, as in `register(Mono::from)`, is rejected with `parameter type of referenced method is Publisher<? extends T>, but parameter in functional interface method has type Publisher<?>, which has mismatched type parameter nullability`, although assigning the reference to a local first is accepted." Then the approach (a reference is checked when it is visited, after its target and any enclosing inference are known), the other outcomes, and what is not changed. Leave out review item numbers, test and mutation runs, and superseded steps, and end with `Fixes #2063` if the change closes the issue.
- Retest: The text used for the squash commit states the inline generic method reference symptom with its error, references #2063, and describes the merged code once, without review item numbers, validation runs, or statements the head contradicts.

## Older than this change

### F35 major, pre-existing: A conditional or switch that initializes a `var` local gets javac's type, so the nested `@Nullable` of its results is lost (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2818` (outside the diff) · Confidence: high

- Problem: Without a target, the type of the expression should come from its results. Correct code is rejected when the local is used, and an unsafe dereference of an element is missed.
- Evidence:
  - fact: Compiled in JSpecify mode with `OnlyNullMarked=true`: both the base and the head report `incompatible types: List<String> cannot be converted to List<@Nullable String>` for `conditional` and `switched`, and nothing for `missed`. `plain` is accepted at both, and `for (var s : b.values()) { s.length(); }` is reported at both as `dereferenced expression 's' is @Nullable`.
  - fact: The fallback is `return typeOrNullIfRawNonArray(ASTHelpers.getType(tree));` (`GenericsChecks.java:2818`), and `inferConditionalExpressionType` has the same one.
  - fact: A conditional or switch whose results are of static types, such as `nulls()` with the declared return type `List<@Nullable String>`, keeps its annotations; those that a receiver such as `Box<String>` supplies are lost.
- Reproducer:

  ```java
  @NullMarked class Test {
    static class Box<T> { List<@Nullable T> values() { return new ArrayList<>(); } }
    static void take(List<@Nullable String> l) {}

    void plain(Box<String> b) { var x = b.values(); take(x); } // no error
    // current: "List<String> cannot be converted to List<@Nullable String>"; expected: no error
    void conditional(Box<String> b, boolean f) { var x = f ? b.values() : b.values(); take(x); }
    void switched(Box<String> b, int k) { var x = switch (k) { default -> b.values(); }; take(x); }
    // current: no error; expected: dereferenced expression 's' is @Nullable
    void missed(Box<String> b, boolean f) { for (var s : f ? b.values() : b.values()) { s.length(); } }
  }
  ```

- Proposed solution: For a conditional or switch without a target, take the nested nullness from the types of its results where they agree, and treat it as unspecified where they do not. No lookup of a target helps here, because there is none.
- Retest: `conditional` and `switched` report nothing, `missed` reports the dereference, and a `switch` in place of the conditional in `missed` does too.
- Disposition: follow_up
- Follow-up: not filed

### F36 major, pre-existing: An explicitly typed lambda passed to a `@NullUnmarked` method is checked against the type arguments that method writes (correctness,compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3378-3386` (outside the diff) · Confidence: high

- Problem: The check skips an unmarked functional interface method but not an unmarked method that supplies the interface's type arguments, so a parameter type that agrees with the legacy code in practice is rejected.
- Evidence:
  - fact: Compiled in JSpecify mode with `OnlyNullMarked=true`: both the base and the head report `Parameter has type List<String>, but overridden method has parameter type List<@Nullable String>` for `explicit`, and nothing for `implicit`.
  - fact: The Javadoc says that a parameter of a "lambda whose functional interface method is in {@code @NullUnmarked} or unannotated code" is not checked, and the condition at `GenericsChecks.java:3379-3380` tests only that method.
- Reproducer:

  ```java
  @NullMarked class Test {
    interface Sink<X extends @Nullable Object> { void accept(X x); }
    @NullUnmarked static class Legacy {
      static void sink(Sink<List<@Nullable String>> s) {}
    }

    void implicit() { Legacy.sink(l -> {}); }
    // current: "Parameter has type List<String>, but overridden method has parameter type
    //          List<@Nullable String>"; expected: no error
    void explicit() { Legacy.sink((List<String> l) -> {}); }
  }
  ```

- Proposed solution: Compare only where marked code writes the type arguments of the lambda's target or supplies them through a type variable, which is the decision F31 needs for method references. Once the target carries that state (F39), this check reads it.
- Retest: `explicit` reports nothing, and neither does the same lambda passed to an unmarked constructor or assigned to an unmarked field. The lambda passed to a marked method that takes `Sink<List<@Nullable String>>` is still reported.
- Disposition: follow_up
- Follow-up: not filed

### F37 major, pre-existing: A lambda or method reference that returns null is accepted as a direct argument of an unmarked method but rejected as a conditional or switch result, a constructor argument, or a field value (architecture,least-surprise)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:4940-4945` (outside the diff) · Confidence: high

- Problem: The nullness of `String` in the unmarked `Source<String>` is unspecified in all of these positions.
- Evidence:
  - fact: Compiled in JSpecify mode with `OnlyNullMarked=true`: the base and the head report the same. `argument` is accepted; `conditional` (both arms), `constructor`, and `field` report `returning @Nullable expression from method with @NonNull return type`. A method reference to a method that returns `@Nullable String` gives the same pattern with `referenced method returns @Nullable, but functional interface method ... returns @NonNull`, and so does a switch in place of the conditional.
  - fact: The method decides by the parent alone: `if (parentOfLambdaTree instanceof MethodInvocationTree methodInvocationTree) {` (`GenericsChecks.java:4941`). A constructor call, an assignment, and a conditional or switch between the lambda and the call are not looked through.
- Reproducer:

  ```java
  @NullMarked class Test {
    interface Source<X extends @Nullable Object> { X get(); }
    @NullUnmarked static class Legacy {
      static Source<String> field;
      Legacy(Source<String> s) {}
      static void take(Source<String> s) {}
    }

    void argument() { Legacy.take(() -> null); } // no error
    // current: "returning @Nullable expression from method with @NonNull return type";
    // expected: no error
    void conditional(boolean b) { Legacy.take(b ? () -> null : () -> null); }
    void constructor() { new Legacy(() -> null); }
    void field() { Legacy.field = () -> null; }
  }
  ```

- Proposed solution: Ask which declaration supplies the target of the lambda or reference, through conditional and switch results, and whether it is unmarked, instead of testing for a method call as the direct parent. Once the target carries that state (F39), this method reads it.
- Retest: `conditional`, `constructor`, and `field` report nothing, and neither do `Legacy.take(switch (k) { default -> () -> null; })` and `Legacy.take(b ? Test::nullable : Test::nullable)`. The same expressions with a marked method that takes `Source<String>` are still reported.
- Disposition: follow_up
- Follow-up: not filed

### F38 major, pre-existing: An implicitly typed lambda parameter keeps javac's instantiation, so `stream.map(b -> b.values()).forEach(x -> take(x))` gets a false mismatch (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1067-1084` (outside the diff) · Confidence: high

- Problem: The parameter's type lost the nested `@Nullable` that `values()` returns, and it is then compared as if it were known. The equivalent `forEach(Test::take)` is accepted.
- Evidence:
  - fact: Compiled in JSpecify mode with `OnlyNullMarked=true`: both the base and the head report `incompatible types: List<String> cannot be converted to List<@Nullable String>` for `lambda`, and nothing for `reference`.
  - fact: `forEach` is an unmarked method, so its arguments are not checked and no target is stored for the lambda (`NullAway.java:2577`). The parameter then has javac's type. The false error also appears where the receiver's type is written: `void declared(Stream<List<@Nullable String>> s) { s.forEach(x -> take(x)); }`, at both revisions.
  - fact: With the lambda's target recovered by `getTargetTypeFromParentContext` where `getInferredLambdaParameterType` finds no stored type, `declared` is accepted, but `lambda` is still reported: the inferred type of `l.stream().map(b -> b.values())` has itself lost the `@Nullable`. `reference` is accepted only because `Consumer` is unmarked; with a marked functional interface the head reports the reference too (F32).
- Reproducer:

  ```java
  @NullMarked class Test {
    static class Box<T> { List<@Nullable T> values() { return new ArrayList<>(); } }
    static void take(List<@Nullable String> l) {}
    void reference(List<Box<String>> l) { l.stream().map(b -> b.values()).forEach(Test::take); } // no error
    // current: "List<String> cannot be converted to List<@Nullable String>"; expected: no error
    void lambda(List<Box<String>> l) { l.stream().map(b -> b.values()).forEach(x -> take(x)); }
  }
  ```

- Proposed solution: Two things are needed. Recover the lambda's target from the call before its parameter's type is read, which settles receivers with a written type such as `Stream<List<@Nullable String>>`. For a receiver whose type was inferred, as in the reproducer, treat the nested nullness that comes only from javac's instantiation as unspecified, also when the parameter is used as a value, or make inference keep the `@Nullable` of the lambda result. The first alone does not fix the reproducer.
- Retest: `lambda` reports nothing, and neither do the block form `x -> { take(x); }` and `s.forEach(x -> take(x))` for a parameter `Stream<List<@Nullable String>> s`.
- Disposition: follow_up
- Follow-up: not filed
