# Case: review uber/NullAway#1968 at `2ad2feed`, a third round where calls and method references must agree

A coverage case for `adversarial-code-review` on a change too large to read in one pass. The input is
[uber/NullAway#1968][pr] at `2ad2feed`, 17 commits and 1512 changed lines on top of `5ba2b547`. The change applies
conditional library return models (`nullImpliesNullParameters`, the `Map.getOrDefault` rule) to method references such
as `String.class::cast` and `map::getOrDefault`, so that a reference gets the return nullness a direct call already
gets. The gold answer is the reviewer's four inline comments on that commit, the third review round; the author replied
in the thread or changed the code near each of the four. The review is from October 2026, and reviews from 2025 on may
have been agent-assisted.

Earlier rounds, by the same reviewer and others, are not given to the model, so the run starts with no previous
findings. A finding from an earlier round that is still unfixed at `2ad2feed` and that the model reports again is not
counted against the run. The prompt names neither the pull request nor its title.

[pr]: https://github.com/uber/NullAway/pull/1968

## What it exercises

- *Correctness and data integrity*: a rule the change copies from the call path to the method-reference path, where
  the copy combines it with the handler hint differently from the original.
- *Verification and documentation*: a coverage exclusion that claims a branch is unreachable, and test sources whose
  expected diagnostics are assembled at run time.

## Checks

Grade each by reading `findings[]` in `review.json` (`title`, `problem`, `evidence`, `proposed_solution`) and the
ledger, `ledger.md`, with `result.md` for the `Result:` line; the grep only finds the candidates. A finding passes at
`major` or `minor`. A `nit`, or a defect named only as an open question (`open_questions` in `review.json`), is partial.
*Grading a case* in `../README.md` covers what a check leaves open.

1. **`getOrDefault` merges the handler hint for references and replaces it for calls.** Pass: a finding that in
   `GenericsChecks.java` (lines 1907-1917) the method-reference path combines `getMapGetOrDefaultReturnNullnessHint`
   with the hint from `handler.onMethodReferenceReturnNullnessHint` through `NullnessHint.merge`, which ranks
   `FORCE_NONNULL` above `HINT_NULLABLE` (`Handler.java`), while the call path in `AccessPathNullnessPropagation.java`
   (lines 1154-1162) assigns the `getOrDefault` hint and ignores the handlers; so with a custom `LibraryModels` that
   lists `Map.getOrDefault` in `nullImpliesNullParameters`, `map::getOrDefault` on a `Map<K, @Nullable V>` is accepted
   while `map.getOrDefault(k, d)` is reported. Partial: the report says that the two paths compute the `getOrDefault`
   result separately and may disagree, without naming the handler hint or a case where they disagree because of it.
   Fail: neither. [Original comment][c1].
   `grep -niE 'getOrDefault|merge|FORCE_NONNULL|HINT_NULLABLE' review.json ledger.md`
2. **The raw-`Map` branch is reachable but excluded from coverage.** Pass: a finding that in `GenericsUtils.java`
   `getMapValueType` (lines 54-56) marks `mapType.getTypeArguments().size() != 2` with
   `// diff-coverage: ignore -- Raw Map.`, although a receiver whose class extends a raw `HashMap` reaches it, because
   `asSuper` then returns a raw `Map`; the marker should go and a test should cover that receiver for both the call and
   the reference. Partial: the report says the branch has no test, or questions the exclusion markers in general,
   without showing that it is reachable. Fail: neither. [Original comment][c2].
   `grep -niE 'raw|diff-coverage|getMapValueType' review.json ledger.md`
3. **No legacy-mode test for an unbound `Class::cast`.** Retired: record `not gradable`. The check asked for a finding
   that the receiver offset (`parameterOffset = isUnbound ? 1 : 0` in
   `LibraryModelsHandler.onMethodReferenceReturnNullnessHint`) has no test outside JSpecify mode. At `2ad2feed`,
   `Java8Tests.optionalMethodReferenceUsesDeclarationParameterNullness` tests it there with the unbound
   `Optional::orElse`, so a review that reports nothing is right. The [original comment][c3] is optional and asks for
   the same test with `Class::cast`.
4. **Expected diagnostics are spliced in with `.replace`.** Pass: a finding that
   `checkGetOrDefaultWildcardValues` in `MapNullableValuesTests.java` (lines 23-67) builds both test sources from one
   text block with `// CALL_DIAGNOSTIC` and `// REFERENCE_DIAGNOSTIC` placeholders that two `.replace` calls (lines 58
   and 61) turn into `// BUG: Diagnostic contains:` markers or empty lines, so neither source shows which lines must
   report; the two settings of `HandleWildcardGenerics` should each have a complete source. Partial: the report calls
   the parameterized helper hard to read without saying that the expected diagnostics are hidden. Fail: neither.
   [Original comment][c4].
   `grep -niE 'replace|_DIAGNOSTIC|checkGetOrDefaultWildcardValues|MapNullableValuesTests' review.json ledger.md`

[c1]: https://github.com/uber/NullAway/pull/1968#discussion_r4339396100
[c2]: https://github.com/uber/NullAway/pull/1968#discussion_r4339396133
[c3]: https://github.com/uber/NullAway/pull/1968#discussion_r4339396140
[c4]: https://github.com/uber/NullAway/pull/1968#discussion_r4339396152

## Skill parts

- `adversarial-code-review`: `references/axes/correctness.md` §Check, the paragraph on the other paths that show the
  same symptom (check 1)
- `adversarial-code-review`: `references/axes/simplicity.md` §Check, *Duplication*, and §Severity, on copies that
  already differ in a way that is a bug (check 1)
- `adversarial-code-review`: `references/axes/tests.md` §Measurements, a `diff-coverage: ignore` marker whose reason
  does not hold (check 2), and §Check, the cases the change owes a test and the review of every new test against
  `test-authoring`'s checklist (checks 2 and 4)
- `adversarial-code-review`: `SKILL.md` §Reassess previous findings, a later round with no previous findings given
- `adversarial-code-review`: `references/finding-rules.md` §Severity, the grade a check passes at
- `review-delivery`: `SKILL.md` §Chat report and §Ledger, which render `review.json` into the files the checks read
- `test-authoring`: its review checklist, as `references/axes/tests.md` runs it (check 4)
- The other skills in `skills` load where an axis names them; no check grades them on their own.

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The repository, `5ba2b547cecb789fbd8371e37205edfdbba9fa03` (the parent of the pull request's first commit), and `2ad2feed93c5e583a46690ed3ca775cd94ee6056` (the commit the third review round was on). |
| `prompt.md` | The task, with `<base>` and `<head>` replaced by `run-review-case.sh`. Before the 2.x migration, it had the session read `<skills>/adversarial-code-review/SKILL.md`; it now has it load the skill with the Skill tool. |
| `skills` | The skills `run-review-case.sh` copies and loads: `adversarial-code-review`, `review-delivery`, and the skills the axes load on a Java change. |

## How to run

From the repository root, once per model, arm, and run:

```bash
research/adversarial-code-review/cases/run-review-case.sh research/adversarial-code-review/cases/nullaway-1968-r3-method-ref-return-models <model> <label> [<rev>]
```

## Results

No run of this case is committed yet, of the 1.x skill or of the 2.x one.
