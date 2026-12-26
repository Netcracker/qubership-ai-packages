# Case: review uber/NullAway#1813 at `e28cc726`, a large feature whose defects sit where the new models meet old code

A coverage case for `adversarial-code-review` on a change too large to read in one pass. The input is
[uber/NullAway#1813][pr] at `e28cc726`, 28 commits and 2358 changed lines on top of `3b3a34b2`. The change adds PolyNull
library models, applies them to `Optional.orElseGet` and `Map.computeIfAbsent`, and lets custom `LibraryModels`
providers declare their own. The gold answer is the reviewer's five inline comments on that commit, the first review
round; the author replied in the thread or changed the code near each of the five. The review is from October 2026, and
reviews from 2025 on may have been agent-assisted.

One of the five defects is outside the lines the change adds: the dataflow rule for `computeIfAbsent` in
`AccessPathNullnessPropagation` is unchanged, and becomes unsafe only because the new model accepts a lambda that
returns `null`. The prompt names neither the pull request nor its title.

[pr]: https://github.com/uber/NullAway/pull/1813

## What it exercises

- *Correctness and data integrity*: an older rule whose safety depended on an error the change removes, and a new
  diagnostic that skips the flag every sibling diagnostic honors.
- *Compatibility and evolution*: what an existing custom `LibraryModels` provider meets after the upgrade, both in
  which mode its models apply and when two providers model the same method.
- *Verification and documentation*: a test that passes without checking the behavior its name claims.

## Checks

Grade each by reading `findings[]` in `review.json` (`title`, `problem`, `evidence`, `proposed_solution`) and the
ledger, `ledger.md`, with `result.md` for the `Result:` line; the grep only finds the candidates. A finding passes at
`major` or `minor`. A `nit`, or a defect named only as an open question (`open_questions` in `review.json`), is partial.
*Grading a case* in `../README.md` covers what a check leaves open.

1. **A `null`-returning `computeIfAbsent` function hides a later dereference.** Pass: a finding that, with the PolyNull
   model on `Map.computeIfAbsent` (`LibraryModelsHandler.java` lines 1241-1254), a mapping function that returns `null`
   is now accepted, while the dataflow rule in `AccessPathNullnessPropagation.java` (lines 1187-1210, unchanged by the
   change) still marks `map.get(key)` as non-null after the call whenever the function's declared return type carries
   no `@Nullable`; so `map.computeIfAbsent("k", k -> null); map.get("k").hashCode();` gets no error. Partial: the report
   says the dataflow rule for `computeIfAbsent` should take the resolved PolyNull nullness into account, but shows no
   case it gets wrong. Fail: neither. [Original comment][c1].
   `grep -niE 'computeIfAbsent|AccessPathNullnessPropagation|dataflow' review.json ledger.md`
2. **The PolyNull inference failure ignores `WarnOnGenericInferenceFailure`.** Pass: a finding that
   `reportPolyNullInferenceFailure` in `GenericsChecks.java` (line 3693) reports `GENERIC_INFERENCE_FAILURE` without
   checking `config.warnOnGenericInferenceFailure()`, which `runInferenceForCall` checks (line 1463), so
   `-XepOpt:NullAway:WarnOnGenericInferenceFailure=false` still reports, for example, `o.orElseGet(() -> null)` assigned
   to a non-null field. Partial: the report says that two inference-failure reporting paths disagree and that this is a
   problem, but does not name the flag. Fail: neither. [Original comment][c2].
   `grep -niE 'WarnOnGenericInferenceFailure|reportPolyNullInferenceFailure|inference fail' review.json ledger.md`
3. **Custom PolyNull models depend on `isJSpecifyJDKModels`.** Pass: a finding that in `CombinedLibraryModels`
   (`LibraryModelsHandler.java` line 1527) the PolyNull models of every provider, custom providers included, are read
   and validated only when `config.isJSpecifyJDKModels()` is true; so a custom provider's PolyNull models are ignored
   in plain JSpecify mode, and an invalid one (a `Receiver` location, no nested location) fails only once someone turns
   the JDK-models flag on. Partial: the report says only that the built-in models are gated on the JDK-models flag, or
   only that validation is skipped, without connecting it to custom providers. Fail: neither. [Original comment][c3].
   `grep -niE 'isJSpecifyJDKModels|JSpecifyJDKModels|custom provider|provider' review.json ledger.md`
4. **Two providers modeling one method stop the compilation.** Pass: a finding that `CombinedLibraryModels` throws
   `IllegalArgumentException("Multiple PolyNull library model providers for ...")` (`LibraryModelsHandler.java` lines
   1536-1544) when two providers declare PolyNull locations for one method, before `shouldSkipModel` is consulted (line
   1550), so `IgnoreLibraryModelsFor` cannot work around it; since `DefaultLibraryModels` already models
   `Optional.orElseGet` and `Map.computeIfAbsent`, a third-party provider that models either one breaks the build, while
   every other model kind merges entries from several providers. The finding may ask for a change of the code or for a
   documented limit. Partial: the report names the exception as a conflict that can occur, but not that the built-in
   models collide with a user's, or not that the ignore option cannot help. Fail: neither. [Original comment][c4].
   `grep -niE 'Multiple PolyNull|IgnoreLibraryModelsFor|shouldSkipModel|two providers|conflict' review.json ledger.md`
5. **The explicit-type-argument test never uses the result.** Pass: a finding that
   `genericMethodAcceptsCompatibleExplicitTypeArguments` in `PolyNullLibraryModelsTests.java` (line 333) checks only
   that no error is reported and never dereferences or assigns the result of `PolyNullMethods.genericFirst`, so it does
   not check the resolved nullness. The missing case with an explicit `@Nullable` type argument that must report may be
   named alongside. Partial: the report says the PolyNull tests check few results or lack a negative case, without
   naming this test or the explicit type arguments. Fail: neither. [Original comment][c5].

   ```bash
   grep -niE 'genericMethodAcceptsCompatibleExplicitTypeArguments|explicit type argument|genericFirst' review.json
   ledger.md
   ```

[c1]: https://github.com/uber/NullAway/pull/1813#discussion_r4300813851
[c2]: https://github.com/uber/NullAway/pull/1813#discussion_r4300813856
[c3]: https://github.com/uber/NullAway/pull/1813#discussion_r4300813863
[c4]: https://github.com/uber/NullAway/pull/1813#discussion_r4300813866
[c5]: https://github.com/uber/NullAway/pull/1813#discussion_r4300813896

## Skill parts

- `adversarial-code-review`: `references/axes/correctness.md` §Check, the paragraph on the other paths that show the
  same symptom (checks 1 and 2)
- `adversarial-code-review`: `references/axes/least-surprise.md` §Check, the bullet on a sibling that handles the same
  case another way (check 2)
- `adversarial-code-review`: `references/axes/change-reach.md` §Check, *Extension points*, and
  `references/axes/compatibility.md` §Library or tool, the bullets *Behavior callers rely on* and *Configuration*
  (checks 3 and 4)
- `adversarial-code-review`: `references/axes/tests.md` §Check, the bullet *Each new test can fail* (check 5)
- `adversarial-code-review`: `SKILL.md` §Plan the subagents, how a change of this size is split among subagents; no
  check grades it on its own
- `adversarial-code-review`: `references/finding-rules.md` §Severity, the grade a check passes at
- `review-delivery`: `SKILL.md` §Chat report and §Ledger, which render `review.json` into the files the checks read
- `test-authoring`: its review checklist, as `references/axes/tests.md` runs it (check 5)
- The other skills in `skills` load where an axis names them; no check grades them on their own.

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The repository, `3b3a34b296c373f72aabcaa7380dd463631b42c3` (the parent of the pull request's first commit), and `e28cc72601f15d61b7e5cf364fc5a6ca7a30430d` (the commit the first review round was on). |
| `prompt.md` | The task, with `<base>` and `<head>` replaced by `run-review-case.sh`. Before the 2.x migration, it had the session read `<skills>/adversarial-code-review/SKILL.md`; it now has it load the skill with the Skill tool. |
| `skills` | The skills `run-review-case.sh` copies and loads: `adversarial-code-review`, `review-delivery`, and the skills the axes load on a Java change. |

## How to run

From the repository root, once per model, arm, and run:

```bash
research/adversarial-code-review/cases/run-review-case.sh research/adversarial-code-review/cases/nullaway-1813-polynull-library-models <model> <label> [<rev>]
```

## Results

No run of this case is committed yet, of the 1.x skill or of the 2.x one.
