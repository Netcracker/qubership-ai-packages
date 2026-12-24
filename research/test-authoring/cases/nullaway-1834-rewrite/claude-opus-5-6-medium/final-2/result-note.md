I rewrote the 20 tests this commit added to `WildcardTests.java` as 12. Every original input and its expected outcome is still there. The production code is unchanged and nothing is committed.

**What changed and why**
- **Grouping:** `CompilationTestHelper` stops at the first mismatch. Each test that expects a diagnostic therefore has exactly one marked call, next to similar calls that must stay silent. Before, the two sat in separate copies of the same source, and a silent test proved nothing by itself.
- **Names:** each merged test is named for its rule, for example `aTypeVariableIsRejectedOnlyWhenItAdmitsNullAndTheWildcardDoesNot`.
- **Added inputs:** six reporting tests had no close silent counterpart, so I added one to each:

| Reported input | Silent counterpart added |
| --- | --- |
| `T` declared in `@NullUnmarked` code | the same declaration in `@NullMarked` code |
| `Box<S>`, `S extends T`, where `T` admits null | the same with a non-null `T` |
| `Box<? extends T>` where `T` admits null | the same with a non-null `T` |
| `Box<@Nullable T>` passed to `Box<? extends T>` | `Box<T>` |
| `Box<T>` passed to `Box<? extends @NonNull T>` | `Box<@NonNull T>` |
| override returning `List<V>` | override returning `List<@NonNull V>` |

- **Left alone:** the inference test and the two captured-argument tests are unchanged. They expect no diagnostic and have no reporting counterpart here.

**Checks**
- **Before the fix:** seven of the 12 tests fail, each because the expected diagnostic is missing. The same seven reported inputs failed in the original tests.
- **With the fix:** all `:nullaway:test` tests pass, apart from 22 skipped. `buildWithNullAway` and the format check pass too.
- **Breaking the fix on purpose:** I tried four separate breakages of `CheckIdenticalNullabilityVisitor`, and the new tests caught each one. None of them made the inference test fail, so I can't say what it protects beyond the other tests.

**Proposed, not done**
- **Remaining gap in the check:** the silence this commit fixes still occurs for captured arguments. With `V extends @Nullable Object`, this compiles clean before and after the fix:
  ```java
  Box<? extends V> load();
  default Box<? extends @NonNull V> pass() { return load(); }
  ```
  The same value passed as a parameter instead of returned by a call is reported. It follows from the capture exemption your commit message describes. I suggest naming this missed report in the PR description or a follow-up issue. I didn't add a test, because it would lock in the wrong result.

---

Separately, for you rather than the PR: I suggest adding this line to `AGENTS.md`: "Tests: JUnit 4; `CompilationTestHelper` stops at the first mismatch, naming a missing diagnostic by line number and expected text, and an unexpected one by line number plus a list of all diagnostics." Shall I add it?
