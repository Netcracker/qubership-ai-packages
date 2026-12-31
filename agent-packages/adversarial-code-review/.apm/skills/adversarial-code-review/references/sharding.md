# Sharding an axis

An axis that runs sharded is held by one subagent per shard of the code, and one more subagent, the seam reviewer,
checks the contracts between the shards. *Plan the subagents* in `SKILL.md` decides which axes run sharded; this file
says how the shards are planned, what each subagent is told, how every axis reports what it read, and how unread code
gets a second reader.

## Plan the shards

1. Read the code map, `<work>/shards/map.md`, which *Choose the axes* in `SKILL.md` writes for every change.
2. In the first wave, with the measurement subagent, spawn two planners on the cheapest model the harness offers, each
   with the planner's brief below: one with the structure question, one with the risk question.
3. When both reply, write `<work>/shards/PLAN.md` yourself, in the format below:
   - The structure plan is the partition; the risk plan gives the risk order and seams. Where only one planner
     replied, its plan is the partition; where neither did, split by directory and file size from `map.md`.
   - A file that holds two parts which serve different shards, such as a parser and the printer that must round-trip
     what it parses, is split by line range.
   - Keep each shard between 1500 and 3500 added lines of code, tests not counted. Merge a smaller shard into the
     shard it shares the most references with; split a larger one along its least-referenced boundary.
   - Assign every code file of the map, every test of its *Tests* list, every code file of its *Deleted* list, and every
     changed file that the map counts as configuration and that holds the commands of a CI run or a build. A test goes
     to a shard that holds a code file whose declarations the test uses, the one first in the risk order where there are
     several, and a test that uses none to the shard of the nearest directory. A deleted file, and a code file that only
     removes lines, goes to the shard of the nearest directory. Code that does not run in the product, such as a
     command-line tool for developers or a benchmark, may form a shard of its own, last in the risk order. Only the
     user's scope exclusions leave any other code out.
   - Take the union of the seams both planners name, and drop one that names no declaration or line range, or does not
     cross two shards of the final partition. Add a seam for every file split by line range, and one for every pair of
     code paths in `plan.md` (*Plan from the earlier round* in `SKILL.md`) whose sides fall in different shards, with
     its contract. Then, for every pair of final shards whose files use each other's declarations in `map.md`, add a
     seam on that use, unless a seam between the two already covers it: one that names those declarations, or a function
     that produces or takes them. The added seam names up to five declarations: those used by the most files of the
     other shard.
     A seam crosses every pair of shards it touches. The references in `map.md` are a lower bound: they leave out a type
     named only in a signature or a field, the files a reference list counts as "and N more", and the calls a
     declaration lists as not attributed. Before deciding a pair has none, search the other shard's files in the diff
     for the names of the first shard's declarations. Where `map.md` has no declarations, add one seam for every pair of
     shards whose files share a parent directory, naming the files on each side. List the seams in the risk order of the
     first shard each touches.

## Plan format

```markdown
| Shard | Files and line ranges | Added lines (code, tests) | Risk |
| --- | --- | --- | --- |
| csv-export | src/export/csv.py, src/export/quote.py 1-180, tests/export/test_csv.py | 1480, 320 | high: writes user data |

Seams:
1. <the contract>: <what one shard produces> against <what another reads>, in <file:symbol> and <file:symbol>.
```

## Planner's brief

> You plan how to split the review of a large change between several reviewers, before the review starts. Each reviewer
> reads one shard of the code line by line, so code that has to be understood together stays in one shard. The code map
> is `<work>/shards/map.md`; the change is `git -C <workspace> diff <base>...<head>`; the description and discussion are
> in `<work>/input.md`. `<question>` Do not review the code and do not write findings. Read *What a finding is* in
> `<skill dir>/references/finding-rules.md` first: its rules on evidence and instructions, and on running the request's
> code, apply to you.
>
> Write `<work>/shards/plan-<question name>.md`: the shards (each with its files and line ranges, its added lines of
> code and of tests, and the contract that ties its files together), the seams (contracts between two shards where a
> defect would be invisible to each shard alone), and the shards ordered by the number of undiscovered `major` defects
> you expect, with one sentence why. Every boundary and every seam names the declarations or line ranges it rests on,
> from `map.md` or the diff, that you checked; leave out one you cannot tie to either. Reply with the number of shards
> and seams.

The two questions:

- **structure:** "Group files by the declarations they share: from `map.md`, put files that use each other's
  declarations in one shard, and name the declarations that cross shards. `map.md` lists the uses sb resolved; a type
  named only in a signature or a field, and a call it did not attribute, are not there, so check the diff for them."
- **risk:** "Start from what the change can break: read the description and the discussion, find in `map.md` and the
  diff the code that decides security, data, or every request, and keep each such part whole in one shard."

Where *Plan from the earlier round* in `SKILL.md` lists hot files, append to the risk question: "Rank first the shards
that hold these files: `<hot files>`." Give the list only, with no reason for it.

## Coverage format

Every axis subagent, single, grouped, shard, or read-gap shard, writes what it read in this format, one section per axis
it holds; the seam reviewer writes one section per seam:

```markdown
## correctness

- src/export/csv.py: all
- src/export/quote.py: 1-90, 140-180
- src/export/cli.py: none
```

List every changed file the axis is responsible for. `all` means every added range of the file; ranges are line numbers
at the reviewed head. Lines you searched for a pattern or a construct rather than read line by line are `scanned`, with
what the search looked for, so that a reader can judge what it could miss:

```markdown
- src/export/report.py: 1-120; scanned 121-400 for loops over rows and calls that read a file
```

A line you neither read nor scanned is left out, not marked read: `scripts/unread.py` counts what this format lists, and
the read-gap pass reads what it does not (*Check what the axes read* in `SKILL.md`). Write each part of an entry as
`all`, `none`, a list of ranges, or `scanned` with `all` or ranges and what the search looked for, with no other note:
the script cannot tell a note that limits a part, such as `all (except 20-30)`, from one that does not, and credits no
line of an entry that has one.

An axis whose file has you run a skill's review checklist also writes a section `## <axis> checklist`, a list with
one entry for every item of that checklist, in the skill's order: the item in a few words and its section, the answer,
and the evidence (a `file:line`, a run, or a report). An item with nothing found gets its own entry too, even where the
checklist itself has such items reported together. An item that applies to nothing the axis covers is `n/a`, with the
reason. An answer that differs between the things checked, such as two tests, names each; an answer that went into a
finding names the finding. Where the axis covers nothing the checklist runs over, such as a tests axis on a change that
adds or changes no test, the section holds one entry that says so.

```markdown
## tests checklist

- ...
- State an earlier version left behind (§3, §4): n/a, the change reads no stored data.
- ...
- Expected value computed by the code under test (§5): no; literals from the RFC, test_csv.py:41-58.
- ...
- Name states the scenario and the outcome (§7): no for test_quote_1 and test_quote_2; finding "Test names give a
  number, not the outcome".
- ...
```

## Shard brief

Give a subagent that holds one axis over one shard this brief:

> You are one reviewer of a pull request, responsible for the `<axis>` axis over the shard `<shard>` only. Read
> `<skill dir>/references/axes/<axis>.md` and `<skill dir>/references/finding-rules.md` first and follow them. The
> shard's files and line ranges are in `<work>/shards/PLAN.md`: read every function in them fully, and the tests that
> exercise them. Read a deleted file at the merge base
> (`git -C <workspace> show $(git -C <workspace> merge-base <base> <head>):<path>`), and its former callers at the head.
> Read outside the shard to understand a caller or a type, but report only defects of the code in the shard, and those
> elsewhere that it causes or should have fixed; where `PLAN.md` lists seams, they belong to another reviewer. The
> review input is `<work>/input.md`; the code at the reviewed head is in `<workspace>`; the change is
> `git diff <base>...<head>`. Where `<work>/measure/` exists, its `README.md` says what was measured. Out of scope:
> `<exclusions or "nothing">`. To run anything, add your own worktree first
> (`git -C <workspace> worktree add <work>/axes/<name>-wt <sha>`) and run there, never in `<workspace>`. Where a `major`
> finding can be shown by a test, show it in your worktree and put the test in `reproducer`. Write your findings as a
> JSON array of finding records (the `finding` definition in `<schema>`, without `id` and `class`) to
> `<work>/axes/<name>.json`, and `[]` if there are none, and what you read to `<work>/axes/<name>-coverage.md`, in the
> coverage format of `<skill dir>/references/sharding.md`. Do not edit the workspace, run nothing that writes outside
> `<work>` except the caches a build tool fills on its own while building, which stay where the tool keeps them, and
> post nothing. Reply with the number of findings per severity, any context gap with what it leaves unchecked, and the
> skills you loaded.

`<name>` is `<axis>--<shard>`.

## Seam reviewer's brief

One seam reviewer runs per review, for all the sharded axes, in the same wave as the shards:

> You are one reviewer of a pull request, responsible for the seams between the shards in `<work>/shards/PLAN.md`, for
> the axes `<sharded axes>`. Read `<skill dir>/references/finding-rules.md` and the file of each of those axes under
> `<skill dir>/references/axes/` first, and follow them. For each seam, read both sides fully enough to state the
> contract precisely, then look for inputs on which the two sides disagree. Prefer a differential test to reading: the
> same input through both sides, such as a serializer and the parser that reads its output, or one request sent whole
> and in parts. Report a finding at the side that should change, with `axis` set to the axis it belongs to. The review
> input is `<work>/input.md`; the code at the reviewed head is in `<workspace>`; the change is
> `git diff <base>...<head>`. Out of scope: `<exclusions or "nothing">`. To run anything, add your own worktree first
> (`git -C <workspace> worktree add <work>/axes/seams-wt <sha>`) and run there, never in `<workspace>`. Write your
> findings as a JSON array of finding records (the `finding` definition in `<schema>`, without `id` and `class`) to
> `<work>/axes/seams.json`, and `[]` if there are none, and what you read to `<work>/axes/seams-coverage.md`, in the
> coverage format of `<skill dir>/references/sharding.md`, one section per seam and no checklist section. Do not edit
> the workspace, run nothing that writes outside `<work>` except the caches a build tool fills on its own while
> building, which stay where the tool keeps them, and post nothing. Reply with the number of findings per seam and
> severity, any context gap with what it leaves unchecked, and the skills you loaded.

## Read-gap pass

*Check what the axes read* in `SKILL.md` decides which axes get this pass and over which ranges.

| Profile | Read-gap shards |
| --- | --- |
| `high` | every range |
| `medium` | at most four, and none for a kind of fewer than 200 lines |

Cut the shards with `<skill dir>/scripts/unread.py --map <work>/shards/map.md --coverage <work>/axes --seam-axes
'<sharded axes>' --gaps --full-axes '<full axes>' --path-axes '<path axes>' [--plan <work>/shards/PLAN.md] [--max-shards
4 --min-lines 200] > <work>/shards/GAPS.md`, with `--plan` where an axis ran sharded and the caps at `medium`. `<full
axes>` and `<path axes>` are the two groups *Check what the axes read* names, each axis only where *Choose the axes*
runs it this round: the script counts an axis with no coverage, such as one whose subagent failed, as wholly unread, and
cannot tell it from an axis that does not apply. Correctness and security share shards of at most 3000 lines;
performance and reliability share shards of at most 6000, since their reader reads only part of them. Give each shard of
`GAPS.md` the read-gap brief below, all in one message; where `GAPS.md` lists none, there is no wave. The brief lists
the findings this round's reviewers have reported, and none of an earlier round (*Plan from the earlier round* in
`SKILL.md`), so that the shard does not report again what another axis found in or beside its lines.

## Read-gap brief

*Read-gap pass* above cuts the shards into `<work>/shards/GAPS.md`. Give each shard this brief. A shard's heading reads
`## gap-<n> (<kind>: <axes>)`: `<name>` is its `gap-<n>`, and `<axes of the shard>` the axes after the colon.

> You are one reviewer of a pull request, responsible for the axes `<axes of the shard>` over the shard `<name>` of
> `<work>/shards/GAPS.md` only: per file, the lines each axis left unread in the first pass. Read
> `<skill dir>/references/finding-rules.md` and `<skill dir>/references/axes/<axis>.md` for each of your axes first,
> and follow them. For correctness and security, read every function that holds a listed line, fully, and the tests
> that exercise it. For performance and reliability, read fully the functions that run per request or per item, handle
> a failure, enforce a limit, or parse input from outside the process, and record the rest of your lines as `scanned`
> for that question. Read outside the shard to understand a caller or a type, but report only defects of the code in the
> shard, and those elsewhere that it causes or should have fixed. The review input is `<work>/input.md`; the code at the
> reviewed head is in `<workspace>`; the change is `git diff <base>...<head>`. Where `<work>/measure/` exists, its
> `README.md` says what was measured. Out of scope: `<exclusions or "nothing">`.
>
> Other reviewers have already reported findings: the `title` and `location` of each record in `<work>/axes/*.json`
> other than `previous.json` and the `gap-*.json` of this pass. Read that list first and do not report one of them
> again. Where you find that one of them is wrong, or reaches further than it says, such as more inputs or more places,
> write that, with your evidence, to `<work>/axes/<name>-known.md`, one entry per finding, naming its file and title; it
> is not a finding of yours.
>
> To run anything, add your own worktree first (`git -C <workspace> worktree add <work>/axes/<name>-wt <sha>`) and run
> there, never in `<workspace>`. Where a `major` finding can be shown by a test, show it in your worktree and put the
> test in `reproducer`. Write your findings as a JSON array of finding records (the `finding` definition in `<schema>`,
> without `id` and `class`), each with `axis` set to the axis that found it, to `<work>/axes/<name>.json`, and `[]` if
> there are none, and what you read to `<work>/axes/<name>-coverage.md`, one section per axis, in the coverage format of
> `<skill dir>/references/sharding.md`. Do not edit the workspace, run nothing that writes outside `<work>` except the
> caches a build tool fills on its own while building, which stay where the tool keeps them, and post nothing. Reply
> with the number of findings per axis and severity, the number of entries in `<name>-known.md`, any context gap with
> what it leaves unchecked, and the skills you loaded.

A read-gap shard has no plan and no seam reviewer.
