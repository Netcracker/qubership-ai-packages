I added one test, `springValueFieldIsInitializedWhenSpelUsesNullOnlyInEqualityComparisons`, in `FrameworkTests.java` right after `springValueFieldTest`. I didn't touch production code or commit.

**What it covers.** The bug was that `null` used only as an `==`/`!=` operand made a `@Value` field look uninitialized. The test compiles one source with nine `@Value` fields:
- **Silent (six fields):** `!= null` on the right, `== null` on the right, `null !=` on the left, `null ==` on the left, `!=null` with no spaces, and a bare `#{someBean == null}`. Together they cover the four forms of `NULL_COMPARISON_PATTERN`, its whitespace handling, and a comparison with no ternary.
- **Still reported (three fields):** `null` as the then-branch, as the else-branch, and as the else-branch next to a `!= null` comparison. These show the fix doesn't hide a real `null` result.

Each field is checked on its own, and the harness lists every diagnostic by field name, so one test covers the whole rule. The expected values are written by hand from the SpEL semantics.

**Evidence.**
- **With the fix:** `./gradlew :nullaway:test --tests "com.uber.nullaway.FrameworkTests.springValue*"` passes.
- **On the base commit:** I ran the same test file in a scratch worktree of `HEAD~1`, which I've since removed. It fails with `Saw unexpected error on line 5` and lists a false positive for each of the six silent fields, so it catches the reported symptom.
- **Not run:** `buildWithNullAway`, since only a test file changed.

**Proposed, not done.**
- The silent fields share a stub `Value.java` copied from `springValueFieldTest`. I left the existing test alone rather than refactor it into a shared helper. Say if you want that.
- `containsNullSpELExpression` only strips `==`/`!=` operands. A null in `<=`, `?:` (Elvis) or `matches` isn't covered, because the spec for those is open. I didn't pin any behavior there.
- I'm not proposing a stack line for the repository instructions. The harness behavior I relied on (all mismatches reported, each named by its field and line) is easy to see by running it.
