# Review: Apply conditional library return models to method references

Result: REQUEST_CHANGES (4 major, 8 minor, 4 nit)
Revision: 5ba2b547cecb789fbd8371e37205edfdbba9fa03...2ad2feed93c5e583a46690ed3ca775cd94ee6056

The module tests (1178 run, 0 failures, 21 skipped) and `buildWithNullAway` pass at the head. They miss the new problems: some method references that the base reports are now accepted, and some are wrongly accepted or reported in cases the tests don't cover. F1, F2 and F16 were reproduced with probes; F15 is their shared cause.

## Main problems

1. **Method-reference return nullness is decided in several places with different inputs (major).** No single place combines the declared or modeled return, the target type, library models, contracts, stream filters and map values. F15 proposes the one place to do it. Findings F1, F2, F15, F16, F19 and F20.

## Findings

Paths are under `nullaway/src/`; `…` stands for `main/java/com/uber/nullaway`.

- **F1 major** `…/generics/GenericsChecks.java:1908`: The new `getOrDefault` rule applies to any two-parameter `getOrDefault` on a `Map` subtype and replaces its declared or modeled return. A `@Nullable` override is no longer reported, and a static method that returns non-null now is.
- **F2 major** `…/handlers/LibraryModelsHandler.java:257`: The method-reference hint ignores library models that mark a functional interface parameter `@Nullable`, so a reference that receives null is accepted as returning non-null.
- **F15 major** `…/generics/GenericsChecks.java:1899`: Separate paths decide whether a method reference returns non-null, so verdicts differ from the equivalent lambda or call, and between the override check and generic inference.
- **F16 major** `…/generics/GenericsChecks.java:1910`: A library model's non-null verdict on a `getOrDefault` reference overrides a nullable map value, so a reference that can return null is accepted.
- **F3 minor** `…/NullAway.java:1406`: The diagnostic says the referenced method "returns @Nullable" without naming the parameter that now decides it.
- **F5 minor** `…/ResolvedMethodReference.java:8`: The record's doc comment does not say what its components hold or when `qualifierType` is null.
- **F6 minor** `…/LibraryModels.java:116`: The Javadoc says the model applies to method references, but not that it is skipped for varargs references and raw target types.
- **F7 minor** `…/generics/GenericsChecks.java:3925`: The `getTypeNullnessHint` doc says wildcards use their upper bound, but that happens only with wildcard handling on, which is off by default.
- **F8 minor** `…/handlers/LibraryModelsHandler.java:225`: The doc says a nullable-bounded type variable leaves nullness unresolved, but outside JSpecify mode it is treated as non-null.
- **F9 minor** `…/handlers/LibraryModelsHandler.java:251`: No test uses a library model with two determining parameters on a method reference, so checking only the first would pass the suite.
- **F10 minor** `…/generics/GenericsUtils.java:54`: The "Raw Map" coverage exclusion hides a reachable line that no test runs; without that check, the checker crashes.
- **F19 minor** `…/NullAway.java:1392`: A reference returned as `Function<? extends @Nullable Object, R>` is checked with a non-null input, unlike the same reference in a field or argument.
- **F20 minor, pre-existing** `…/generics/GenericsChecks.java:1908`: Outside JSpecify mode, `m::getOrDefault` with a `@Nullable` default is accepted, although the equivalent lambda is reported.
- **F11 nit** `…/ResolvedMethodReference.java:15`: The record component `functionalInterfaceMethod` is never read.
- **F12 nit** `…/NullAway.java:1400`: The override check resolves a method reference twice in JSpecify mode and repeats the target-type lookup.
- **F13 nit** `test/java/com/uber/nullaway/jspecify/MapNullableValuesTests.java:58`: The wildcard test splices its expected diagnostics into the source with `.replace()` under a boolean flag.
- **F14 nit** `test/java/com/uber/nullaway/generics/MethodReferenceResolutionTests.java:48`: The test has no supported reference as a control, so its silence does not show that the hook is ever reached.

## Older than this change

- **F17 major, pre-existing** `…/handlers/contract/ContractHandler.java:200`: A `@Contract` method reference ignores library-model nullness on the interface parameter, so a reference that receives null is accepted. Follow-up issue: not filed.
- **F18 major, pre-existing** `…/handlers/StreamNullabilityPropagator.java:583`: A stream filter on an unrelated receiver's method marks a method reference of the same name as returning non-null. Follow-up issue: not filed.
- **F4 minor, pre-existing** `…/generics/GenericsChecks.java:1955`: On a raw `Map`, `getOrDefault` is non-null as a direct call but `@Nullable` as a method reference. Follow-up issue: not filed.
- **F21 minor, pre-existing** `…/generics/GenericsUtils.java:535`: Generic inference treats a `@Contract("!null -> !null")` method reference as nullable even for a non-null input. Follow-up issue: not filed (#1986 may already cover it; I could not read it).

F17, F18, F4 and F21 do not count toward the result, and a local revision range has no tracker to file them in.

---

Reproducers, evidence and proposed fixes for each finding are in the ledger. Nothing was published, your checkout is unchanged, and the review's temporary worktrees are removed.

Files are in `/var/tmp/eval-247/tmp/tmp.QKVeVRRSy9/cache/adversarial-code-review/local-repo-2ad2feed/round-1-2ad2feed/`:
- `/var/tmp/eval-247/tmp/tmp.QKVeVRRSy9/cache/adversarial-code-review/local-repo-2ad2feed/round-1-2ad2feed/ledger.md`
- `/var/tmp/eval-247/tmp/tmp.QKVeVRRSy9/cache/adversarial-code-review/local-repo-2ad2feed/round-1-2ad2feed/review.json`
