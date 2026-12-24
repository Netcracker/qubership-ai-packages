The 19 tests the commit added to `WildcardTests.java` are now 13. I didn't touch production code and didn't commit. All 59 tests in `WildcardTests` pass on HEAD (`./gradlew :nullaway:test --tests "com.uber.nullaway.jspecify.WildcardTests"`). I did not run `buildWithNullAway`.

I also copied the rewritten file onto the parent commit in a scratch worktree, since removed. There 7 tests failed, each with "Did not see an error on line N matching …", which is the silence the commit describes. The other 6 tests only assert silence and stayed green on the base commit. Two of those are the captured-argument tests and one is the inference test.

**What I changed and why**
- **Cases now sit next to their controls.** The old tests put each reported input in one source and its silent counterpart in another. A silent test only means something if the matching report fires on the same setup, so each rule now has its reported input and its silent inputs in one source. One compile checks them all, and the harness checks every `// BUG:` marker and every unmarked line.
  - `aTypeVariableIsReportedAgainstANonNullWildcardOnlyWhenItsBoundAdmitsNull` replaces four tests: a nullable-bound variable against a non-null wildcard, a non-null-bound variable against it, and a nullable-bound variable against a nullable wildcard and against an unbounded wildcard.
  - `aNullnessAnnotationOnATypeVariableUseIsComparedAsWritten` replaces three tests: `@Nullable T`, `@NonNull T`, and `@Nullable T` against a nullable wildcard.
  - The `? extends T` rule is split into two tests, one for a nullable use of `T` and one for `S extends @Nullable T` where `T` is non-null. Each is still one case, reported on its own line.
- **Added controls for reports that had none.**
  - The unannotated-code report now has a marked-code `Holder<T>` beside it.
  - The `S extends T` report has a non-null `T` version.
  - The `? extends T` actual has a non-null `T` version.
  - The `? extends @NonNull T` requirement has the plain `? extends T` requirement beside it.
  - The override widening has a matching override beside it.
- **Names.** Each name states the scenario and outcome, and the grouped ones state the condition that decides it ("…only when its bound admits null").
- **The odd-looking expected message.** For the `? extends @NonNull T` requirement the diagnostic reads `Box<? extends T>`, without the annotation. A reader would "fix" that, so there is a one-line source comment above the marker saying the diagnostic prints the requirement without its `@NonNull`. The harness has no message slot, so a comment in the source was the nearest place.
- **Inputs kept.** Every input from the original 19 tests is still there, with the same outcome.
- **Left alone.** The inference test and the two captured-argument tests stay as separate tests because they only assert silence. They have no matching report to sit beside.

**What I propose and did not do**
- **A case that needs its own test.** The harness stops at the first mismatch and names it only by line number. I confirmed that on the base-commit run above. So a second reported case of the same rule has to be a separate test, which is why the `? extends T` rule is two tests.
- **A stack line for the repo's instructions.** Something like "Tests: JUnit 4, `CompilationTestHelper` source markers; one compile stops at the first mismatch and names it by line number". I did not add it. Say if you want it, and where it should go.
- **A source for the inference test.** The inference test (`CompletableFuture.supplyAsync`) never failed on the base commit, so it only shows the new check doesn't break that case. If you have a diff that would turn it red, that is its true control.
