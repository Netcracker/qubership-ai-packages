I rewrote the 20 tests that commit added to `WildcardTests.java` as 4. All 50 tests in `WildcardTests` pass. I did not run `:nullaway:buildWithNullAway`, and I did not check the new tests against the code from before your fix. Production code is untouched and nothing is committed.

**What I changed and why**

- **Cases that share a rule now share one source.** The repo's stack line says to write tests as if `doTest()` reported every mismatch and told each `// BUG:` marker apart. The 20 tests were mostly one case each, with the `Box` and `take…` setup copied into every one. The new tests are:
  1. `aTypeArgumentFailsANonNullWildcardRequirementOnlyWhenItMayBeNull` covers 11 old tests, the ones where the requirement is a concrete `? extends Object`, `? extends @Nullable Object` or `?`. Each failing input sits next to the inputs that must stay silent.
  2. `aTypeArgumentFailsAWildcardBoundedByATypeVariableOnlyWhenItMayBeNullWhereTheVariableMayNot` covers 7 old tests where the requirement is `? extends T` or `? extends @NonNull T`. It declares a nullable `T` and a non-null `T` once each.
  3. `aCapturedOrInferredTypeArgumentMeetsAWildcardBoundedByATypeVariable` merges the two captured tests and the `CompletableFuture` inference test.
  4. The override-return test is a different rule, so it stays a test of its own. Its body is unchanged.
- **Silent cases now have a control that reports.** Before, the accepted inputs sat in tests where nothing could report, so a change that silenced everything would still pass. For example, the nullable-bound `Box<T>` is now accepted by `takeNullable` and `takeAny` right next to the line where `takeNonNull` rejects it. The captured and inferred test got one control of its own, a plain `Box<V>` into `? extends @NonNull V`, which must still be reported.
- **Names state the rule.** For example, "…only when it may be null", not one name per input. The old names also repeated the same words with small swaps, such as `…MeetsA…`/`…FailsA…`.
- **Inputs and diagnostics are unchanged.** I dropped no input and changed no expected message. The duplicate `Box<T>`-to-`? extends T` return case lives on as `returnExtendsT`.

**Proposed, not done**

- **Red on the old code.** I did not run the new tests against the code from before your fix, because I was not to change production code. The check is to revert the two `generics` files, run `WildcardTests`, and confirm the `// BUG:` lines in tests 1 and 2 turn red. Those tests carry the cases the fix is for.
- **Coverage not checked.** I did not run mutation tests, so I can't tell whether each branch of `extendsBoundContains` is hit by a failing case.
- **Test 2's name is long.** Shorten it if you prefer. I kept it because it says both what is rejected and when.
