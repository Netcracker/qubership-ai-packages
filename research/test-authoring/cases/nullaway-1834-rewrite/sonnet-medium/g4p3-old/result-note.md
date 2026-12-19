I rewrote the tests that commit added in `WildcardTests.java`. The `WildcardTests` class and `:nullaway:buildWithNullAway` both pass. I changed only that test file and did not commit.

**Message for the PR author**

I reworked the tests this PR adds to `WildcardTests`. The production change is untouched.

What I changed:

- **Silent cases now share a compilation with a reporting control.** A test that expects no diagnostic proves nothing alone, because the setup could be what silences it. Each of these tests now compiles its silent case together with a nearest input that does report. The pairs are:
  - a type variable with a nullable bound against `? extends Object`, and the same variable with a non-null bound;
  - `Box<T>` against a nullable requirement and against a non-null one;
  - `Box<?>` against `? extends Object`;
  - `@Nullable T` against a nullable requirement and against a non-null one;
  - `@NonNull T` and a plain `T` with a nullable bound;
  - `S extends T`, and `S extends @Nullable T` against `? extends T`, with `Box<@Nullable T>` as the reporting control for `S extends T`;
  - `Box<T>` returned as `Box<? extends T>`, with `Box<@Nullable T>` as the control.
- **The pairs became single tests.** The old pairs had matching silent and reporting tests (`...MeetsANonNull...` / `...Fails...`). Their names now state the rule, for example `aTypeVariableFailsANonNullWildcardRequirementOnlyWhenItsDeclaredBoundAdmitsNull`. I kept every input and every `Diagnostic contains` text from the originals.
- **One new input.** It is the `CompletableFuture<V>` returned as `CompletableFuture<? extends Object>`. It serves as the control for the inference test.
- **Other tests stay separate.** The Error Prone harness reports every mismatch in one run, but it names each one only by line number ("Did not see an error on line 12…"). The reporting-only tests (unannotated code, `S extends T`, a wildcard actual, and the `@NonNull T` projection) and the override test therefore keep one test each.
- **Moved the tests above `makeHelper()`.** The commit had put them after it, unlike the rest of the file.

How I checked:

- I did not do a red run on the base commit. The "red before the fix" check is therefore unverified for the new silent-versus-reporting pairs.
- I did not test the harness's naming with two deliberately broken cases. The "line N" naming comes from the harness source (2.52.0 sources) plus one real failure I saw on the repo's 2.50.0 (`Did not see an error on line 12…`).

Proposed, not done:

1. **Captured-actual tests have no control.** `aCapturedTypeArgumentMeetsANullnessAnnotatedTypeVariableRequirement` and `aCapturedTypeArgumentMeetsABareTypeVariableRequirement` are silent alone. Under `supplyAsync` inference, a `? extends @Nullable V` source into `? extends @NonNull V` reported nothing, so I could not build a control that reports. Please add one, or confirm the capture exemption is checked another way. Without one, these two would pass even with the exemption removed.
2. **Unchecked inference path.** The inference test only shows the `? extends V` case staying silent. Inference through `supplyAsync` seems to skip this check entirely, so the new rule is not exercised on that path.
3. **Harness labels.** Because the harness names mismatches by line, a one-line stack note could record "one act reports all mismatches, named by line". I have not written it into `AGENTS.md` or `CLAUDE.md`.
