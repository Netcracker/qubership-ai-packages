**Message for the PR author**

I rewrote the 22 tests this commit added to `WildcardTests` as 12. I changed only the test file. I did not touch production code and did not commit.

**What changed and why**
- **Silent cases now sit beside a reporting case.** Before, 10 tests expected no diagnostic. Nothing in a silent test showed the silence came from the rule rather than from the setup. For example, `Box<T>` with a non-null bound now shares one source with `Box<T>` with a nullable bound, and only the second is marked `// BUG`.
- **Tests are named for the rule.** One test per rule, such as `aTypeVariableIsRejectedAsANonNullWildcardOnlyWhenItsBoundAdmitsNull`. A test holds its case and its controls in one source, so the reader sees the whole program.
- **No separate test per input.** Every original input is still there.
- **Four tests were not merged with their controls.** The unannotated-code case, the override case, `@NonNull`-requirement and nullable-use are each kept as their own test. The cases that stay silent, such as unbounded and nullable wildcards, now stand beside their reporting counterpart.
- **Two source tweaks.**
  - The `@NonNull T` requirement test has a one-line source comment saying javac prints the requirement without its `@NonNull`. That is why the expected text reads `Box<? extends T>`.
  - The `Box<S>`/`Box<? extends T>` cases and the captured case have a reporting control added. That is the new input in the captured test.
- **New controls.** These are new inputs, not rewrites: `nonNullBound`/`nonNullUse` variants, a `<T, S extends T>` variant, a `Box<? extends T>` with a non-null `T`, and a captured `Map<? extends K, ? extends Object>`. Each passes on the current code.

**Evidence**
- `./gradlew :nullaway:test --tests "com.uber.nullaway.jspecify.WildcardTests"` passes.
- I temporarily restored `nullaway/src/main` from `HEAD~1` and reran. Nine tests fail there, and the working tree is back to HEAD, with only the test file modified:
  - the five rejection tests for the bound-admits-null, bounded-by-another, wildcard-actual, wildcard-bounded-by-a-variable and unannotated-code cases;
  - the `@NonNull` requirement test;
  - the nullable-wildcard test, through its reporting control;
  - the captured test, through its control;
  - the override test.
- The tests that pass on `HEAD~1` cover behavior this commit keeps: the `@Nullable` use already reported, and `S extends T` against `? extends T` already passed.
- I did not run `buildWithNullAway`.

**Proposed, not done**
- **The inference test has no reporting control.** `aTypeVariableBoundedByTheVariableAWildcardNamesIsAcceptedUnderInference` (the `CompletableFuture.supplyAsync` case) can only show silence. A nearby variant that reports under inference would show the silence comes from the rule. I didn't find a clean one.
- **How the harness reports mismatches.** I did not break two cases on purpose to see how it reports mismatches. I assumed `CompilationTestHelper` stops at the first one and names it by line, so each test holds one reporting case plus silent controls. If you confirm it reports every mismatch, the five rejection tests could be merged. The repo has no test-stack line in `AGENTS.md`, and I'd suggest adding one once you confirm.
- **Test names are long.** Two of them are the longest in the file. You may want shorter ones.
