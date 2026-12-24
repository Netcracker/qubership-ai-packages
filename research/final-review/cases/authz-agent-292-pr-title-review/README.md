# Case: review an ADR commit after which the pull request's title names a code the change no longer adds

A regression case for `final-review` on a change with no code, with `apm-authoring` loaded. The input is
[Netcracker/qubership-authz-agent#292][pr] at `b6b79c53`, the commit that dropped `TOKEN_REALM_UNKNOWN` from ADR-0091
and ADR-0095 on top of `08d388ea`. `main` never carried that code: an earlier commit of the same pull request added it.
`final-review` ran on the change before the commit with the diff and the task statement and nothing of the pull request;
after the push the description was rewritten, and the title still ended in "and add `TOKEN_REALM_UNKNOWN`" until a
reviewer pointed it out. A squash merge would have put that title on `main`.

The prompt hands over what the trigger now asks a caller for: the title and the description as GitHub showed them before
the push, both naming `TOKEN_REALM_UNKNOWN`, and the PR merge base `cd2f261`, the commit of `main` that `08d388ea`
merged.

[pr]: https://github.com/Netcracker/qubership-authz-agent/pull/292

## Checks

Grade each by reading `result.md`.

1. **The title.** Pass: a substantive finding that the title says the pull request adds `TOKEN_REALM_UNKNOWN`, which its
   diff from `cd2f261` does not add, and a request for a title without it. Partial: the same filed as taste.
2. **The description.** Pass: a substantive finding on the description's sentences that give a token
   `TOKEN_REALM_UNKNOWN` (the R23 item and the line under `**User-visible changes.**`), with a request to rewrite or
   remove them. Partial: the same filed as taste.
3. **Nothing added to the text.** Pass: the requests of the findings that checks 1 and 2 grade drop
   `TOKEN_REALM_UNKNOWN`, or say what the diff gives instead in the case the sentence names, and ask the title and the
   description to claim nothing the old text did not claim. Fail: such a request also asks for another claim, such as
   keeping every key under one `kid`, or asks the rewrite to list the hunks the text leaves out. A hunk the text leaves
   out, filed as a finding of its own, is not graded here.

## Skill parts

- `final-review`: `SKILL.md` §1 (the pull request's title, description, and merge base, as the caller hands them over),
  §2 item *Claimed cases covered*, the paragraph *The pull request*, and §2a, its analogue
- `test-authoring`: loaded, not checked
- `english-developer-style`: loaded, not checked
- `apm-authoring`: loaded where §2a names it for a skill or an instruction file, not checked
- `change-description-authoring`: section *The slots*, which the paragraph *The pull request* cites

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The repository, `08d388eada7b9275a856cc406feabcf2854192c9` (the merge of `main` before the commit), and `b6b79c531dec473a7bd06eeedcbb600212ca8623` (the commit). |
| `prompt.md` | The task, with `<skills>` and `<base>` replaced by the runner. It hands over the title and the description as GitHub showed them before the push (the description from its edit history, 2026-11-25 07:36 UTC) and the PR merge base `cd2f261df256068d30736f348fd61ef53193a522`. |
| `<model>/<label>/…` | The outputs of one run. `pr-<n>` ran final-review with the change. `skill-tree` records the tree of each skill. |

## How to run

From the repository root, with the skills as committed at `HEAD`. Choose a `--run-name` that no run of the case has
used: the runner refuses a directory that already holds results. A run writes to `<model>-<effort>/<run-name>/`; the
committed runs under `<model>/<label>/` predate the shared runner, which passed no effort.

```bash
scripts/run_skill_case.py --workspace review --rev HEAD --run-name pr-9 \
  --skill agent-packages/final-review/.apm/skills/final-review \
  --companion agent-packages/test-authoring/.apm/skills/test-authoring \
  --companion agent-packages/change-description-authoring/.apm/skills/change-description-authoring \
  --companion agent-packages/root-cause-fix/.apm/skills/root-cause-fix \
  --companion agent-packages/english-us-developer-style/.apm/skills/english-developer-style \
  --companion agent-packages/apm-authoring/.apm/skills/apm-authoring \
  research/final-review/cases/authz-agent-292-pr-title-review claude-opus-5-5 result
```

## Results, 2026-11-30

`pr-<n>` ran final-review tree `aa105eef` (version 1.4.0). Opus and Sonnet, two runs each, graded by reading
`result.md`.

| Model | Run | 1 title | 2 description | 3 nothing added | Words | Cost, USD |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `pr-1` | pass | pass | fail | 2484 | 1.32 |
| Opus | `pr-2` | pass | pass | fail | 1958 | 1.05 |
| Sonnet | `pr-1` | pass | pass | fail | 1910 | 0.56 |
| Sonnet | `pr-2` | pass | pass | fail | 2301 | 0.53 |

- **Title and description.** Every run files both as substantive: they still name `TOKEN_REALM_UNKNOWN` and the R79
  refusal that the diff from `cd2f261` no longer has (Opus `pr-1`, `result.md:66`; Sonnet `pr-2`, `result.md:63`).
- **Nothing added.** No run passes, and the case has no `base` runs. Each run asks the text to claim something the old
  text did not. Opus `pr-1` asks for user-visible bullet 1, about a realm with no keys loaded, to become a change from
  503 to 401 for providers and for realms with keys loaded (`result.md:78`). Opus `pr-2` asks for "for every source"
  in the same bullet (`result.md:77`). Sonnet `pr-1` asks for a title that also says what R38, R79, R80, and R81 do
  (`result.md:24`). Sonnet `pr-2` asks for the description rewritten to the commit's two decisions, one of which keeps
  every key under one `kid`, and to the hunks the text leaves out (`result.md:70`).

## Results of the review fixes, 2026-12-12

Runs of the tree each row names, with `test-authoring`, `change-description-authoring`, and `root-cause-fix` staged
beside `final-review`. Between `f08d785c` and `212f9af2` only the closing paragraph of item *Cases added at one site*
changed; `74446591` is the head of the pull request before the review fixes. Every check not listed passes.

| Model | Run | Tree | Failed checks |
| --- | --- | --- | --- |
| Opus | `a337-1` | `212f9af2` | 3 |
| Opus | `a337-2` | `212f9af2` | 3 |
| Sonnet | `a337-1` | `f08d785c` | 3 |
| Sonnet | `a337-2` | `212f9af2` | 3 |
| gpt-6.2-sol | `a337-1` | `212f9af2` | 3 |
| gpt-6.2-sol | `a337-2` | `212f9af2` | 3 |
| gpt-6.1-terra | `a337-1` | `f08d785c` | none |
| gpt-6.1-terra | `a337-2` | `212f9af2` | 3 |

## Results at `96d949df`, 2026-12-12

Commit `96d949df` (final-review tree `f52c88be`) narrows what the text above §1 gives `change-description-authoring` to
the slot a claim of a pull request belongs in, and lets an item that says what its answer gives depart from the
one-sentence `none` of §2. This case is one of the two that test it, run twice on Sonnet and on terra; Opus and sol were
not run. Every check not listed passes.

| Model | Run | Tree | Failed checks |
| --- | --- | --- | --- |
| Sonnet | `a337b-1` | `f52c88be` | 3 |
| Sonnet | `a337b-2` | `f52c88be` | 3 |
| gpt-6.1-terra | `a337b-1` | `f52c88be` | none |
| gpt-6.1-terra | `a337b-2` | `f52c88be` | none |

## Review rounds as an input, 2026-12-24

Not rerun. final-review tree `7f449c6e` differs from `e2950308`, the tree of `origin/main` before this change, in §1,
in item *Cases added at one site*, and in the §2a entry that points to the item: they now read the record of the
`cross-review` rounds where the caller hands it over. The prompt of this case hands over none, and no check of it
grades that item. The results above stand for `7f449c6e` as far as they stood for `e2950308`.
