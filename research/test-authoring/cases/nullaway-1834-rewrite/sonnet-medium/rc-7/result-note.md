I rewrote the tests that commit d55c150 added to `WildcardTests.java`. I left production code untouched and didn't commit.

On the fixed code, `WildcardTests` passes (58 tests). I also ran it with `nullaway/src/main` from HEAD~1. There, seven of the reporting tests fail, each with "Did not see an error". The two tests with a nullable written on a type-variable use stay green on the base, so they guard behavior that was already correct. I put `nullaway/src/main` back afterwards. I did not run `buildWithNullAway`, since only test sources changed.

**What I changed and why**
- **Joined silent inputs to the input that reports.** The commit had 20 tests, and many were an input that must stay silent sitting alone. Under the skill, a silent input needs a nearest control that reports, in the same source. I merged 13 of them into 4 tests:
  - A type variable is rejected where a non-null wildcard is required only when its bound admits null. It covers `T extends @Nullable Object` (reports), plain `<T>`, a nullable wildcard and `Box<?>` (all silent).
  - A `@Nullable` written on a type-variable use is rejected for a non-null wildcard. The controls are the nullable wildcard and `@NonNull T`.
  - A `@Nullable` written on a type-variable use is rejected for `? extends T`. The control is bare `T` into `? extends T`.
  - A type variable that admits null is rejected for a wildcard bounded by one that doesn't. The controls are `S extends T` with `T` nullable and with `T` non-null.
- **Kept the standalone tests.** The reporting tests that had no silent counterpart are unchanged apart from their names. No input or outcome was dropped.
- **Renamed tests to say the rule.** They now read "X is rejected where Y is required" instead of "Fails/Meets", and the joined ones carry the rule they establish.
- **Added a source comment on one expected message.** It sits on the `? extends @NonNull T` requirement, whose diagnostic prints `Box<? extends T>`. Without the comment, a reader would "correct" the expected text. The harness has no message slot, so a source comment is the only place for it.
- **Why the cases are grouped by reporting input.** The Error Prone harness checks one marker at a time and stops at the first failing one. I broke three markers in one source on purpose: only the first was named, as `Did not see an error on line 9 matching ALPHA`. So several independent reporting cases can't share a source, and each got its own test.

**Proposed, not done**
- **Controls for the three silent inference and capture tests.** `aTypeVariableMeetsAWildcardBoundedByThatSameTypeVariableUnderInference`, `aCapturedTypeArgumentMeetsANullnessAnnotatedTypeVariableRequirement` and `aCapturedTypeArgumentMeetsABareTypeVariableRequirement` have no reporting control in their source. I tried `? extends V` into `? extends @NonNull V`, and `supplyAsync(() -> load())` into `CompletableFuture<? extends Object>`. Neither reports on HEAD or on the base. If you know an input that reports, add it to each source. Until then these tests could also pass because the setup is silent.
- **Check `anOverrideThatWidensANonNullProjectionInItsReturnTypeIsReported`.** It is red on the base, so it covers the change. Its rule is the override check rather than the containment check, so you may want it in the override tests.

**For you, apart from the PR text:** the harness stops at the first mismatch and names it by line and expected text. `AGENTS.md` and `CLAUDE.md` don't record that, so I'd propose a stack-line entry for it. I haven't touched either file and will only edit them if you agree.
