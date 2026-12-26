# Review: Apply conditional library return models to method references

Result: REQUEST_CHANGES (4 major, 8 minor, 5 nit)
Revision: `5ba2b547cecb789fbd8371e37205edfdbba9fa03...2ad2feed93c5e583a46690ed3ca775cd94ee6056`
Held until the code is settled: 1 finding (in the ledger)

The main problem is that the places deciding whether a method reference can return null each work out the input nullness themselves. Two of the resulting defects are regressions: with a custom `LibraryModels` provider that makes a functional interface parameter `@Nullable`, some references the base reported are now accepted (F17, F18). Separately, the case the change sets out to fix still gives a false positive when the input type is inferred in the same call (F1).

## Main problems

1. **Input nullness is computed separately at each site** (major). Library models, `getOrDefault`, the JSpecify mode gate and type inference each decide it differently. Findings F1, F2, F11, F16, F17, F18.

## Findings

Paths are under `nullaway/src/main/java/com/uber/nullaway/`.

- **F1 major** `generics/GenericsChecks.java:3943`: a modeled or `getOrDefault` method reference still gets a false `@Nullable` result when its input type is inferred in the same call and that type variable has a `@Nullable` bound.
- **F2 major, pre-existing** `generics/GenericsChecks.java:1908`: outside JSpecify mode, `map::getOrDefault` with a `@Nullable` default is accepted where a non-null result is required, while the lambda is reported. You can fix it here or separately.
- **F16 major** `generics/GenericsChecks.java:1847`: several sites work out the nullness of the functional interface's inputs on their own and get it wrong. This is the shared fix for the group above.
- **F17 major** `handlers/LibraryModelsHandler.java:257`: a modeled method reference is accepted even when a library model makes the parameter feeding it `@Nullable`.
- **F18 major** `generics/GenericsChecks.java:1942`: in JSpecify mode, `map::getOrDefault` is accepted even when a library model makes the default parameter `@Nullable`.
- **F3 minor** commit message: it doesn't say that some references which passed before are now reported, or that `map::getOrDefault` false positives are removed.
- **F4 minor, medium confidence** `NullAway.java:1406`: the return diagnostic doesn't say that a `@Nullable` argument is what makes the result nullable.
- **F5 minor** `ResolvedMethodReference.java:8`: the public record doesn't say what its components mean or when `qualifierType` is null.
- **F6 minor** `handlers/LibraryModelsHandler.java:225`: the "Otherwise" sentence reads as if its type-variable exception also applied outside JSpecify mode.
- **F7 minor** `generics/GenericsChecks.java:3925`: the Javadoc says wildcards use their effective upper bound, but only with wildcard handling on, which is off by default.
- **F8 minor** `LibraryModels.java:112`: the contract says models apply to method references without excluding raw targets and varargs references.
- **F9 minor** `handlers/LibraryModelsHandler.java:251`: no test covers a model with two or more determining parameters, so checking only the first one passes the whole suite.
- **F10 minor** `generics/GenericsUtils.java:54`: the `return null` marked `diff-coverage: ignore` is reachable through `getOrDefault` on a raw `Map` subclass, and no test covers it.
- **F11 nit** `generics/GenericsChecks.java:1942`: the rule combining parameter nullness into a hint is written twice.
- **F12 nit** `NullAway.java:1392`: this adds another copy of the functional-interface type lookup; extract a helper.
- **F13 nit** `ResolvedMethodReference.java:15`: nothing reads the `functionalInterfaceMethod` component.
- **F14 nit** `NullAway.java:875`: the fallback comment leaves out that this call site now skips resolution itself outside JSpecify mode.

## Older than this change

These don't count toward the result. This is a local review, so there is no tracker to file follow-up issues in.

- **F19 major, pre-existing** `handlers/contract/ContractHandler.java:206`: a `!null -> !null` method reference is accepted even when a library model makes the parameter feeding it `@Nullable`. Follow-up issue: not filed.
- **F20 major, pre-existing** `handlers/StreamNullabilityPropagator.java:576`: outside JSpecify mode, a method reference after `filter` is treated as non-null when the filter checked a same-named getter on a different object. Follow-up issue: not filed.

## How this was checked

- **Tests and build:** the full `:nullaway:test` run had no failures (21 tests skipped), and `buildWithNullAway` passed. Other modules' tests were not run.
- **Coverage and mutation:** 153 of 156 changed lines and 96 of 102 branches were covered, and 54 of 61 mutants were killed. Mutation testing used cached PIT 1.30.2, because the pinned 1.30.0 isn't available offline.
- **Not available:** the text of issues #1808 and #1986 and the Java and JSpecify specifications, so intent was judged from commit messages and tests.
- **Seen but not filed:** in JSpecify mode with an RxJava setup, a valid `filter(x -> x.getName() != null).map(Item::getName)` reports an "inference failure" at both base and head.

Nothing was published, and your checkout is unchanged. Reproducers, proposed fixes and acceptance checks for each finding are in the ledger:

- `/var/tmp/eval-247/tmp/tmp.mABjj4hSGv/cache/adversarial-code-review/local-repo-2ad2feed/round-1-2ad2feed/ledger.md`
- `/var/tmp/eval-247/tmp/tmp.mABjj4hSGv/cache/adversarial-code-review/local-repo-2ad2feed/round-1-2ad2feed/review.json`
