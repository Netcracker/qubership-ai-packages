I rewrote the 20 tests that commit added as 2 tests, each holding one rule's inputs in a single source. The production code is unchanged and nothing is committed. `WildcardTests` passes, and so does `:nullaway:buildWithNullAway`.

**Message for the author of the pull request**

I rewrote the 20 single-input tests added to `WildcardTests.java` as two tests, one per rule. Each source puts the inputs that report next to the inputs that stay silent. That follows the repository's test rule: keep the cases of one rule in one source, and write them as if `doTest()` reported every mismatch.

- **`aTypeVariableArgumentUnannotatedAtItsUseMeetsANonNullWildcardOnlyWhenItsBoundExcludesNull`**: a type-variable argument passed where `Box<? extends Object>` is required. It reports when the bound admits null: written as `@Nullable`, inherited through `S extends T`, reached through `Box<? extends T>`, or declared in `@NullUnmarked` code. Next to these, it stays silent for a non-null bound, a `@Nullable` or unbounded requirement, and `@NonNull T` at the use. It also keeps the existing behaviour for `@Nullable T` at the use.
- **`aWildcardBoundedByATypeVariableRejectsAnArgumentThatMayBeNullWhereTheVariableMayNot`**: requirements of the form `? extends T` and `? extends @NonNull T`. It reports `S extends @Nullable T` under a non-null `T`, `Box<T>` passed to `? extends @NonNull T`, and the override that returns `List<V>`. It stays silent for the same variable, for `S extends T`, for inference through `CompletableFuture`, and for the two captured-actual inputs. I put the override in this test because it is the same containment rule checked on another path.
- **Changes to the inputs:**
  - Every input from the old tests is still there with the outcome it had. Some calls are now side by side in one method, for example `takeNonNull(b)`, `takeNullable(b)` and `takeAny(b)` on the same `Box<T>`, so the one thing that differs is on adjacent lines.
  - The interfaces that used to be top-level `Test` types are now nested and renamed: `Source`, `AsyncLoader`, `AsyncBulkLoader` and `BulkLoader`.
  - I added one input: an override that returns `List<@NonNull V>`. It differs from the reported `List<V>` override only in that annotation, so it shows the report comes from `V` possibly being null and not from the setup.
- **Checks I ran:**
  - Before the fix, the 7 inputs that now report were each red, and the other 13 were green.
  - With the fix production code reverted and only those 7 markers removed, both rewritten tests pass. So every silent line, the new override included, already behaved this way before the fix, and the two `@Nullable T` reports already existed.
  - With the fix in place, both tests pass, and `:nullaway:buildWithNullAway` passes.
- **Something to know:** today `doTest()` stops at the first mismatched marker. If both tests go red, the report shows one mismatch per test, and another run is needed to see the next. The repository's test instructions already accept that.

I don't have anything else to propose.
