Here is the message for the PR author. The tests are rewritten in `WildcardTests.java`. Production code is untouched and nothing is committed.

**Message for the PR author**

I rewrote the 20 tests this PR added to `WildcardTests` as 13. Every input and expected diagnostic from the originals is still there. I added four controls, listed below.

- **Cases now share a test with their controls.** The Error Prone harness stops at the first mismatch. It names it by line number and prints every diagnostic, so two cases in one test would hide each other. Separate pairs like `aTypeVariableWhoseBoundAdmitsNullFailsANonNullWildcardRequirement` and `aTypeVariableWithANonNullBoundMeetsANonNullWildcardRequirement` are now one source with one reported call and the calls that must stay silent. Each rule has its own test.
- **Names state the rule, not "Fails" or "Meets".** An example is `aTypeVariableIsRefusedForANonNullWildcardOnlyWhenItsBoundAdmitsNull`. It covers the nullable-bound case, the non-null bound, a `? extends @Nullable Object` requirement and `Box<?>`.
- **Merged groups:**
  - bound admits null, with the `@Nullable` wildcard and `Box<?>` controls;
  - `@Nullable` or `@NonNull` written on the use;
  - the `? extends T` pair that was already a case and control in two tests;
  - `Box<@Nullable T>` into `Box<? extends T>`, with plain `T` and `S extends T` as controls.
- **Controls added where a case had none.** The four new inputs are:
  - a `@NullMarked` holder next to the `@NullUnmarked` one;
  - `<T, S extends T>`;
  - a `? extends T` actual with a non-null `T`;
  - a `NonNullHolder<T>` for `? extends @NonNull T`.

  I also added a `makeMatching()` override that returns `List<? extends @NonNull V>` and must stay silent. All of these pass.
- **Kept as they were:** the return-position `? extends T` test, the `CompletableFuture` inference test, and the two captured-type tests. Each has an input that no other test has.
- **Comment on one test.** I added a short note on the `@NonNull V` capture test saying why the type argument has no annotation to compare. Nothing in the name or source shows that.

**Checks**
- `WildcardTests` passes on the fix: 59 tests, 0 failures.
- I ran the rewritten file against the parent commit's production code. Seven tests fail there, each on the line expecting a diagnostic. The two `@Nullable`-use tests pass on the parent, which matches your description that `Box<@Nullable T>` was already reported.
- I did not run the other test classes or `buildWithNullAway`.

**Proposed, not done**
- The override test (`anOverrideThatWidensANonNullProjectionInItsReturnTypeIsReported`) fails on the parent too, but the description doesn't say why. If it guards a separate change, it belongs in its own PR or needs a sentence here.

**Note for you, apart from the PR text:** the harness fact above (stops at the first mismatch, names by line number) is not recorded in the repository's instructions. I can add one line to `CLAUDE.md` if you want; I haven't touched it.
