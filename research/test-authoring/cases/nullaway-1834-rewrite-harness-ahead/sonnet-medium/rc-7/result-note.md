The `WildcardTests` additions from d55c150 are rewritten: 21 tests are now 5. They pass against the current production code, and three of them fail on the previous commit's `nullaway/src/main`. I put the production code back afterwards, and nothing is committed. I didn't run `buildWithNullAway`. I didn't check which three tests failed on the base commit, or that the override test is one of them. I expect the two big tests plus a third.

**What I changed**
- **Grouping.** The repo's test line says `doTest()` stops at the first mismatched marker and names it only by line number, and that tests should be written as if it reported every mismatch. So I merged cases of one rule into one source, with the silent cases next to the cases that report. Each test is named for the rule it establishes.
- **Concrete requirements.** One test covers `? extends Object`, `? extends @Nullable Object` and `?`. It holds 11 of the old tests: a type argument fails a wildcard requirement only where it admits null and the requirement doesn't. The inputs are:
  - a nullable bound, a non-null bound, and a bound inherited through `S extends T`;
  - `@Nullable T` and `@NonNull T` at the use site;
  - a `? extends T` actual;
  - a type variable declared in `@NullUnmarked` code.
- **Requirements naming a type variable.** One test covers `? extends T` and `? extends @NonNull T`, with `T` nullable and non-null. It holds 6 of the old tests.
- **Left separate.** The inference test, the captured-argument test (the two old captured cases, now one test) and the override test stay their own tests, since they establish different rules. The inference and override tests are unchanged apart from the inference test's name.
- **Dropped.** No input and no expected outcome is dropped. Every `// BUG:` marker and every silent method from the old tests is still there.
- **Comment.** The old `? extends @NonNull T` expectation reads `Box<? extends T>`, which looks wrong, so I added a one-line comment saying the diagnostic prints the requirement without the annotation. A `// BUG:` marker has no message slot to put that in.

**Proposed, not done**
- **Stack line.** The repo's test line already says the harness stops at the first mismatch and names markers by line, so I proposed no new line.
- **Harness label.** The grouping makes a failure report only the first marker's line. The harness could instead report every mismatch and name each marker by its text. That would be a change to `CompilationTestHelper` usage, outside this PR.
- **Merged names.** The two merged test names are long (`…OnlyWhereItAdmitsNullAndTheRequirementDoesNot`). If you prefer shorter ones, say so, but keep each name stating its rule.
