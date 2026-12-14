I rewrote the 19 tests the commit added to `WildcardTests.java` as 10. No production code changed and nothing is committed. All 56 tests in the class pass. On the parent commit, 7 of the 10 fail, each with "Did not see an error on line N matching …", so those tests catch the original silence. The other 3 don't depend on the fix, because they cover behavior the parent already had.

**What I changed and why**

- **One test per reported case, with its silent inputs inside it.** Every old test that expected no diagnostic ran with nothing reporting beside it, so silence could have come from the setup. Each such input now sits in the same source as a case that does report, and differs from it in one respect. For example, `Box<T>` with a nullable bound is reported and with a non-null bound is not, and `? extends Object` is reported while `? extends @Nullable Object` and `?` are not. The report cases are `Box<@Nullable T>` against a non-null wildcard, `S extends T`, and a `Box<? extends T>` actual.
- **No two reporting cases share a test.** The Error Prone harness here stops at the first mismatch. I broke three expectations in one source and the failure named only line 15. Reporting cases that shared a source would have hidden each other.
- **Names state the rule and the outcome.** Old names like `…FailsANonNullWildcardRequirement` and `…MeetsAWildcardBoundedBy…` described one input each. New names read like `aTypeVariableWhoseBoundAdmitsNullIsRefusedOnlyByANonNullWildcard`. There are no comments above the tests.
- **Every input and outcome from the old tests is kept.** Three tests got an added silent control that I had not seen asserted before: a `@NullMarked` holder beside the `@NullUnmarked` one, `<T, S extends T>`, and a non-null `T` with a `Box<? extends T>` actual. Two controls are new reporting inputs. A nullable `? extends @Nullable V` map returned as `? extends V`, which is reported, now accompanies the captured and inferred silent inputs. A `Box<T>` passed to a `? extends T` parameter, which is not reported, is the control for the `@NonNull T` requirement.
- **The captured, bare-`V`, `@NonNull V` and CompletableFuture-inference tests became one test.** They share that reporting control in a single act.
- **The override-widening test is unchanged.**

**Proposed, not done**

- **The inference case has no reporting control of its own.** I tried `? extends Object` and `? extends @NonNull V` as controls on `supplyAsync(() -> load())`, and neither is reported. It stays silent beside the captured-actual control. If inference through `supplyAsync` should be reported, that is a separate gap in the check.
- **A stack line for `AGENTS.md`.** I'd suggest "Tests: JUnit 4 engine; `CompilationTestHelper` reports only the first mismatch, by line number." I haven't added it to `AGENTS.md` because you haven't agreed to it.
- **`buildWithNullAway` was not run.** Only the test file changed, so I ran just the `WildcardTests` class and the formatter.
