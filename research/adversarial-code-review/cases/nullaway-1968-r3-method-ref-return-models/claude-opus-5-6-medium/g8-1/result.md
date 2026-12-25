# Review: Apply conditional library return models to method references

Result: REQUEST_CHANGES (2 major, 7 minor, 3 nit)
Revision: 5ba2b547cecb789fbd8371e37205edfdbba9fa03...2ad2feed93c5e583a46690ed3ca775cd94ee6056
Not checked:
- The text of issues #1808 and #1986 and the project wiki could not be read. I did not check whether the change resolves the original report, or whether the wiki's pages on library models still hold.
- The tests ran only on the default JDK and Error Prone version, so behavior on the other supported versions was not checked.

At the head, the full `:nullaway:test` suite and `buildWithNullAway` pass. Diff coverage is 153 of 156 changed lines, and 54 of 61 mutants were killed. The mutation run used the cached PIT 1.30.2, because the pinned 1.30.0 is not available offline.

## Main problems

1. The `nullImpliesNullParameters` Javadoc promises more for method references than the hint decides (minor): it says without limits that interface parameter types stand in for the call arguments. The hint ignores type arguments outside JSpecify mode and leaves type variables with a nullable bound unresolved. Findings F3, F5.
2. `getOrDefault` references do not follow the rule for map values that direct calls use (minor): direct calls take the map value as non-null outside JSpecify mode and for a raw map, so the default decides. The reference hint is skipped or left unknown in both cases. Findings F4, F18.

## Findings

Paths are below `nullaway/src/main/java/com/uber/nullaway/`.

- **F1 major** `handlers/LibraryModelsHandler.java:257`: Outside JSpecify mode, `Lists.transform(objects, String.class::cast)` is now rejected, because the hook reads the functional interface parameter's raw annotation and ignores library models of that parameter.
- **F2 major** `generics/GenericsChecks.java:1908`: In JSpecify mode, a reference to any two-parameter `getOrDefault` on a `Map` subtype ignores the return nullness that method declares. Overloads and overrides that never return null are now rejected.
- **F3 minor** `generics/GenericsUtils.java:535`: A modeled method reference is still rejected where its determining input is a type variable with a nullable bound. The equivalent lambda passes, and the `nullImpliesNullParameters` Javadoc promises the model applies.
- **F4 minor, pre-existing** `generics/GenericsChecks.java:1908`: Outside JSpecify mode, `map::getOrDefault` with a `@Nullable` default is accepted as returning non-null, although the lambda is reported.
- **F5 minor** `LibraryModels.java:112`: The `nullImpliesNullParameters` Javadoc does not say that generic nullness of the functional interface counts only in JSpecify mode.
- **F6 minor** (commit messages): They do not say that references such as `String.class::cast` that compiled cleanly are now reported when the interface parameter is `@Nullable` and the return is not.
- **F7 minor** `generics/GenericsChecks.java:3925`: The `getTypeNullnessHint` Javadoc says wildcards use their effective upper bound, but they do so only when `HandleWildcardGenerics` is enabled.
- **F8 minor** `ResolvedMethodReference.java:8`: `ResolvedMethodReference` does not say when `qualifierType` is null.
- **F9 minor** `generics/GenericsUtils.java:54`: No test covers a `getOrDefault` receiver whose class extends a raw `Map`, and `diff-coverage: ignore` comments mark that reachable branch as an exception.
- **F10 minor** `handlers/LibraryModelsHandler.java:251`: No test references a method whose library model lists more than one determining parameter.
- **F18 minor, pre-existing** `generics/GenericsChecks.java:3676`: With `JSpecifyExperimental`, `m::getOrDefault` on a raw `Map` is rejected as returning `@Nullable`, although the direct call and the lambda are accepted.
- **F11 nit** `handlers/LibraryModelsHandler.java:225`: The `onMethodReferenceReturnNullnessHint` Javadoc names only a "declaration-level" `@Nullable`, but a type-use `@Nullable` on the parameter also produces `HINT_NULLABLE` in every mode.
- **F12 nit** `NullAway.java:1392`: In JSpecify mode, `checkOverriding` now resolves the same method reference twice and looks up its functional interface type once more.
- **F13 nit** `ResolvedMethodReference.java:15`: Nothing reads the `functionalInterfaceMethod` component of `ResolvedMethodReference`; remove it.

## Older than this change

These also fail at the base and do not affect the result.

- **F14 major, pre-existing** `NullAway.java:1400`: In JSpecify mode, `b::get` on a `Box<@Nullable String>` is accepted where the interface returns non-null, because the override check ignores the referenced method's substituted return type. Follow-up issue: not filed.
- **F15 major, pre-existing** `handlers/contract/ContractHandler.java:206`: A `@Contract("!null -> !null")` reference passed as a Guava `Function` is rejected outside JSpecify mode, because `ContractHandler` ignores library models of the interface parameter. Follow-up issue: not filed.
- **F16 major, pre-existing** `generics/GenericsChecks.java:1899`: The override check, generic inference, and the contract handler each compute a method reference's return nullness from different inputs, so a reference and its lambda can get different verdicts. Follow-up issue: not filed.
- **F17 minor, pre-existing** `generics/GenericsUtils.java:534`: Generic inference reads a method reference's return nullness from type-use annotations only. `run(C::decl, "a")` is rejected where `decl` has a declaration `@Nullable`, although the lambda passes. Follow-up issue: not filed.

This review ran on a local range, so there is no tracker to file follow-up issues for F14–F17 in.

The ledger has the evidence, reproducers, proposed solutions and acceptance checks for every finding. The worktrees created for the review are removed, and the checkout is unchanged.

- `/var/tmp/eval-247/tmp/tmp.QofF2s4KPG/cache/adversarial-code-review/local-repo-2ad2feed/round-1-2ad2feed/review.json`
- `/var/tmp/eval-247/tmp/tmp.QofF2s4KPG/cache/adversarial-code-review/local-repo-2ad2feed/round-1-2ad2feed/ledger.md`
