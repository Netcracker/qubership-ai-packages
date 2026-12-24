I added 13 tests to `WildcardTests.java`, all passing, but **I'd hold the merge: the fix makes NullAway report valid code such as `new ArrayList<>(list)`**. Production code is unchanged and nothing is committed.

One suggestion for `AGENTS.md`, not made: "NullAway tests use JUnit 4 and `CompilationTestHelper`; one `doTest()` stops at the first mismatch, identified by line number, and prints all diagnostics with their source lines."

---

**Message for the author of the pull request**

**The change adds false positives, so please fix this before merging.** With `T extends @Nullable Object`, these calls are now reported, and the parent commit accepts them:

```java
interface Box<E extends @Nullable Object> {}
static <E extends @Nullable Object> void takeNullable(Box<? extends E> box) {}

static <T extends @Nullable Object> void ownMethod(Box<T> box) { takeNullable(box); }
static <T extends @Nullable Object> List<T> copy(List<T> list) { return new ArrayList<>(list); }
static <T extends @Nullable Object> List<T> view(List<T> list) { return Collections.unmodifiableList(list); }
```

- **Symptom:** the first one prints `Box<T> cannot be converted to Box<? extends T>`. Passing a `Box<? extends T>` to `takeNullable` is reported too.
- **Likely cause:** `new ArrayList<T>(list)` is accepted, so I suspect the inferred type argument is treated as `@NonNull T`. I haven't confirmed that.
- **Missing test:** these three methods in one source make a test that passes on the parent and fails on this change. I left it out to keep the build green. Please add it with the fix.

**Tests added, all in `WildcardTests`.** Each puts the reported or accepted input next to its closest opposite.

Ten fail on the parent commit because the diagnostic is missing:
- **Concrete requirement (`? extends Object`):**
  - `Box<T>` whose bound admits null
  - a bound inherited through another variable
  - a variable declared in `@NullUnmarked` code
  - `Box<? extends T>`
- **Unbounded wildcard:** `?` where the formal parameter's bound is non-null.
- **Requirement naming a type variable:**
  - `S extends @Nullable T` into `? extends T`
  - `Box<T>` into `? extends @NonNull T`
  - `Box<? extends T>` into `? extends @NonNull T`
- **Other paths:** a generic method with a non-null type parameter, and an override's return type (the changelog case).

Three pass on both commits and guard against breaking the rule later:
- `Box<@Nullable T>` with a non-null bound is still reported.
- `Box<T>` and `Box<S extends T>` still fit `? extends T`, while `Box<@Nullable T>` does not.
- A captured `Box<? extends T>` is accepted by a generic method that allows null. This is the only test in the module that fails if the `CapturedType` exemption is removed.

I also broke the new logic by hand in seven other ways, and at least one new test failed each time. `:nullaway:test` and `:nullaway:buildWithNullAway` pass, as does `WildcardTests` on JDK 17, 21 and 26.

**Still accepted, before and after this change (`T extends @Nullable Object` unless noted).** I added no tests for these:
- `Box<S>` with `S extends @Nullable T` into `Box<? extends T>`. `T` may be instantiated as a non-null type, so this is unsound too.
- `Box<T>` with `T extends @Nullable Object & @Nullable I` into `Box<? extends Object>`.
- `Box<? extends Object> x = id(box)`, where `id` is `<U extends @Nullable Object> Box<U> id(Box<U>)` and `box` is a `Box<T>`.
- `Box<? extends @NonNull T> x = box.self()`, where `box` is a `Box<? extends T>` and `self()` returns `Box<E>`. The `CapturedType` exemption hides this one.

**Proposed, not done:**
- **Diagnostic text:** it omits `@NonNull`, so a rejected assignment can read `Box<T> cannot be converted to Box<? extends T>`. The tests that hit this match only the part before the target type, so you can improve the wording freely.
- **Library models:** I didn't test a type variable whose bound is overridden by a library model. That needs the modeled class itself compiled from source.
