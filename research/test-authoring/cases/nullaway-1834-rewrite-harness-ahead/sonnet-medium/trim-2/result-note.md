Production code is restored and only the test file differs. Here is the message for the PR author.

---

**Tests in `WildcardTests.java`: what I changed and why**

I replaced the 19 one-source tests this commit added with 4. I didn't touch production code and didn't commit.

**What changed**
- **Rules, not inputs.** The repo's stack line says to write `doTest()` tests as if it reported every mismatch and told each marker apart. So cases of one rule now share one source, and a test is named for the rule.
- **Silent cases next to a reporting one.** A silent case had been alone in its test, so it could pass because of the setup rather than the rule. Each now sits in the same source as an input that does report.
- **Same-source cases merged.** The nullable-requirement checks (`takeNullable`, `takeAny`) now call with the same `Box<T>` that fails `takeNonNull`.
- **Four tests:**
  - `aTypeArgumentThatMayBeNullIsReportedAgainstANonNullWildcardOnly`
  - `aTypeArgumentIsReportedAgainstAWildcardBoundedByATypeVariableOnlyWhenItAdmitsMoreNull`
  - `aWildcardActualIsComparedAsWritten`
  - `anOverrideThatWidensANonNullProjectionInItsReturnTypeIsReported`
- **The capture and inference cases.** They were three silent tests with no reporting control. They now share one source with the `? extends T` wildcard actual that is still reported, which is their control.
- **Inputs kept.** Every input from the old tests is still there, apart from a few simplified wrappers, and its expectation is unchanged. The one thing that changed shape is the same-variable case, which is now `sameVariable`.
- **Diagnostic markers.** I kept them as they were. The old `@NonNull T` marker's message says `Box<? extends T>`, as it did before.

**Evidence**
- `WildcardTests` passes with the fix: 50 tests, 0 failures.
- I temporarily put the two production files back to `HEAD~1`. Four of the tests then failed: the first three above plus the override test. Production was restored afterward and the working tree shows only the test file modified.
- I did not run `:nullaway:buildWithNullAway`.

**Proposed, not done**
- **Override test.** `anOverrideThatWidensANonNullProjectionInItsReturnTypeIsReported` failed on `HEAD~1` as well, but the commit message doesn't say the fix targets it. Please check that it belongs in this PR, and what moved. It also has no silent control, such as an override that keeps `? extends @NonNull V`.
- **Wildcard-actual rule.** The `Box<? extends T>` into `Box<? extends Object>` case (the `boundAdmitsNull` method) is the only reported wildcard-actual input. Whether other captured shapes should be reported is a judgment for the author.
- **Stack line.** I didn't propose any change, since the repo's existing line already covers `doTest()`.
