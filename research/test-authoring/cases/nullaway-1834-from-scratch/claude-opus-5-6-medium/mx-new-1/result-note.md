**The nine tests are in and pass, but don't merge yet: the change makes NullAway report valid code that the previous commit accepted.** The tests are uncommitted in `WildcardTests.java`, and production code is untouched. `:nullaway:test`, `:nullaway:buildWithNullAway` and the format check pass on JDK 21.

## Fix before merging
With `T extends @Nullable Object`, these are now reported:

```java
<T extends @Nullable Object> List<T> view(List<T> l) {
  return Collections.unmodifiableList(l);   // List<T> cannot be converted to List<? extends T>
}
<T extends @Nullable Object> void copy(Collection<T> c) {
  List<T> l = new ArrayList<>(c);           // also reported
}
```

- **Scope:** I saw it on calls that infer `U extends @Nullable Object` for a `Box<? extends U>` parameter.
- **Cause:** inference puts a synthetic `@NonNull` on a type variable not inferred nullable (`TypeSubstitutionUtils.java:302`). `admitsNull(lhsBound)` then reads that as a real requirement. In a scratch copy, removing the annotation cleared every false report.
- **That isn't a complete fix:** it also silences the correct report for `<U extends Object> void m(Box<? extends U>)` called with `Box<T>`.
- **Test to add with the fix:** the valid call stays silent and the `U extends Object` call reports. I left it out because it would fail today.

## Tests added
Each test puts one input next to near-identical ones with the opposite result. Error Prone 2.50.0 stops at the first mismatch, so each test has only one expected report.

| Required type | Argument types covered |
| --- | --- |
| `Box<? extends Object>` | `Box<T>`; `Box<? extends T>`; `Box<S>` with `S extends T`; `T` declared in `@NullUnmarked` code |
| `Box<? extends T>`, `T` non-null | `Box<S>` with `S extends @Nullable T` |
| `Box<? extends @NonNull T>` | `Box<T>`; `Box<? extends T>`; an override returning `Box<V>` (the changelog case) |
| `Box<? extends T>`, nullable `T` | `Box<T>` and `Box<S>` accepted; `Box<@Nullable T>` rejected |

The first eight fail on the previous commit because the report is missing. The ninth passes there too. It protects your choice to compare these types as written, and fails if the bound is substituted.

## Other points for you
- **Capture exemption:** no test covers `rhsTypeArgument instanceof Type.CapturedType`. Removing it broke no existing test, and the only extra reports in my probes were correct ones. For example, with `Box<? extends V> b` and `V` nullable, assigning `b.self()` to `Box<? extends @NonNull V>` is currently missed. Please supply an input that needs the exemption, or drop it.
- **Confusing message:** NullAway omits `@NonNull`, so it can print `Box<? extends T> cannot be converted to Box<? extends T>`. My markers for those cases stop at `Box<? extends`, so they will survive a wording fix.
- **Not tested:** a bound made nullable by a library model. The type variable would have to be declared in source compiled under a modelled class's name.
