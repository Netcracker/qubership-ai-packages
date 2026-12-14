I rewrote the 20 tests the last commit added to `WildcardTests.java` as 3 tests, one per rule. Production code is untouched and nothing is committed. All three pass on the fix and fail on the base commit, and `./gradlew :nullaway:buildWithNullAway` passes.

---

**Message for the PR author**

**What I changed in the tests**

The commit added 20 tests, one input each, with a copy of the same `Box` setup in every one. Our `CLAUDE.md` says to keep the cases of one rule in one source. So I grouped the inputs by the rule they check, and each case now sits in the same source as the inputs that show what it is being compared against.

To sort the inputs, I ran your 20 tests against the base-commit production code. Seven failed there: these are the inputs your fix changes. The other thirteen passed there too, so they are either nearby inputs that show the report depends on the condition, or guards on behaviour the fix was meant to keep.

1. **`aTypeArgumentMeetsANonNullWildcardRequirementOnlyWhenItExcludesNull`** checks a requirement of `Box<? extends Object>`.
   - Reported, all new with this fix:
     - a bound that admits null;
     - a variable bounded by such a variable;
     - `? extends T`;
     - a variable declared in unannotated code.
   - Inputs that already behaved the same before the fix, all silent except the first:
     - `@Nullable T` (reported);
     - a non-null bound;
     - `@NonNull T`;
     - the same `Box<T>` passed where `? extends @Nullable Object` or `?` is required.
2. **`aTypeArgumentMeetsAWildcardBoundedByATypeVariableOnlyWhenItAdmitsNullNoMoreThanThatVariable`** checks a requirement of `? extends T`.
   - Reported, new with this fix:
     - `S extends @Nullable T` where T is non-null;
     - `Box<T>` passed where `? extends @NonNull T` is required.
   - Inputs that already behaved the same before the fix, all silent except the first:
     - `@Nullable T` (reported);
     - the same variable;
     - `S extends T` under both kinds of bound;
     - the `CompletableFuture` inference case;
     - the two captured actuals.
3. **`anOverrideThatWidensANonNullProjectionInItsReturnTypeIsReported`** is unchanged, plus one new input. `kept()` overrides with `List<@NonNull V>` and is silent, on the fix and on the base commit. It shows the report comes from the widening and not from the override itself.

No input from your tests was dropped and no expected result changed. The only changes inside the sources are names:
- the method and class names now describe the input (`boundAdmitsNull`, `nullableUse`, `NonNullBound`, …), so a failure that points at a line is readable;
- the three captured/inference interfaces are merged into one `Loader<K, V>`;
- the no-argument `loadAll()` is renamed `loadEverything()` so it doesn't overload the other `loadAll`.

**Known cost:** `doTest()` stops at the first mismatch. On a regression, each test shows only its first broken line, and you need another run to see the next one. `CLAUDE.md` accepts that trade-off.

**What I propose and did not do**

- In the second test, `takeExtendsNonNullT(b)` expects the message to say `Box<? extends T>`, although the declared type is `Box<? extends @NonNull T>`. That is how javac prints it. A reader who doesn't know this may "fix" the expected string. `CompilationTestHelper` has no message slot to explain it, so either shorten the expected text to `Box<T> cannot be converted to`, or have the error message print the `@NonNull`.
- The second test's name is long. If you prefer, `aTypeArgumentMeetsAWildcardBoundedByATypeVariableOnlyWhenItAdmitsNoMoreNull` says the same thing.
