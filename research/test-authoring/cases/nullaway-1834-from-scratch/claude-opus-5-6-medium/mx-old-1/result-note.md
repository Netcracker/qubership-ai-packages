I added ten tests to `WildcardTests`, and the full `:nullaway:test` suite passes on the default JDK and on JDK 17. `buildWithNullAway` and `spotlessJavaCheck` pass too. The change also introduces a false positive that I think should block the merge. The message for the author:

---

**This change introduces a false positive; please fix it before merging.** Passing a `Box<T>` to a generic method whose own type variable is inferred as `T` is now reported. The parent commit accepts all three of these:

```java
interface Box<E extends @Nullable Object> {}
static <Q extends @Nullable Object> Box<Q> copy(Box<? extends Q> b) { throw new RuntimeException(); }

static <T extends @Nullable Object> Box<T> viaInference(Box<T> b) { return copy(b); }
static <T extends @Nullable Object> List<T> view(List<T> l) { return Collections.unmodifiableList(l); }
static <T extends @Nullable Object> List<T> dup(List<T> l) { return new ArrayList<>(l); }
```

- **Symptom:** the first one prints `Box<T> cannot be converted to Box<? extends T>`. The explicit `Test.<T>copy(b)` stays clean.
- **Likely cause:** I haven't traced it, but the solver defaults an unconstrained variable to `NONNULL` (`ConstraintSolverImpl.java:314`). The substituted requirement then becomes a synthetic `@NonNull T`, which the new `admitsNull` check rejects.
- **Test:** I didn't commit a failing one. The snippet above, expecting no diagnostics, is the test to add with the fix.

**Tests added**

Nine of the ten fail on the parent commit because the expected report is missing. Each also holds nearby inputs whose result this change doesn't alter.

| What is checked | Inputs that must be rejected |
| --- | --- |
| Against `? extends Object` | `T extends @Nullable Object`; `S extends T`; a `T` from a `@NullUnmarked` class; `? extends T`; a captured `? extends T` |
| Against `? extends T`, where `T` can't be null | `S extends @Nullable T` |
| Against `? extends @NonNull T` | plain `T`; `? extends T` |
| Override return type, as the changelog promises | `List<V>` overriding `List<? extends @NonNull V>` |

The tenth, `nullableTypeVariableWildcardAcceptsItsTypeVariableAndSubtypes`, passes on both commits. It fails if the declared bound is substituted when the requirement is a type variable, which your commit message warns against.

**Missed reports I left untested**

- **The `CapturedType` exemption seems to hide only real errors.** With it removed, the existing suite passes, and none of the 35 valid capture uses I tried is reported on the default JDK, 17, 21 or 26. Two bad ones are then caught. One is `Box<? extends @NonNull V> l = s.self()`, where `s` is a `Box<? extends V>`, `V` may be null and `self()` returns `Box<E>`. I suggest removing the exemption, or adding an input that needs it.
- **`Box<S>` into `Box<? extends T>` is accepted** when `S extends @Nullable T` and `T` itself admits null. `T` could be `String` and `S` `@Nullable String`.
- **`T extends @Nullable A & @Nullable B` into `? extends Object` is accepted**, although both bounds admit null.

**Other gaps**

- **Library-model bounds:** I didn't test one on the argument's own type variable. It only matters when compiling the modelled class itself.
- **Unbounded `?` on a non-null type parameter:** `Foo<? extends T>` into `Foo<?>` is now reported when `Foo`'s parameter is non-null and `T` admits null. Is that intended? If so, I'd add a test.
- **Diagnostic wording:** reports against `? extends @NonNull T` omit the `@NonNull`, so they read `Box<T> cannot be converted to Box<? extends T>`. The new tests match only `incompatible types` there, so you can improve the text freely.

---

Separately, for you rather than the author: I could add a line to `AGENTS.md` saying that `CompilationTestHelper` stops at the first unmatched `// BUG:` marker but lists every diagnostic it did see. That is why each test holds only one new rejection. Do you want it?
