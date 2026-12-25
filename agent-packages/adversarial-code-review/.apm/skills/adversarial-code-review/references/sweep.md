# Sweeping a family

A sweep checks the property of a defect family at every place that computes it, so that one fix can close the family
(*Track defect families* in `SKILL.md`). *Sweep recurring families* in `SKILL.md` decides which families qualify.

## Run the sweeps

Order the families that qualify: those with a `major` member in this round first, then those with any member in this
round, then the rest, and by the number of members within each. Two families that name a site in common, directly or
through another family, go to one sweep, which counts once below.

| Profile | Sweeps |
| --- | --- |
| `high` | every family that qualifies |
| `medium` | the first three |

Copy `review.json` to `<work>/review-verified.json`, and spawn in one message one subagent per sweep with the brief
below. When they reply or fail, remove from `<work>/sweeps/` every file of a sweep that failed as *Run the axes* in
`SKILL.md` defines it, or that left no site table. Then, unless every sweep failed, spawn one fresh subagent with the
merge brief in [the verifier's reference](verify.md); it writes `review.json` again. If the merge pass fails, run it
once more; if it fails again, copy `review-verified.json` back to `review.json`.

Record the step in `axes` as `family-sweep`: `ran`, with a `reason` that names each family swept with its root-cause
finding, each family whose sweep failed, and each family that qualified and was not, with why ("over the cap of profile
medium"); `skipped`, with the reason, where no family qualified or the profile is `low`; `failed` where every sweep or
the merge pass failed. A failed sweep leaves its family as the verifier wrote it.

## Sweep brief

`<family ids>` are the ids of the families the sweep holds, and `<name>` is those ids joined by `-`. `<review dir>` is
the review's directory, which holds the earlier rounds. `<excluded axes>` are the axes the user excluded or narrowed
out.

> You check the property of each family `<family ids>` of `<work>/review-verified.json` (`families[].property`) at every
> place in a pull request's code that computes it; the families share sites, so one search serves them all. The members
> of a family, the findings that got its property wrong, are the findings of that file whose `family` is one of these
> ids; members of earlier rounds are in the `review.json` of the round directories under `<review dir>`, by the heads
> that `families[].rounds` lists. They show the inputs on which the property went wrong, and how each fix added a case
> for the inputs it named. Read `<skill dir>/references/finding-rules.md` first, and the file of each axis the members
> name, other than `<excluded axes or "none">`: `<skill dir>/references/axes/<axis>.md`, `<work>/local-axes/<axis>.md`
> for a repository axis, and for `axis: previous` the axis the carried finding was first raised under, followed back
> through the earlier rounds. The review input is `<work>/input.md`; the code at the reviewed head is in `<workspace>`;
> the change is `git diff <base>...<head>`. Out of scope: `<exclusions or "nothing">`.
>
> 1. Find every site in the repository at the head that computes the property, not only the changed files and not only
>    the `sites` the family names: follow the callers and the callees of the known sites, and search for the names, the
>    types, the constants, and the literal text the property is computed from. A site is a place that decides the
>    property for some input, such as each branch that builds the same kind of value, or each client that applies the
>    same policy.
> 2. For each site, decide whether it computes the property right for every input the members show the property depends
>    on, and for the inputs of the same kind that no member names. For a wrong site, give the input that breaks it,
>    shown by a test or a probe in your worktree where one can be run, and otherwise by the path the input takes through
>    the code.
> 3. Write a finding for each wrong site that no finding of `<work>/review-verified.json` reports, with `family` set to
>    the family it belongs to. Where a reported finding is wrong, or reaches further than it says, write that, with your
>    evidence, to `<work>/sweeps/<name>-known.md`, one entry per finding, naming its id; it is not a finding of yours.
> 4. For each property computed at more than one site, at least one of them wrong, write one more finding for its root
>    cause: `kind: defect`, the severity of the worst wrong site, `family` set, a title that names the property and the
>    number of places that compute it, and a `proposed_solution` that names the one place or mechanism that would
>    compute the property for every site, and lists every site as `file:line`, the right ones included. Its `location`
>    is the place where that mechanism belongs. Where one site computes the property, the fix of its member is the fix
>    of the cause, and you write no such finding.
> 5. Write the site table to `<work>/sweeps/<name>-sites.md`: first how you searched (the names, searches, and call
>    paths you followed), so that a reader can judge which sites the search could miss, then a table of every site:
>    `file:line` and symbol, the family, right or wrong, and the evidence (the input and the result, a test, or the
>    finding that already reports it).
>
> To run anything, add your own worktree first (`git -C <workspace> worktree add <work>/sweeps/<name>-wt <sha>`) and run
> there, never in `<workspace>`. Write your findings as a JSON array of finding records (the `finding` definition in
> `<schema>`, without `id` and `class`), each with `axis` set to the axis of the members it is closest to, to
> `<work>/sweeps/<name>.json`, and `[]` if there are none. Do not edit the workspace, run nothing that writes outside
> `<work>` except the caches a build tool fills on its own while building, which stay where the tool keeps them, and
> post nothing. Reply with the number of sites, right and wrong, the findings per severity, the number of entries in
> `<name>-known.md`, and the skills you loaded.
