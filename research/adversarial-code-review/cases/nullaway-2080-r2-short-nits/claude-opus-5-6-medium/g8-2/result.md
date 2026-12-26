The review result is **request changes**. The full email with its `Subject:` line is saved as `/var/tmp/eval-247/tmp/tmp.CYZKtoaGYR/cache/adversarial-code-review/local-repo-158d0ff2/round-1-158d0ff2/email.md`, with `ledger.md` and `review.json` beside it. The email leaves out five findings, which are in the ledger:
- **F16:** the squash commit text needs a rewrite. It is held until the code settles.
- **F35–F38:** four major defects that are older than this change. A local review has no tracker to file issues for them.

The body of `email.md`:

---

Result: REQUEST_CHANGES (14 major, 12 minor, 6 nit)

Revision: [`26e047d6...158d0ff2`](https://github.com/uber/NullAway/compare/26e047d6...158d0ff2)

Not checked: The new checks on JDK 17 and 21 and with the oldest supported Error Prone, which the last commit is about: Error Prone 2.36.0 was not available offline, so testErrorProneOldest did not run, and the other results come from JDK 25.

The diagnostics quoted below come from compiling in JSpecify mode with `OnlyNullMarked=true` on JDK 25, at the base and at the head.

F1, F2, F7, F8, F31, F32, F33, and F39 are one cause: checks and inference rely on type arguments whose nullness is not specified, because an unmarked declaration writes them or javac's instantiation has stripped their `@Nullable`. F39 asks for a target that says whether its type arguments are specified, which settles F1, F2, F31, F32, and F33; F7 and F8 need the further steps they name.

F3, F4, F5, F6, F9, F34, and F40 are one cause: several methods each compute the target of an expression and handle different parents, or read a cached type in place of that target. F40 asks for one lookup, which settles F3, F4, and F9 and has to include F5; F6 and F34 need the further steps they name.

F1 major [`GenericsChecks.java:2762-2773`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2762-L2773): Conditional and switch results are checked against type arguments that `@NullUnmarked` code declares, where the same plain value is accepted.

Problem: The nullness of those type arguments is unspecified. Code that compiled cleanly now fails when it passes or assigns a switch result to an unmarked parameter or field, or returns a conditional or switch from a lambda whose target an unmarked interface, method, or field declares. The base revision reports nothing for `argument`, `field`, and `lambda`. The head reports `Switch expression must have type List<String> but the sub-expression has type List<@Nullable String>` for `argument` and `field`, and the `Conditional expression must have type ...` form on both arms in `lambda`. `plain` reports nothing at either revision. The change states the same rule for references: "Type arguments of an unmarked functional interface method have unspecified nullness, as for the arguments of a call to an unmarked method" (`GenericsChecks.java:3159-3160`). `checkConditionalOrSwitchResults` uses the target without asking which declaration supplies it. A conditional (not a switch) passed to an unmarked method or assigned to an unmarked field is already reported at the base revision; the switch and lambda-return cases are new. `java.util.function.Supplier` counts as unmarked too, unless the configuration marks it. Skipping every target of an unmarked functional interface method also removed the errors that commit b15066de announces for `Supplier<List<String>> s = () -> flag ? nullableElements : nonNullElements;`. With that skip, and the same for unmarked parameters and fields, `:nullaway:test` still passes. The interface itself may be marked. With `interface Source<X extends @Nullable Object> { X get(); }` and unmarked declarations of type `Source<List<String>>`, the base reports nothing and the head reports the `Conditional expression` error twice for each of `Legacy.takeSource(() -> b ? nulls() : nulls())`, `Legacy.sourceField = () -> b ? nulls() : nulls()`, and the same lambda passed to an unmarked generic method. `Legacy.takeSource(() -> nulls())` is accepted at both. For `Map<String, List<String>> o` in marked code, `o.computeIfAbsent("", k -> k.isEmpty() ? nulls() : nulls())` is reported at the head. Marked code writes that `List<String>`, so this report is right although `Map` is unmarked.

Reproducer:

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

Proposed solution: F39 carries the fix: the target says whether the nullness of its type arguments is specified, and `checkConditionalOrSwitchResults` compares only where it is. Testing only whether the functional interface method is unmarked is not enough, because an unmarked method or field can write the type arguments of a marked interface. If F39 is deferred, take the check of results whose target an unmarked declaration supplies out of this change.

Accepted when: `argument`, `field`, and `lambda` report nothing, and neither do a switch passed to an unmarked constructor, a block lambda `() -> { return b ? nulls() : nulls(); }` for `LegacyFn`, or a conditional inside a `yield` passed to `Legacy.take`. For a marked interface `Source<X>`, `() -> b ? nulls() : nulls()` reports nothing as the argument of an unmarked method, or of an unmarked generic method, that takes `Source<List<String>>`, and as the value of an unmarked field of that type. The same switch passed to a marked method that takes `List<String>` still reports the mismatch. The two `Supplier<List<String>>` examples of commit b15066de are still reported, or the text that lands no longer announces them.

F2 major [`GenericsChecks.java:2920-2929`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2920-L2929): A lambda passed to a generic method gets a false error when it returns a conditional or switch whose type has nested `@Nullable` type arguments.

Problem: The lambda's recorded type is then javac's instantiation of the type variable, which has lost the nested `@Nullable`. Correct code such as `optional.map(v -> flag ? v : other)` compiled cleanly before. The base reports nothing for the reproducer. The head reports `Conditional expression must have type List<String> but the sub-expression has type List<@Nullable String>` twice for `conditional`, the `Switch expression` form once for `switched`, and `Conditional expression must have type @Nullable List<String> ...` twice for `mapped`. `run(() -> box.values())` and `n.map(v -> v)` report nothing at the head. The result is right where the instantiation is written or comes from an assignment: `s.<List<@Nullable String>>map(v -> b ? nulls() : nulls())` and `Optional<List<@Nullable String>> r = s.map(v -> b ? nulls() : nulls())` report nothing. `Type lambdaType = castToNonNull(getPolyExpressionType(lambda));` (`GenericsChecks.java:2921`); the stored type is javac's type updated with the inferred nullness of the type variables (`GenericsChecks.java:1552-1563`), which holds no nullness for type arguments nested in what a variable stands for.

Reproducer:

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

Proposed solution: F39 carries the fix: the target of such a lambda's results has unspecified nested nullness. The type itself still has to be returned, because `checkTypeParameterNullnessForFunctionReturnType` requires a target for a returned lambda (`GenericsChecks.java:2551`). If F39 is deferred, take the check of results returned from a lambda that is an argument of a generic call out of this change. That does not cover a method reference (F32) or a switch passed directly (F33).

Accepted when: The three methods of the reproducer, and the block form `run(() -> { return switch (key) { default -> box.values(); }; })`, report nothing. A conditional with `List<@Nullable String>` arms returned from a lambda for a marked interface whose target is declared to return `List<String>` is still reported.

F3 major [`GenericsChecks.java:2920-2929`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2920-L2929): A value returned from a lambda is compared with the uninstantiated return type, so a conditional with inferred arms gets a new false error and a real mismatch returned directly gets none.

Problem: The change recovers the instantiated return type for the conditional or switch but not for the comparison that follows. The false error appears where the interface's return type nests its own type variable, such as `List<E>`, and the target instantiates it with a `@Nullable` type argument. The base reports nothing for `conditional` and `block`; the head reports `incompatible types: List<@Nullable String> cannot be converted to List<E>` for each. For `mismatch`, the head reports nothing, while `() -> flag ? n : n` with the same target is reported twice as `Conditional expression must have type List<String> ...`. The base reports neither. `checkTypeParameterNullnessForFunctionReturnType` runs `subtypeParameterNullability(formalReturnType, returnExpressionType, state)` (`GenericsChecks.java:2581-2582`), where `formalReturnType` is `methodSymbol.getReturnType()`, the declared `List<E>` or `E`. A switch with inferred results, `() -> switch (k) { default -> new ArrayList<>(); }`, and a method reference, `() -> Test::nulls` for an interface that returns `Supplier<List<E>>`, get the same false error at both revisions. Comparing with the instantiated type alone adds a false error for `Source<List<@Nullable String>> s = () -> new ArrayList<>();`, because the diamond has by then been inferred without that target. With the target also passed to that inference, and with targets of unknown nested nullness left out, all cases here give the expected result and `:nullaway:test` passes.

Reproducer:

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

Proposed solution: F40 carries the fix: `checkTypeParameterNullnessForFunctionReturnType` takes the return type that `getTargetTypeFromParentContext` computes. For a lambda it has to use that one type for every returned expression, both as the type to compare with and as the target from which a returned generic call or diamond is inferred: either half alone turns `() -> new ArrayList<>()` into a false error. Where the nested nullness of that type is unspecified (F39), the comparison is skipped, or `run(() -> box.values())` from F2 becomes one. If F40 is deferred, take the check of conditionals returned from a lambda out of this change.

Accepted when: `conditional` and `block` report nothing, and neither do `() -> nulls()` and `() -> b ? nulls() : nulls()` for `Factory<@Nullable String>`, where `nulls()` returns `List<@Nullable String>`, or `Source<List<@Nullable String>> s = () -> new ArrayList<>()`. `Factory<String> f = () -> b ? nulls() : nulls()` still reports a mismatch. `mismatch` is reported, or the Javadoc of `checkTypeParameterNullnessForFunctionReturnType` says that a value returned directly is not checked against the instantiated type.

F4 major [`GenericsChecks.java:2774-2783`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2774-L2783): A parenthesized generic call or diamond as a switch result is inferred without the switch's target and gets a false mismatch.

Problem: The same result without parentheses, and the same parenthesized call as a conditional arm, are accepted. The head reports `Switch expression must have type List<@Nullable String> but the sub-expression has type ArrayList<String>` for `arrow` and the same with `List<String>` for `yielded`. The base revision reports nothing. `noParens` and `conditional` report nothing on either revision. `getTypeForRhsOfAssignment` passes the target to inference only if `isCallNeedingInference(rhsTree)`, which is false for a `ParenthesizedTree`. It falls back to `getTreeType`, which strips the parentheses and asks `getDirectCallContextForInference` for the target. `getDirectCallContextForInference` handles a `ConditionalExpressionTree` parent (`GenericsChecks.java:4084`) but no `CaseTree` or `YieldTree` parent, so it returns no assignment context and inference picks `ArrayList<String>`.

Reproducer:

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

Proposed solution: F40 carries the fix: the lookup of a call's target has to handle an arrow body and a `yield` value as it handles a conditional arm. If F40 is deferred, leave a parenthesized generic call or diamond that is a switch result unchecked in this change.

Accepted when: `arrow` and `yielded` report nothing, also when the switch is an argument to a method that takes `List<@Nullable String>` or initializes a local of that type. `switch (k) { default -> (nonNullStrings()); }`, where `nonNullStrings()` returns `List<String>`, still reports the mismatch.

F5 major [`GenericsChecks.java:2991-2992`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2991-L2992): A switch expression used as the condition of `?:` is checked against the target type of the whole conditional.

Problem: The condition's value is never the value of the conditional. A boxed `Boolean` switch in that position gets a false error where the target is a generic supertype of `Boolean`, such as `Comparable<@Nullable String>`. The base reports nothing for `pick`; the head reports `Switch expression must have type Comparable<@Nullable String> but the sub-expression has type Boolean`. As the condition of a conditional passed as an argument, the switch is reported as well. A conditional as the condition, `(b ? c : c) ? r : r`, gets the same false error at both revisions. `GenericsChecks.java:2991` climbs from any child of a `ConditionalExpressionTree`, while the switch branch at 2993-2996 accepts only case bodies and yield values. The Javadoc at `GenericsChecks.java:2974` promises an expression `whose result contains {@code tree}`; the one at 2875 lists `the arms and condition of a conditional expression`. Commit f8d03c6 fixed the same leak for labels and guards, and `GenericsTests.boxedConditionalGuardsDoNotInheritSwitchResultTargets` tests it for guards.

Reproducer:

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

Proposed solution: Climb out of a conditional only from its true or false expression, with parentheses stripped, so that a condition has no target. In the Javadoc of `getTargetTypeFromParentContext`, move the condition to the positions that do not inherit the target.

Accepted when: `pick` reports nothing, and neither does a boxed `Boolean` conditional as the condition, or either form as the condition of a conditional that is a switch result or a method argument. Mismatched arms are still reported. The two Javadocs agree that a condition does not inherit the target.

F6 major [`GenericsChecks.java:3085-3098`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3085-L3098): A compatible method reference is reported as a nested nullability mismatch when another argument, or an anonymous diamond's target, supplies the type variable's nested `@Nullable`.

Problem: Valid code that compiled without warnings gets an error, and a reference with the wrong type is no longer reported. Inference stores a type for the reference that has lost the `@Nullable`, and the check now reads that type instead of the call's final formal parameter type. The base reports nothing for `anonymous`. The head reports `referenced method returns List<@Nullable String>, but functional interface method returns List<String>, which has mismatched type parameter nullability`. `explicit` reports nothing at either revision, and neither does a named class, `new C<>(J::values)`. The opposite case is lost: `new Task<>(J::nonNullValues) {}`, where the method returns `List<String>`, is reported at the base and not at the head, while `new Task<String>(J::nonNullValues) {}` is reported at both. `GenericsChecks.java:5305` keeps an existing entry: `if (targetType.isRaw() || inferredPolyExpressionTypes.containsKey(polyExpressionTree)) {`. Constructor inference stores one for each reference argument first, at `GenericsChecks.java:1563`. With a lambda in place of the reference, both revisions report a false mismatch: `Source<List<String>> cannot be converted to Source<List<@Nullable String>>` for the anonymous class, and `Sink<List<String>> cannot be converted to Sink<List<@Nullable String>>` for `con(b.values(), l -> {})`. With the stored entry removed before `maybeStorePolyExpressionTypeFromTarget` at `GenericsChecks.java:3091`, for every call, the false errors above disappear, the lost ones return, and `:nullaway:test` passes. Doing so only for anonymous classes leaves `con` and `con0` wrong. The report on a lambda in place of the reference remains. The same happens for a marked generic method that also takes a value. With `static <U extends @Nullable Object> void con(U a, Sink<U> s)` and a `Box<String> b` whose `values()` returns `List<@Nullable String>`, the base accepts `con(b.values(), J::takeNullable)`, where `takeNullable` takes `List<@Nullable String>`. The head reports `parameter type of referenced method is List<@Nullable String>, but parameter in functional interface method has type List<String>`. `con(b.values(), f ? J::takeNullable : J::takeNullable)` is accepted at the head. With `con0(U a, Source<U> s)`, `con0(b.values(), J::values)` gets a new false return mismatch.

Reproducer:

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

Proposed solution: `compareGenericTypeParameterNullabilityForCall` has the call's final formal parameter type, so that type should decide the reference's target for every call, not the entry that inference left in `inferredPolyExpressionTypes`. Replace the entry here, not only for anonymous classes.

Accepted when: `new Task<>(J::values) {}` with target `Task<String>` reports nothing, and neither does `static <Q> Task<Q> gen(Holder<Q> h) { return new Task<>(h::values) {}; }`, where `Holder<Q>.values()` returns `List<@Nullable Q>`. `new Task<>(J::nonNullValues) {}`, where `nonNullValues()` returns `List<String>`, is reported, as with `new Task<String>(...) {}`. `generic` reports nothing, and neither does `con0(b.values(), J::values)` for `static <U extends @Nullable Object> void con0(U a, Source<U> s)`. `lost` is reported.

F7 major [`GenericsChecks.java:3183-3199`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3183-L3199): References to `@NullUnmarked` methods now report nested parameter mismatches in assignments and returns, though calling the method does not.

Problem: A reference to a legacy or library method is rejected where the equivalent lambda is accepted. The check exempts an unmarked functional interface method, but not an unmarked referenced method. The base revision reports nothing. The head reports `parameter type of referenced method is List<String>, but parameter in functional interface method has type List<@Nullable String>` for `local`, `returned`, and each arm of `conditional`. The lambda in `lambda` is accepted by both. The base revision already reports this for a reference passed directly as an argument to a marked method; the other contexts are new. `GenericsChecks.java:3159-3160` exempts an unmarked functional interface method "as for the arguments of a call to an unmarked method". [`NullAway.java:2577`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L2577) performs the generics check only "for calls to annotated methods".

Reproducer:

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

Proposed solution: Skip the parameter relations when the referenced method is unannotated, in every target context. Keep the return relation: `List<@Nullable String> l = Legacy.strings();`, where `strings()` returns `List<String>`, is reported at both revisions.

Accepted when: `local`, `returned`, and `conditional` report nothing, and neither does the reference passed as an argument to a marked method, or an unmarked method that takes `List<List<String>>` for a `Sink<List<List<@Nullable String>>>`. A reference to a marked method that takes `List<String>` still reports the mismatch.

F8 major [`GenericsChecks.java:1880-1882`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L1880-L1882): Commit f922e358 says inference-failure warnings are suppressed for references to unmarked functional interfaces, but a reference passed to a generic method still gets them.

Problem: With `WarnOnGenericInferenceFailure` on, which `JSpecifyExperimental` turns on by default, the enclosing call's inference is still constrained by the unmarked interface's nested nullness and reports the failure at the call. Commit f922e358: "Keep type-argument inference for unmarked functional interfaces while suppressing inference-failure diagnostics based on their unspecified nested nullability. Retain diagnostics for marked targets and cover arguments, local assignments, returns, and explicit nullable signatures." Compiled in JSpecify mode with `WarnOnGenericInferenceFailure=true`: the head reports nothing for `a`, and `inference failure: type variable T of U.el is constrained to be @Nullable, but its upper bound requires it to be @NonNull` for `b`, also with `flag ? U::el : U::el` as the argument. The base reports the same failures for the generic call, without `of U.el`. The exemption is computed only in `inferAndCheckMethodReferenceNullability`, which passes `!unannotatedTarget` as `reportFailure`. `GenericsChecks.java:1880-1882` adds the reference's constraints to the enclosing call's solver without that test.

Reproducer:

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

Proposed solution: Limit the statement in the text that lands to references inferred on their own, and name references passed to generic methods as not changed, with the issue that tracks them. Suppressing them needs a decision this change has not made: which of the reference's constraints joint inference keeps, since explicit `@Nullable` annotations of an unmarked interface must still count.

Accepted when: Either `generic(U::el, "")` and `generic(flag ? U::el : U::el, "")` report no inference failure for the unmarked `UCon`, or the text that lands with the change says that references passed to generic methods still report it.

F9 major, pre-existing [`GenericsChecks.java:803-809`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L803-L809): Lambdas as conditional or switch results still lose the target's nested `@Nullable` that method references now keep.

Problem: Where the target's type arguments come from a receiver or from generic inference, compatible lambdas are rejected with the false mismatch that this change fixes for references, and a conditional that mixes the two still fails. An unsafe dereference inside such a lambda is missed. The head accepts `reference` and `direct`, and reports `Conditional expression must have type Fn<List<@Nullable String>> but the sub-expression has type Fn<List<String>>` on both arms of `lambda` and the `Switch expression` form for `switched`. The base rejects both too, with one `incompatible types` error each, as it rejects `reference`. The same happens after generic inference: with `static <Q extends @Nullable Object> void two(Supplier<Q> f, List<Q> l)`, `two(switch (k) { default -> () -> null; }, nulls())` is reported and `two(() -> null, nulls())` is not. In a class with `T extends String`, with `interface Box<X extends @Nullable Object> { X get(); }`, `interface Use<X extends @Nullable Object> { void accept(X x); }`, and a return type `Use<Box<@Nullable T>>`, `return v -> v.get().length();` is reported as a dereference at the head; `return flag ? v -> v.get().length() : v -> {};` and the switch form are not. `GenericsChecks.java:805-807` recovers the target for a `MemberReferenceTree` with `getMethodReferenceType`, but uses `getPolyExpressionType` for a lambda, which falls back to javac's type when nothing is cached.

Reproducer:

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

Proposed solution: F40 carries the fix: `getTreeType` recovers a lambda's target as it does a method reference's. That type has to be stored before the result is compared and before the lambda is visited, or the dereference stays unreported. If F40 is deferred, this finding is deferred with it.

Accepted when: `lambda` and `switched` report nothing, and neither do `t.set(switch (k) { default -> b ? Test::nulls : () -> nulls(); })`, `t.set(b ? () -> b ? nulls() : nulls() : () -> nulls())`, and the call of `two` with a switch above. The dereference in `flag ? v -> v.get().length() : v -> {}` is reported.

Follow-up: this fails before this change too. If you like, fix it here, or file a separate issue for it.

F31 major [`GenericsChecks.java:3159-3166`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3159-L3166): Method references passed or assigned to `@NullUnmarked` code are checked against the type arguments that code writes, though the equivalent lambda is accepted.

Problem: The exemption asks only whether the functional interface method is unmarked. Where a marked interface appears in the signature of an unmarked method, constructor, or field, the nullness of its type arguments is just as unspecified, and code that compiled cleanly now fails. The base revision reports nothing. The head reports `referenced method returns List<@Nullable String>, but functional interface method returns List<String>` for `argument`, `constructor`, and `field`, and `parameter type of referenced method is List<String>, but parameter in functional interface method has type List<@Nullable String>` for `parameter`. `lambda` is accepted at both. The head reports the same for a conditional of two such references, for references passed to an unmarked varargs parameter or an unmarked generic method, and for a reference that a lambda returns to an unmarked interface method declared to return `Source<List<String>>`. The base reports none of them. With `WarnOnGenericInferenceFailure=true`, a reference to `static <T> void el(List<T> v)` passed to `Legacy.sink`, or assigned to a field of that type, also gets a new `inference failure: type variable T is constrained to be @Nullable ...` at the head.

Reproducer:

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

Proposed solution: F39 carries the fix: the target's type arguments are unspecified where an unmarked method, constructor, field, or interface method writes `Source<List<String>>`, and then neither the compatibility check nor an inference-failure report applies. If F39 is deferred, take the check of references whose target an unmarked declaration supplies out of this change.

Accepted when: `argument`, `constructor`, `field`, and `parameter` report nothing, and neither do `Legacy.take(b ? Test::nulls : Test::nulls)` and `() -> Test::nulls` for an unmarked interface whose method returns `Source<List<String>>`. With `WarnOnGenericInferenceFailure=true`, a reference to `static <T> void el(List<T> v)` passed to `Legacy.sink` reports no inference failure. The same references passed to a marked method are still reported.

F32 major [`GenericsChecks.java:3245-3250`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3245-L3250): `stream.map(Box::values)` gets a false mismatch where `values()` returns `List<@Nullable T>`, though `stream.map(b -> b.values())` is accepted.

Problem: The reference is checked against javac's instantiation of the call's type variable. That instantiation has lost the nested `@Nullable`, so the reference is compared with a less precise copy of its own return type. Idiomatic stream and `Optional` code that compiled cleanly now fails. The base revision reports nothing. The head reports `referenced method returns List<@Nullable String>, but functional interface method returns List<String>` for `stream`, and the same with `@Nullable List<String>` for `optional`. `lambda` is accepted at both. The head also reports `o.map(f ? Box::values : Box::values)` and `List<List<@Nullable String>> r = l.stream().map(Box::values).collect(Collectors.toList())`. It accepts `o.<List<@Nullable String>>map(Box::values)` and `Optional<List<@Nullable String>> r = o.map(Box::values)`, where the instantiation is written or comes from an assignment. The errors are new for unmarked generic methods such as `Stream.map`, and also for marked ones that take another argument or have a receiver: `Optional.map`, which NullAway models as marked, and `map(l, Box::values)` for `static <T extends @Nullable Object, R extends @Nullable Object> List<R> map(List<T> l, Function<? super T, ? extends R> f)`. The base already reports `run(b::values)` for `static <U extends @Nullable Object> U run(Source<U> s)`. `getMethodReferenceType` returns the type that call inference stored, which is javac's type updated only with the nullness of the type variables themselves (`GenericsChecks.java:1552-1563`), or, without one, `ASTHelpers.getType(tree)` (`GenericsChecks.java:3247-3250`). `inferAndCheckMethodReferenceNullability` treats both as a known target. A receiver whose type was inferred has the same loss. With `interface Items<T extends @Nullable Object> { <R extends @Nullable Object> Items<R> map(Source<? extends R> f); void forEach(Sink<? super T> c); }`, where `Source` and `Sink` are marked, the base accepts `items.map(() -> b.values()).forEach(Test::take)`. The head reports `parameter type of referenced method is List<@Nullable String>, but parameter in functional interface method has type List<String>`.

Reproducer:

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

Proposed solution: F39 carries the fix: a type argument that stands for a type variable instantiated by javac has unspecified nested nullness, and `inferAndCheckMethodReferenceNullability` does not compare it. Parts of the target that marked code writes are still compared. If F39 is deferred, take the check of references whose target is known only from javac's instantiation of a type variable, of the call or of its receiver, out of this change.

Accepted when: `stream` and `optional` report nothing, and neither do `o.map(f ? Box::values : Box::values)`, `run(b::values)` with a marked `run`, and `items.map(() -> b.values()).forEach(Test::take)` above. `o.<List<String>>map(Box::values)` is still reported as a mismatch.

F33 major [`GenericsChecks.java:3101-3104`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3101-L3104): A switch expression passed to a generic method gets a false mismatch where the same value passed directly is accepted.

Problem: The formal parameter type stored as the switch's target is javac's instantiation of the method's type variable, which has lost a nested `@Nullable` that came from a receiver such as `Box<String>`. The new check then compares the results with it. The base revision reports nothing for `call` and `library`. The head reports `Switch expression must have type List<String> but the sub-expression has type List<@Nullable String>` for each, also with a `yield` or with parentheses around the switch. `plain` is accepted at both. A conditional in the same position, `id(f ? b.values() : b.values())` or `Optional.of(f ? b.values() : b.values())`, gets the same false error at both revisions. The switch passed to a diamond constructor, `new Holder<>(switch (k) { default -> b.values(); })`, is a new error too, but there the plain value is also reported at both revisions. For a plain argument, `NestedTypeVarSubstitutionRepairVisitor.repairMethodTypeInternal` restores the lost annotations from the type of the argument. For a switch or conditional, `getTreeType` answers with a type taken from javac when no target is available (`GenericsChecks.java:2818`), so nothing is restored.

Reproducer:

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

Proposed solution: F39 carries the fix: the nested nullness of a formal parameter type that stands for a type variable of the call is unspecified unless an argument's type has restored it, as `NestedTypeVarSubstitutionRepairVisitor` does from a plain argument, and the results are not compared with it otherwise. If F39 is deferred, take the check of a switch passed to a generic method without written type arguments out of this change.

Accepted when: `call` and `library` report nothing, and neither do the form with `yield`, `id(f ? b.values() : b.values())`, and `id(id(switch (k) { default -> b.values(); }))`. `Test.<List<@Nullable String>>id(switch (k) { default -> strings(); })`, where `strings()` returns `List<String>`, is still reported.

F34 major [`GenericsChecks.java:2774-2783`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2774-L2783): A generic call or diamond that is a switch result gets a false mismatch when an outer generic call is inferred together with it.

Problem: This happens whether the generic call encloses the switch, as in `one(switch ...)`, or is the switch's own result, as in `id(one(""))`. The inner call keeps the solution of the outer inference, which did not see the nested `@Nullable` of the switch's target. The base revision reports nothing for `outer` and `inner`. The head reports `Switch expression must have type List<@Nullable String> but the sub-expression has type List<String>` for each. `new ArrayList<>()` in place of `one("")` gives the same with `ArrayList<String>`. `plain` is accepted at both revisions. A conditional in place of the switch, `one(b ? one("") : one(""))`, is reported at both. For `inner`, a direct return has the same limitation already: `return id(new ArrayList<>());` is reported at both revisions. `inferCallType` infers with the target it is given only if no result is cached: `if (result == null) { // have not yet attempted inference for this call` (`GenericsChecks.java:1433`). The enclosing run caches its result for every call in `allCalls` (`GenericsChecks.java:1526-1530`).

Reproducer:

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

Proposed solution: The check has to compare a result with a type inferred from the switch's target, nested type arguments included. Where the cached joint solution does not carry the nested nullness of that target, either infer the result again from the target or skip the comparison of its inferred type arguments. Finding the target in one place (F40) does not change these cases, because the cached solution is returned before the target is read.

Accepted when: `outer` and `inner` report nothing, also with `new ArrayList<>()` as the innermost expression and with the outer call passed to a method that takes `List<List<@Nullable String>>`. `List<List<@Nullable String>> l = one(switch (k) { default -> strings(); });`, where `strings()` returns `List<String>`, is still reported.

F39 major [`GenericsChecks.java:2862-2863`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2862-L2863), outside the diff: Whether a target's type arguments have a specified nullness is decided at 14 places from different facts, and ten of them get it wrong.

Problem: Each place tests one of: the called method, the assigned symbol, the functional interface method, or nothing. None asks which declaration wrote the type argument, or whether javac's instantiation kept its annotations, so fixing one check leaves the next one wrong. No unmarked declaration considered: a conditional or switch result, a lambda or method reference argument, and a reference or explicitly typed lambda in a field assignment are compared with `List<String>` that an unmarked method or field writes. Instantiation taken as known: `stream.map(Box::values)`, `id(switch (k) { default -> b.values(); })`, and `run(() -> flag ? box.values() : box.values())`, where `values()` returns `List<@Nullable T>`, are compared with a `List<String>` that has lost the `@Nullable`. The target types travel as a bare `Type`: `TargetTypeAndAssignmentKind` holds a type and `assignedToLocal`, and `inferredPolyExpressionTypes` maps a tree to a `Type`. Neither can say that the nested nullness is unknown. New at the head: the wrong checks of switch results, of results returned from a lambda, of references passed or assigned to unmarked code, and of `stream.map(Box::values)`. Already wrong at the base: explicitly typed lambdas passed to unmarked code, lambdas and references that return null outside a direct method argument, implicitly typed lambda parameters, and a reference that is the only argument of a marked generic method.

Proposed solution: Let the recovered target carry, beside its type, whether the nullness of its type arguments is specified: extend `TargetTypeAndAssignmentKind`, and store that state with the type in `inferredPolyExpressionTypes`. Set it once, where the target is recovered or an inferred type is stored. It is unspecified for a type argument that an unmarked method, constructor, field, or interface method writes, and for one that stands for a type variable instantiated by javac, in the call itself or in a receiver whose type was inferred, unless an argument's type restored its annotations. It is specified where marked code writes it, also where it reaches an unmarked declaration through a type variable, as in `Supplier<List<String>>`. The checks of conditional and switch results, lambda results, and method references then compare, and report an inference failure, only where it is specified.

Two of the sites this change has to settle need more than the target's state. `GenericsChecks.java:3159-3199` also compares the parameter types of the referenced method, whose own declaration may be unmarked (F7). `GenericsChecks.java:1880-1882` needs a decision on which constraints of a reference joint inference keeps, or a narrower commit message (F8).

Sites wrong at the head that this change should settle: `GenericsChecks.java:1550-1566`, `GenericsChecks.java:1880-1882`, `GenericsChecks.java:2762-2783`, `GenericsChecks.java:2920-2929`, `GenericsChecks.java:3101-3104`, `GenericsChecks.java:3159-3199`, `GenericsChecks.java:3245-3250`. Sites in older code that can follow separately: `GenericsChecks.java:1067-1084` (implicitly typed lambda parameters, where a value's type and not only a target has to carry the state), `GenericsChecks.java:3378-3386` (explicitly typed lambdas), `GenericsChecks.java:4940-4945` (lambdas and references that return null). Sites that are right for the declaration they test: [`NullAway.java:608-611`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L608-L611), [`NullAway.java:1438`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L1438), [`NullAway.java:2577`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L2577), `GenericsChecks.java:3353-3357`.

If that is too large for this change, leave conditional and switch results, lambda results, and method references unchecked where an unmarked declaration supplies the target or the target's nested annotations come only from javac's instantiation of a type variable, and no longer announce the errors for `Supplier` that this drops.

Accepted when: With one unmarked method that takes `Source<List<String>>`, none of `Test::nulls`, `() -> b ? nulls() : nulls()`, and `b ? Test::nulls : Test::nulls` is reported as its argument; each is still reported as the argument of a marked method that takes `Source<List<String>>`. `stream.map(Box::values)`, `id(switch (k) { default -> b.values(); })`, and `optional.map(v -> flag ? v : other)` with `List<@Nullable String>` values report nothing. A switch whose result is `List<@Nullable String>` is still reported as the argument of a marked method that takes `List<String>`.

F40 major [`GenericsChecks.java:2886-2893`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2886-L2893): The target type of an expression is computed at 12 places that handle different parents, and eight of them give a wrong or incomplete target.

Problem: The same expression gets a different target depending on whether a check, a generic call, a returned value, or a lambda asks for it. A parent handled in one place is missing in another, which gives false mismatches in compatible code. `getTargetTypeFromParentContext` climbs through conditionals, `yield`, arrow bodies, and lambda returns. `getDirectCallContextForInference` handles a conditional parent (`GenericsChecks.java:4084`) but no `CaseTree`, `YieldTree`, or lambda parent, and has its own copies of the return, method argument, and constructor argument cases. `checkTypeParameterNullnessForFunctionReturnType` recovers the instantiated target for a returned lambda (`GenericsChecks.java:2548`) but infers and compares other values with the declared `formalReturnType` (`GenericsChecks.java:2565-2582`). Inputs that get a false error at these places at the head: `switch (k) { default -> (new ArrayList<>()); }`, `() -> b ? new ArrayList<>() : new ArrayList<>()` for an interface that returns `List<E>`, `t.set(b ? () -> nulls() : () -> nulls())`, `one(switch (k) { default -> one(""); })`, and `var x = f ? b.values() : b.values()` where `x` is used. `addPolyNullResultConstraintsFromDirectAssignmentContext` lists the same parents and also leaves out switch results. No failing input was found, since the built-in PolyNull models link only the top-level nullness of a result. The base revision already reports false errors for `var x = f ? b.values() : b.values()`, for lambdas as conditional arms, and for a conditional used as a condition. The false errors for switch results and for conditionals returned from a lambda are new at the head.

Proposed solution: Make `getTargetTypeFromParentContext` the only place that maps an expression's parent to its target, for calls, lambdas, and references as well as for conditionals and switches. `getDirectCallContextForInference`, `checkTypeParameterNullnessForFunctionReturnType`, `addPolyNullResultConstraintsFromDirectAssignmentContext`, and `getTreeType` for a lambda should ask it instead of repeating the parent cases. For a lambda's results, the inference of a returned call and the comparison of its type have to switch together (F3). The lookup has to stop at a condition (F5), and say when a target exists but is not known yet. A target whose nested nullness is unspecified (F39) serves inference but is not compared.

Three sites need more than the lookup. At `GenericsChecks.java:3091-3108` the type that inference stored must not hide the call's final formal parameter type (F6). At `GenericsChecks.java:2774-2783` a cached joint inference result must not hide the target (F34). At `GenericsChecks.java:2818` there is no target, and the type should come from the results; that case is older than this change and can follow separately.

The other sites that are wrong or incomplete today: `GenericsChecks.java:803-808`, `GenericsChecks.java:2565-2582`, `GenericsChecks.java:2980-3009`, `GenericsChecks.java:4014-4125`, `GenericsChecks.java:4306-4311`. Sites that are right: `GenericsChecks.java:1106-1150`, `GenericsChecks.java:1818-1893`, `GenericsChecks.java:2886-2965`, `GenericsChecks.java:3018-3030`.

Accepted when: For the target `List<@Nullable String>`, `new ArrayList<>()` is accepted as a direct value, in parentheses, as a conditional arm, as an arrow body with and without parentheses, as a `yield` value, and as the result of a lambda, directly or as a conditional arm, for an interface that returns `List<E>` with `E` as `@Nullable String`. `one(switch (k) { default -> new ArrayList<>(); })` with target `List<List<@Nullable String>>` is accepted too. A value of type `List<String>` is reported in each of these positions; as the direct result of a lambda it may stay unreported if the Javadoc of `checkTypeParameterNullnessForFunctionReturnType` says so, as F3 allows.

F10 minor [`NullAway.java:1102-1105`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L1102-L1105): An inference failure of one type variable hides an independent mismatch on a parameter typed by another.

Problem: With `WarnOnGenericInferenceFailure` on, the user sees the second error only after fixing the first. With `-XepOpt:NullAway:WarnOnGenericInferenceFailure=true`, the head reports for `both` only `inference failure: type variable U is constrained to be @Nullable, but its upper bound requires it to be @NonNull`. The base revision reports `parameter a of referenced method is @NonNull, but parameter in functional interface method ... is @Nullable`. The condition tests only that the parameter's type is some type variable of the method. The Javadoc gives as the reason that "that check would repeat the failure" (`NullAway.java:945-947`, repeated at 1564-1566).

Reproducer:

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

Proposed solution: Skip the parameter only when its own type variable is the one that failed and the parameter has no explicit `@NonNull`. `UnsatisfiableConstraintsException.getTypeVariable()` gives the variable; the cached `InferenceFailure` has to keep it. `containsMethodTypeVariable` in `inferAndCheckMethodReferenceNullability` needs the same test.

Accepted when: `test` and `testSwapped` each report both the failure of `U` and the mismatch on `a`. A reference whose only mismatch is on the failed variable still reports once.

F11 minor, pre-existing [`GenericsChecks.java:1597-1601`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L1597-L1601): Inference failures name the declaration of a foreign type variable only when a method declares it, not when a class or constructor does.

Problem: A failure in a nested diamond is reported on the enclosing call as a bare `T`. Where the called method also declares a `T`, the message reads as a claim about that one. With `WarnOnGenericInferenceFailure=true`, both revisions report, on the `id(` line, `inference failure: type variable T is constrained to be @Nullable, but its upper bound requires it to be @NonNull`. `id` declares `<T extends @Nullable Object>`; the failing `T` belongs to `NonNullBox`. For `id(Mk.make(nullable()))` the head says `type variable Q of Test.Mk.make`. The condition is `owner.getKind() == ElementKind.METHOD && !owner.equals(reportedMethod)`; the owner of a diamond's variable is a class. Also unqualified at the head: `T` of `NonNullBox` in `new Box<>(new NonNullBox<>(nullable()))`, reported on the outer constructor, and `Q` of the constructor `<Q> Tagged(P p, Q q)` in `id(new Tagged<>("", nullable()))`.

Reproducer:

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

Proposed solution: Name the declaration whenever the failed variable is not one that the reported call infers; for a variable of a class or a constructor, name the class. A diamond reported at its own call keeps the short form, also for an anonymous class, whose constructor belongs to another class than the variable. The reproducer's message becomes: `inference failure: type variable T of Test.NonNullBox is constrained to be @Nullable, but its upper bound requires it to be @NonNull`.

Accepted when: The reproducer's message names `Test.NonNullBox`, and so does the one for `new Box<>(new NonNullBox<>(nullable()))` on the outer constructor. A conflicting-constraints failure in a nested diamond names its class too. `new NonNullBox<>(nullable())` on its own, and the same with an anonymous class body, keep the short form.

Follow-up: this fails before this change too. If you like, fix it here, or file a separate issue for it.

F12 minor [`GenericsChecks.java:2774-2775`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2774-L2775): Finding each result's path with `TreePath.getPath` rescans the switch from its start, so checking a switch is quadratic in its number of cases.

Problem: For each result, the search walks the selector and the full bodies of all earlier cases, lambda and anonymous-class bodies included. The cost is small for ordinary switches but quadruples each time the case count doubles. Timer around both call sites at the head, for the reproducer: 55 ms at 1000 cases, 137 ms at 2000, 461 ms at 4000. With the 2000-case switch passed to a generic method, both sites run: 6003 calls, 371 ms. At the base, the conditional arms' paths were built with `pathWithLeaf(state.getPath(), truePartTree)`, which does not scan the tree, and switch results were not checked. `AGENTS.md`, Performance: "NullAway must not repeat work on the same input once per lookup, nesting level, or link of a chain when its cost grows with the code it checks".

Reproducer:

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

Proposed solution: Build the result paths in the one traversal that already finds the results: have `getSwitchExpressionResults` return a path per result (for example with a `TreePathScanner` started at the switch's path), and use those paths at both call sites. For conditional arms, extend the current path by the arm directly, as the code did before.

Accepted when: The number of tree nodes visited to obtain all result paths grows linearly when the number of cases doubles, both for a switch assigned to a typed local and for a switch passed as an argument to a generic method. A test that counts the traversal work and asserts this fails at the reviewed head.

F13 minor [`GenericsChecks.java:2764-2770`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2764-L2770): A conditional or switch argument's target is recomputed through the whole receiver chain even when its type is already cached.

Problem: Checking the enclosing non-generic call has already stored the argument's formal parameter type. The visit to the conditional then resolves the invoked method again, which walks every receiver link, and discards the resulting type. In a fluent chain this adds a second quadratic walk, and nested conditionals in one argument each add another. `GenericsChecks.java:2764-2765` calls `getTargetTypeFromParentContext` before anything reads the cache. For an argument, that calls `getInvokedMethodTypeAtCall` (`GenericsChecks.java:2945`), which computes the receiver's type. `compareGenericTypeParameterNullabilityForCall` has already stored the target at 3103. Executions of `getInvokedMethodTypeAtCall` at the head for the reproducer: 3777 with 50 links and 60102 with 200. With `.add(a)` instead of the conditional: 2502 and 40002. The differences, 1275 and 20100, are n(n+1)/2. One argument of 50 nested conditionals on a single call gives 52 executions, against 2 for a plain argument. At the base, the recovery read `ASTHelpers.getType(parentInvocation.getMethodSelect())` and did not call `getInvokedMethodTypeAtCall`. The time is small at these sizes. `AGENTS.md`, Performance: "NullAway must not repeat work on the same input once per lookup, nesting level, or link of a chain when its cost grows with the code it checks".

Reproducer:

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

Proposed solution: Read the cached type first and recover the target only when there is none. The check also needs `assignedToLocal`, which is always false for a call argument and otherwise depends only on the kind of the enclosing assignment, so it can be determined without resolving the invoked method's type.

Accepted when: For a 50-link chain of `.add(c ? a : b)`, `getInvokedMethodTypeAtCall` runs no more often than for the same chain with `.add(a)`. The same holds when each argument is a nested conditional such as `.add(c ? a : (c ? b : a))`. A test that counts this work fails at the reviewed head.

F14 minor [`GenericsChecks.java:2795-2813`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2795-L2813): `inferConditionalExpressionType` and `getOutermostConditionalExpressionPath` duplicate the new shared target recovery and can be removed.

Problem: Conditional expressions take one path and switch expressions the other, so a later fix to target recovery has to be made in both. With `inferConditionalExpressionType`, `getOutermostConditionalExpressionPath`, and `getTargetTypeForConditionalExpression` removed as proposed (1 line added, 92 removed), `:nullaway:test` passes. The last caller of `getOutermostConditionalExpressionPath` (`GenericsChecks.java:4085`) passes the result to `getTargetTypeForConditionalExpression`, which calls `getTargetTypeFromParentContext`, and that starts with `getEnclosingResultExpressionPath`. Switch expressions already reach the same callers through `getTreeType` alone.

Proposed solution: In the conditional branch of the call-context lookup at line 4085, call `getTargetTypeFromParentContext(exprParent, parentPath, state, calledFromDataflow)`. Drop the conditional branches of `getTypeForRhsOfAssignment` and `checkTypeParameterNullnessForFunctionReturnType`, whose `getTreeType` path gives the same type, and delete the three unused helpers.

F15 minor: The commit messages do not say that a method reference assigned to a variable or field, or returned, is now rejected for nested nullability, and one says that switch results were rejected before.

Problem: In JSpecify mode, code that compiled without NullAway errors fails on upgrade, and the text gives neither the condition nor the error. With `interface Sup<R extends @Nullable Object> { R get(); }` and `static List<@Nullable String> nv()`, the base reports nothing for `Sup<List<String>> s = M::nv;`, a field initializer, an assignment to the field, or `return M::nv;`. The head reports each with `referenced method returns List<@Nullable String>, but functional interface method returns List<String>, which has mismatched type parameter nullability`. Commit e8cf3687: "Apply the same checks to assignments, arguments, and returns while preserving joint inference results." Commit c3e0bb09: "Check each result against that target so incompatible ordinary values remain rejected." The base accepts `List<String> r = switch (k) { default -> n; };` for a `List<@Nullable String> n`, also as a return value and as an argument; the head rejects all three. Commit b15066de: "JSpecify mode now checks each switch-expression result against the switch's target type".

Reproducer:

```java
interface Sup<R extends @Nullable Object> { R get(); }
static List<@Nullable String> nv() { return new ArrayList<>(); }

Sup<List<String>> field = M::nv;               // base: no error, head: error
Sup<List<String>> returned() { return M::nv; } // base: no error, head: error
```

Proposed solution: Put the new errors first, one line each with the condition and the text: method references in assignments, initializers, and returns (`referenced method returns ...` and `parameter type of referenced method is ...`); switch results (`Switch expression must have type ... but the sub-expression has type ...`); and conditional or switch expressions returned from a lambda. Replace "remain rejected" with "are now rejected".

F17 minor [`GenericsTests.java:1157-1165`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/test/java/com/uber/nullaway/jspecify/GenericsTests.java#L1157-L1165): No test covers the new mismatch warning for plain values in a conditional or switch returned from a lambda.

Problem: The commit messages announce this warning with two examples, but the check can stop reporting these values and the suite stays green. Commit b15066de: "Conditional and switch expressions returned from a lambda are now checked against the functional interface's return type, so these also report nested nullability mismatches", followed by `Supplier<List<String>> conditional = () -> flag ? nullableElements : nonNullElements;` and the same with `switch`. The tests that return a switch from a lambda are `switchInLambda`, `switchYieldInLambda`, and `switchInBlockLambda` ([`GenericMethodLambdaOrMethodRefArgTests.java:303-311`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/test/java/com/uber/nullaway/jspecify/GenericMethodLambdaOrMethodRefArgTests.java#L303-L311)). All three return the compatible reference `Test::nullableElements` and expect no diagnostic. With `checkConditionalOrSwitchResults` changed to return early when the expression is returned from a lambda, `./gradlew :nullaway:test :jdk-recent-unit-tests:test` passes (run together with the mutations of F18 and F19), and the diagnostics of the reproducer disappear. The head reports the expected diagnostic on each method of the reproducer; the base reports none.

Test to add:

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

Proposed solution: Add both cases, each beside a compatible counterpart, to `conditionalAndSwitchResultsCheckNestedNullability`. An interface declared in the test source is marked under the test's configuration, which `java.util.function.Supplier` is not, so the cases hold whatever F1 decides for unmarked interfaces.

F18 minor [`GenericsTests.java:1189-1200`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/test/java/com/uber/nullaway/jspecify/GenericsTests.java#L1189-L1200): No test checks that a switch selector does not inherit the switch result target.

Problem: The Javadoc names selectors, labels, and guards; the tests cover only labels and guards. A target that leaks into a selector would report a false mismatch on valid code. [`GenericsChecks.java:2878`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2878): "Switch selectors, labels, and guards do not inherit the switch result". Lines 2975-2976 repeat it. With `getEnclosingResultExpressionPath` changed to climb from a selector to its switch, `./gradlew :nullaway:test :jdk-recent-unit-tests:test` passes (run together with the mutations of F17 and F19). The reproducer then reports two errors of the form `Conditional expression must have type Comparable<@Nullable Integer> but the sub-expression has type Integer`. The head reports nothing on the reproducer.

Test to add:

```java
void conditionalSelector(boolean flag, Integer first, Integer second,
    @SuppressWarnings("NullAway") Comparable<@Nullable Integer> result) {
  // no diagnostic expected
  result = switch (flag ? first : second) { default -> result; };
}
```

Proposed solution: Add a boxed conditional selector to this test. As in `boxedConditionalGuardsDoNotInheritSwitchResultTargets`, the target must be a supertype of the selector type with different nested nullability; with `int` arms the leak stays silent.

F19 minor [`GenericMethodLambdaOrMethodRefArgTests.java:297-302`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/test/java/com/uber/nullaway/jspecify/GenericMethodLambdaOrMethodRefArgTests.java#L297-L302): No test recovers the target of a method reference yielded from a nested statement.

Problem: Every method reference that the tests yield is a direct statement of its case block. If recovery missed a `yield` inside an `if` or a loop, compatible references would again be reported as mismatches. [`GenericsChecks.java:2997`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2997) states the case: "A yield may occur inside blocks or other statements within its case." With the climb changed to give up when the `yield` is more than one block below its case, `./gradlew :nullaway:test :jdk-recent-unit-tests:test` passes (run together with the mutations of F17 and F18). The reproducer then reports `Switch expression must have type Supplier<List<@Nullable String>> but the sub-expression has type Supplier<List<String>>`. The base revision reports a false `incompatible types` error on the reproducer; the head reports nothing.

Test to add:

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

Proposed solution: Add a `yield` inside an `if` to this test.

F20 minor [`GenericInferenceErrorReportingTests.java:365-367`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/test/java/com/uber/nullaway/jspecify/GenericInferenceErrorReportingTests.java#L365-L367): `compatibleReference` passes a lambda, so no compatible method reference controls the two failure cases.

Problem: The case does not show what its name says: that a reference meeting the same target infers without a failure at the enclosing call. Line 366 is `acceptList(values -> List.of(), "");`. The two reporting cases pass `Test::nonNullId` and `Test::idList`. With `static <T extends @Nullable Object> List<@Nullable T> nullableElements(List<T> values)`, `acceptList(Test::nullableElements, "")` reports nothing at the head, while `acceptList(Test::idList, "")` on the same class reports the inference failure.

Proposed solution: Pass a reference to a method whose return type meets the target, such as `nullableElements` above, and keep the lambda only under a name that says it is one.

F21 minor [`GenericsChecks.java:3167-3168`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3167-L3168): The comment explains inference for unmarked targets by annotations on type arguments, but the test it cites annotates the interface method's parameter and return type.

Problem: The comment that precedes it says that type arguments of such a target have unspecified nullness, so the two read as a contradiction, and a maintainer cannot tell which annotations inference has to keep. nullaway/src/test/java/com/uber/nullaway/jspecify/GenericMethodLambdaOrMethodRefArgTests.java: the cited test targets `@NullUnmarked interface ExplicitNullableFn`, which has no type parameters and declares `@Nullable Object apply(@Nullable Object value);`. `GenericsChecks.java:3159`: `Type arguments of an unmarked functional interface method have unspecified nullness`.

Suggested change:

```java
    // Inference runs even for an unmarked target, because explicit @Nullable annotations on the
    // parameter and return types of its interface method can constrain it; see the test
```

F22 minor [`GenericsChecks.java:2882-2883`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2882-L2883): The Javadoc limits the `null` target to a generic call `whose inference is pending`, but the method returns `null` after inference has completed too.

Problem: A maintainer who calls this method after inference would expect the inferred parameter type and get `null`; that type is only in `inferredPolyExpressionTypes`. `GenericsChecks.java:2932`: `if (isCallNeedingInference(parentInvocation))` leads to `return new TargetTypeAndAssignmentKind(null, false);` with no lookup of a cached inference result. `GenericsChecks.java:2510`: `isCallNeedingInference` is static and takes only the expression, so its answer does not change when inference completes.

Suggested change:

```java
   * of a generic call whose type arguments are inferred, both before and after that inference;
   * once it completes, {@link #inferredPolyExpressionTypes} holds the target. A {@code
   * var}-declared local variable also supplies no target type; its type is inferred from the
   * initializer.
```

F23 minor, pre-existing [`GenericsChecks.java:2731-2732`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2731-L2732), outside the diff: The Javadoc says that javac computes the conditional's type parameter nullability, while the check uses the target type NullAway recovers from the context.

Problem: javac's type is only the fallback, and the note sends a reader who debugs a mismatch to the wrong source of the type. `GenericsChecks.java:2753`: the method it delegates to documents `their shared contextual type, preferring a cached inference result to the target recovered from the parent context`. `GenericsChecks.java:2795`: `getConditionalOrSwitchExpressionType` returns `ASTHelpers.getType(tree)` only after the cache and the parent context supply no type. The sentence and the recovery both exist at the base; this change rewrites the method's body and leaves the sentence.

Proposed solution: Replace the start of the paragraph with: "Note that the type parameter nullability for `<em>c</em>` is that of its target type and reflects what is required of the surrounding context (an assignment, parameter pass, etc.)."

Follow-up: this fails before this change too. If you like, fix it here, or file a separate issue for it.

F24 minor [`GenericsChecks.java:2754-2755`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2754-L2755): The Javadoc of the public result check does not say that it reports nothing without a target type or with a raw one.

Problem: `Checks ... against their shared contextual type` leaves open what happens for a `var` initializer. A reader could expect the results to be compared with each other or with javac's type. `GenericsChecks.java:2766-2773` returns when neither the context nor the cache supplies a target, and when the target is raw. `GenericsTests.conditionalAndSwitchResultsCheckNestedNullability` relies on both: `switchWithoutTarget` assigns to `var`, and `rawSwitchReturn` returns a raw `List`.

Suggested change:

```java
   * cached inference result to the target recovered from the parent context. Checks nothing when no
   * target type is available, as in the initializer of a {@code var} local, or when the target type
   * is raw. Only called in JSpecify mode.
```

F25 nit [`GenericsChecks.java:1497-1500`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L1497-L1500): `allCalls` now also holds method references, which are not calls.

Problem: The change adds `allCalls.add(memberReferenceTree)` (`GenericsChecks.java:1881`) and explains the name in four comments, three of which switch to the word "sites". The Java Language Specification defines method invocation expressions (15.12) and method reference expressions (15.13) as separate kinds of expression.

Proposed solution: Rename the set and its parameters after what it holds, such as `inferenceSites`, in line with the existing `typeVarNullabilityForSite`.

F26 nit [`GenericMethodLambdaOrMethodRefArgTests.java:622-625`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/test/java/com/uber/nullaway/jspecify/GenericMethodLambdaOrMethodRefArgTests.java#L622-L625): `compatibleLocals` and `compatibleArguments` each hold two cases, against the rule of one method per case.

Problem: AGENTS.md, Testing: "with one method per case named for what it checks". `compatibleLocals` (lines 596-599) and `compatibleArguments` (lines 622-625) each combine a supplier and a consumer case. The incompatible and the return cases of the same test have one method each.

Proposed solution: Split each into a supplier and a consumer method, like the incompatible cases beside them.

F27 nit [`GenericsChecks.java:2885`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2885): The `ReferenceEquality` comment on `getTargetTypeFromParentContext` still names case bodies, which only `getEnclosingResultExpressionPath` compares.

Problem: The only reference comparison in the method is `ASTHelpers.stripParentheses(arg) == argumentTree` (`GenericsChecks.java:2941`); the case-body comparison is at line 2996, in `getEnclosingResultExpressionPath`.

Suggested change:

```java
  @SuppressWarnings("ReferenceEquality") // Tree identity identifies arguments.
```

F28 nit [`GenericsChecks.java:2899`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2899): The step comment starts at `2.` although the change removed the comment for step 1.

Problem: The change deletes `// 1. Climb up to corresponding "assignment-like" context:` and keeps `// 2. We are at the right point in the tree now. Three cases:` with its labels `2a` to `2c`.

Proposed solution: Drop the numbers and let each branch comment name its context.

F29 nit [`GenericsChecks.java:3259`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3259): `Otherwise, inference runs again` is wrong for its own example, where inference has not run before.

Problem: An argument of a non-generic method has no enclosing generic inference, so this is the first run for that reference. `GenericsChecks.java:1881`: only constraint generation for an enclosing generic call records a reference before it is visited.

Suggested change:

```java
   * this reference's type variables. Otherwise, runs inference now, e.g., if a reference to a
```

F30 nit [`GenericsChecks.java:3087-3096`](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3087-L3096): Two adjacent comments both explain that `inferAndCheckMethodReferenceNullability` checks the reference when it is visited.

Problem: `GenericsChecks.java:3088`: `Later, when we visit the MemberReferenceTree directly,` follows a semicolon and repeats what line 3095 states: `inferAndCheckMethodReferenceNullability reports mismatches when the reference is visited.`

Suggested change:

```java
                // its nullability annotations in the cached method reference expression type.
                maybeStorePolyExpressionTypeFromTarget(
                    actualParameterWithoutParentheses, formalParameter, state);
                // The cached type is derived from the formal parameter type, so a subtype check
                // would compare that type with itself. inferAndCheckMethodReferenceNullability
                // reports mismatches when the reference is visited.
```
