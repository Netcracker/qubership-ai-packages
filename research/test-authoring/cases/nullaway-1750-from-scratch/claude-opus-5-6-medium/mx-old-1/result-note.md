I added six tests for the fix, and they pass. While writing them I found that the fix also introduces a regression, which I left alone because you asked for no production changes. `:nullaway:test` and `:nullaway:buildWithNullAway` both pass, and nothing is committed.

One suggestion for you, separate from the message: with your agreement, I'd add this line to `AGENTS.md`: "`CompilationTestHelper` stops at the first mismatch, naming a missing diagnostic by its marker text and an unexpected one by line number, followed by the list of all diagnostics." I confirmed it with a run, and it's why each case has its own test.

---

**Message to the PR author**

I added six tests to `FrameworkTests`, next to `springValueFieldTest`. They cover the rule that a `null` used only as an `==` or `!=` operand doesn't make a `@Value` field possibly null, while a `null` the expression can return still does.

- **Operand forms:** there is one test each for `x != null`, `x == null`, `null != x` and `null == x`. The first uses the expression from your description.
- **No spaces:** `someBean!=null?…`
- **Two comparisons in one expression:** `a != null && b != null ? …`

Each test compiles one class with two fields. NullAway must stay silent on the first and report the second, whose expression makes the same comparison but can return `null`. All six fail on the previous `SpringHandler` with the false positive you describe, and pass with your change. They share a small helper, `checkSpringValueFields`.

**Regression to fix before merging:** these two fields were reported before the change and are now missed, although both expressions can return `null`:

```java
@Value("#{someBean != null ? '${app.name}' : null}") String f;
@Value("#{someBean != null ? {'a'} : null}") Object f;
```

`VALUE_NULL_SPEL_PATTERN` stops at the first `}`, so it never sees a `null` after a nested `${...}` or `{...}`. Before, the `null` in the comparison happened to trigger the report, and now it is stripped. The pattern needs to handle nested braces. I didn't add tests for these because they would fail today; both expressions should become tests along with the fix.

**Remaining false positive:** SpEL's word operators `eq` and `ne` still trigger the original problem, for example `#{someBean ne null ? someBean.value : 'default'}`. This was already the case before your change. I suggest extending `NULL_COMPARISON_PATTERN` to cover them, with a test for each, here or in a follow-up.
