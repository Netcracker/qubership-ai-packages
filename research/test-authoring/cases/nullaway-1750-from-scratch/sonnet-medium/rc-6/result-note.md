**Message for the author of #1750**

I added four tests to `nullaway/src/test/java/com/uber/nullaway/FrameworkTests.java`, next to `springValueFieldTest`. All four pass on this commit. The red run on `HEAD~1` was done in a throwaway worktree, so production code here is untouched. I did not commit and did not run `buildWithNullAway`.

**The rule the bug broke:** a `@Value("#{...}")` field is treated as possibly uninitialized only when `null` can be the expression's value. `null` as an operand of `==` or `!=` doesn't count.

**What I added:** one test per operand form. Each puts a silent field with a reporting field in one source, and the two fields differ only in whether `null` is a branch value.
- `springValueNotEqualsNullOnRightIsNotAPossibleNullValue` covers `someBean != null ? …`.
- `springValueEqualsNullOnRightIsNotAPossibleNullValue` covers `someBean == null ? …`.
- `springValueNotEqualsNullOnLeftIsNotAPossibleNullValue` covers `null != someBean ? …`.
- `springValueEqualsNullOnLeftIsNotAPossibleNullValue` covers `null == someBean ? …`.
- The reporting field in each test has `null` as a branch value, in the true or the false branch. It still gets "field not initialized". That guards against over-stripping.
- I added a small `springValueHelper()` that supplies the `@Value` stub. The existing test keeps its inline copy.

**Why four tests and not one:** the compilation harness stops at the first mismatch and names it only by line ("Saw unexpected error on line 5"). Cases sharing one source would hide each other, so each operand form has its own test.

**Red on base:** with `FrameworkTests.java` copied onto `HEAD~1`, all four fail with `@NonNull field '…' not initialized` on the silent field. That is the reported symptom.

**Proposed, not done:**
- **Existing tests:** `springValueFieldTest` still has its own inline `Value` stub. I could switch it to `springValueHelper()`, but I left it alone.
- **Not covered:**
  - Spacing variants such as `!=null`. The regex's `\s*` handles them, but I judged them implementation detail rather than a specification partition.
  - A `null` comparison inside a `${prop:#{…}}` default.
  - Expressions that mix a comparison and a bare `null` outside a ternary, for example `#{a == null ? 'x' : b} + null`.
- **Stack line:** no stack line for `AGENTS.md`/`CLAUDE.md` is proposed. The harness behaviour above is covered by the references and a run.
