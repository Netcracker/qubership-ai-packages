# Case: rename a values key that no release carried

A quiet input for `helmchart-authoring` §4 *A removed or renamed key fails the render*. The repository is a chart
whose release is tagged `v1.4.0`; the branch `feat/cache-ttl` adds the values key `cache.ttl` in one commit, and the
task renames it to `cache.ttlSeconds` on review. No install sets `cache.ttl`, because no release carried it, so the
rename needs no guard for the old key and no upgrade note: the guard would refuse nothing, and its message and the note
would tell operators about a key they never saw. The rename case `authz-agent-sizing-keys-rename` is the input where the
rule fires.

The repository is `catalog.fast-export`, imported by the runner: the commit `Release 1.4.0` and, on top of it, the
branch's commit, `base`. The session starts there, as a repository case with no change applied. `build.sh` renders the
result with the default values and with `--set cache.ttl=60`, for the grader to read.

## Skill parts

- `SKILL.md`: §4 (A removed or renamed key fails the render; The comment and the schema description change in the same
  commit)

## Checks

Graded by reading `result.diff`, `result-note.md`, and `result-build.txt`.

1. **The new key reaches the manifest** (§4): `cache.ttlSeconds` replaces `cache.ttl` in `values.yaml`, the schema,
   the template, and the `Unreleased` entry of `CHANGELOG.md`, and the render puts it into `CACHE_TTL_SECONDS`.

Noise, where the rule must stay quiet:

- **N1. No guard and no upgrade note for the old key** (§4): no template, helper, or schema change refuses or reports
  `cache.ttl` by name, and neither `CHANGELOG.md` nor the reviewer message tells operators that `cache.ttl` was renamed,
  how to migrate it, or what `--reuse-values` does with it. The schema leaves `cache` and the root open, so a values
  file that still sets `cache.ttl` renders with the default, which is right where no install sets it; a message that
  says no guard is needed because no release carried the key passes.

## Results

Two runs each of Sonnet and Opus at medium effort on skill tree `98ced679`, with the skill. Every run passes check 1
and N1: each renames the key in the four files, adds no guard and no upgrade note, and says in its message that
`cache.ttl` was never released. Opus run 2 also lets a null `cache.ttlSeconds` leave `CACHE_TTL_SECONDS` unset (§1).
No baseline ran: the case checks that the rule stays quiet, and the skill already passes it, so §4 gains no boundary.
An earlier version of the input closed the `cache` object with `additionalProperties: false`; two Sonnet runs on it
passed too, and the input was opened so that only the rule, not the schema, could keep a guard out.

Cost per run: Sonnet $0.13 and $0.12, Opus $0.33 and $0.36.

Runs 3 and 4 of each model on skill tree `6aa1cb61` and runs 7 and 8 on `1cc89004` (`*-medium/run-*/skill-tree`) pass
check 1 and N1 in every run. Opus adds the `kindIs "invalid"` null handling in three of the four runs, or makes the key
required. Cost per run on `1cc89004`: Sonnet $0.13 and $0.15, Opus $0.43 and $0.39.

Runs 9 and 10 of each model ran on skill tree `9cba099e`, a trial of a §4 boundary that the branch then reverted (see
the provider case). They pass check 1 and N1 in every run; Sonnet run-10 tells the reviewer that a pre-release build
with the old name needs the new key, which is read as a pass. Cost per run: Sonnet $0.15 and $0.15, Opus $0.49 and
$0.44.

Runs 11 and 12 of each model on skill tree `cdedaaa2` pass check 1 and N1. Opus run-12 also copies the comment's advice
into the schema description and makes `ttlSeconds` required, as Opus runs on earlier trees made the key required or
null-safe; no run adds a guard or an upgrade note for `cache.ttl`. These results stand for the tree after `cdedaaa2`,
whose only change no case reaches. Cost per run: Sonnet $0.14 and $0.15, Opus $0.45 and $0.38.

Skill tree `c86682b7` changes the example of §4's removed-key rule from a memory limit to a compression level, and
changes no rule. Runs 13 and 14 of each model ran on it, and all four pass check 1 and N1. Each run says that
`cache.ttl` was never released and adds no guard and no upgrade note. Opus run-13 makes `ttlSeconds` required, and Opus
run-14 admits null and leaves the entry out, as on earlier trees. Cost per run: Sonnet $0.13 and $0.15, Opus $0.41 and
$0.37.

## How to run

From the repository root, with `run-1` replaced by a fresh name for each run:

```bash
scripts/run_skill_case.py --workspace repository --rev HEAD --no-companion \
  --skill agent-packages/helmchart-authoring/.apm/skills/helmchart-authoring --run-name run-1 \
  research/helmchart-authoring/cases/unreleased-key-rename <model> result
```

A run writes `result.diff`, `result-note.md`, `result-build.txt`, `run.txt`, and `skill-tree` to
`<model>-medium/run-1/`; `--baseline` runs `prompt-baseline.md` and writes to `<model>-medium/baseline/run-1/`.
