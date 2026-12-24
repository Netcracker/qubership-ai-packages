Done: all runs are finished, the self-check passes, and only the test file is modified. The message for the pull request author follows.

---

I rewrote the tests this commit added to `WildcardTests.java`. Production code is unchanged and nothing is committed.

**What changed**

- **20 tests became 13.** Every original input is still there with the same expected result. The diff is +82 −183.
- **Each changed behaviour now sits beside a silent counterpart in the same source.** Before, many were separate near-identical classes, so you had to compare two tests to see what decided the report.
- **I didn't merge further.** The test harness stops at the first mismatch and identifies it only by line number. With two expected diagnostics missing, it reported only the first, so putting all the cases in one source would hide failures.
- **I added 5 silent inputs** where a report had no close counterpart:
  - a `@NullMarked` holder next to the `@NullUnmarked` one;
  - `S extends T` with a non-null `T`;
  - `Box<? extends T>` with a non-null `T`;
  - `Box<@NonNull T>` passed to `? extends @NonNull T`;
  - an override returning `List<@NonNull V>`.
- **The override test now matches more of the diagnostic**, including both types, not only `mismatched type parameter nullability`.
- **One comment added:** the diagnostic for `? extends @NonNull T` prints it as `? extends T`.

**Verification**

- `./gradlew :nullaway:test` and `:nullaway:buildWithNullAway` pass.
- Against the pre-fix production code, 7 tests fail, one for each changed behaviour. With the expected-diagnostic lines removed from the new tests, only the two reports that already existed before the fix remain, so the added silent inputs were silent then too.
- I broke parts of the fix one at a time in a scratch clone, running `WildcardTests` each time, and every change was caught:

| Broken part | Failing tests |
| --- | --- |
| Captured-type exemption removed | 1 |
| `admitsNull(lhsBound)` removed | 5 (including 3 older tests) |
| Nullness check for type-variable requirements disabled | 3 |
| Declared-bound substitution disabled | 4 |
| Type-variable requirements treated like concrete ones | 4 |
| `@NonNull` no longer counted as an annotation | 3 |

**Proposed, not done**

- **Library-model bounds are untested.** The commit message says a model that makes a type variable's bound nullable now counts, but no added test covers it, and I didn't probe it. I'd add a report case with a silent counterpart.
- **`? extends @Nullable T` as the requirement is untested.** A `Box<T>` passed there should stay silent.
- **The diagnostic is confusing** for `@NonNull` requirements: `Box<T> cannot be converted to Box<? extends T>`. A wildcard actual gives the even odder `Box<? extends T> cannot be converted to Box<? extends T>`. Keeping `@NonNull` in the printed type would be a production change.

---

Separately, for you: the repository instructions don't record how this harness reports failures. If you want it written down, I'd add this line to `CLAUDE.md` and `AGENTS.md`: "Tests: JUnit 4; Error Prone `CompilationTestHelper` stops at the first diagnostic mismatch and names it by line number."
