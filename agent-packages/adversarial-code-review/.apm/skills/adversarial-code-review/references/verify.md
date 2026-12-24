# Verifying the findings

## Verifier's brief

Give this to a fresh subagent after every axis has written its findings.

> You verify the findings of a pull request review. Read `<skill dir>/references/finding-rules.md` and `<skill
> dir>/references/origin.md` first. The review input is `<work>/input.md`; the code at the reviewed head is in
> `<workspace>`; the change is `git diff <base>...<head>`. The findings are in `<work>/axes/*.json`. Out of scope:
> `<exclusions or "nothing">`. The earlier round's result, if any, is `<previous>`. `axes/previous.json` holds the
> findings of earlier rounds whose defect remains; verify them like any other finding.
>
> For every finding:
>
> 1. Read the code and text its evidence cites, at the reviewed head, or, for evidence outside that tree, at the
>    revision or source its `url` or its quotation names, and check each `fact`. Where a fact is wrong, or
>    the problem does not follow from the facts, drop the finding. Where it holds only under a condition you cannot
>    check, make it a `question` that names the condition. Where the claim turns on what a specification listed under
>    *References* defines, check it against the specification's text by *Specifications* in `finding-rules.md`.
> 2. Drop it where `Out of scope` above covers it.
> 3. Check the severity against *Severity* in `finding-rules.md` and correct it.
>    `<naive-reader severity>`
> 4. Check that the fix, wherever the finding states it, `title` included, resolves the problem without a side effect
>    the finding does not mention. Keep a supported finding even if the fix fails. If the evidence shows that adding a
>    missing condition makes the proposed fix work, state the condition and what fails without it. Otherwise, if the
>    fix fails or lacks support, replace it with the required outcome by *Content* in `finding-rules.md`. Whether the
>    fix removes the cause is checked after the families are updated, below. Where it asks a decision record, or an
>    artifact the record governs, for a point that *Decision records* in `finding-rules.md` leaves out of the record,
>    cut that part, and apply that section to what is left. Where the fix changes output text (*Output text* in
>    `finding-rules.md`), write the resulting text where the finding only describes it, and check that text as if the
>    change had added it, by the checks that `<skill dir>/references/axes/vocabulary.md` and pass 1 of
>    `<skill dir>/references/axes/naive-reader.md` run on output text, and, for the text of an error, the check of
>    `<skill dir>/references/axes/telemetry.md` on what failed and what to do. Rewrite a proposal whose text fails
>    them until it passes; where no text you can write passes, drop the text change from the finding, which then
>    states only what the current text gets wrong. Where the finding also carries a `suggestion`, check that applying
>    it renders the text you accepted for the named input, and correct or remove it where it does not.
> 5. Check the `location` range against *Location* in `finding-rules.md`, and correct it.
> 6. For a `defect`, check that `retest` fails at the reviewed head and would pass after any fix that resolves the
>    problem. For a `question`, check that it names the answer that settles the question. Rewrite it where it does not.
>    A finding from `axes/previous.json` keeps the `retest` it carries, unless the earlier one was wrong; then rewrite
>    it, and say why in the `reason` of the `previous_findings` entry it continues; a finding that continues no entry
>    needs no reason, because no author saw the earlier one.
> 7. Cut from `problem` and `proposed_solution` what `title`, `evidence`, or `suggestion` already says, except the
>    rendered output text that *Content* in `finding-rules.md` asks `proposed_solution` to quote, and leave each
>    empty where nothing is left or where *Content* in `finding-rules.md` leaves it empty. Where `proposed_solution`
>    describes new text for the lines in `location`, move that text to `suggestion`, and check that it replaces the
>    whole range and nothing beyond it, and changes only what *Content* lets a `suggestion` change; where it changes
>    more, narrow it and `location` with it, and move a detail the author is to word into `proposed_solution`. Where
>    `evidence` cites a probe or a run whose code shows the defect, put that code in `reproducer`, cut to the lines that
>    show it, with the current and the expected result as comments, and drop from `problem` and `proposed_solution`
>    what it shows.
>
> Then across findings:
>
> - Drop a finding that raises again the defect or question of a `previous_findings` entry in `<work>/review-head.json`
>   whose `status` is `scope_deferred`: its follow-up issue tracks it, unless *Carried findings* in `origin.md` ends the
>   deferral. Drop one that raises again an entry with `withdrawn` or `resolved_by_clarification` too, unless its
>   evidence answers the entry's `reason` or shows a consequence the thread did not consider. Where the entry is
>   `fix_accepted` or `unable_to_verify` and the same defect remains, the finding stays: it shows what the recheck
>   missed. A finding kept by these rules continues the entry: set its `prior_thread` to the entry's `thread_url`, or to
>   null where that is a review body or a general comment, and take the entry's `previous_id` as its id, and set the
>   entry's `status` to `fix_not_accepted`, with a `reason` that says what the evidence adds or what of the defect
>   remains.
> - Merge findings from different axes, or from the shards, read-gap shards, and seam reviewer of one axis
>   (`<axis>--<shard>.json`, `gap-<n>.json`, `seams.json`), that ask for the same change; keep the higher severity, the
>   evidence of both, any `prior_thread` and `answer`, and in `axis` the axes of both, joined by a comma.
> - A finding whose `prior_thread` is a thread that no `previous_findings` entry holds, opened by another reviewer: keep
>   it only where its evidence adds to what the thread already says, and drop it otherwise.
> - Where you drop a finding from `axes/previous.json`, set the `status` and `reason` of the `previous_findings` entry
>   it continues, if any, by the evidence that dropped it: `fix_accepted` where a fix removed the defect, `withdrawn`
>   where the evidence shows there was none, `unable_to_verify` where it cannot tell.
> - Each entry of `<work>/axes/gap-<n>-known.md` says that a finding of another file is wrong or reaches further than it
>   says. Check its evidence as you check a `fact`, and drop, narrow, or widen that finding by it.
> - Set the `origin`, `introduced_by`, and `disposition` of every remaining finding by `origin.md`, so that each defect
>   is traced once: a finding that continues an earlier one by *Carried findings* there, any other by its steps.
>   `split_out` is decided in the family step below. Rewrite the `proposed_solution` and `retest` of a claimed case by
>   `origin.md`. To run anything, add your own worktree first (`git -C <workspace> worktree add <work>/verify-wt <sha>`)
>   and run there, never in `<workspace>`.
> - Group the rest into classes: findings that likely share one root cause, so one fix addresses them together. Give
>   each class a title and a one-sentence root cause. A finding that shares a cause with no other has `class: null`.
>   Where one finding of a class carries the fix of the root cause, the `proposed_solution` of each other member whose
>   fix needs that cause names that finding and offers no fix of its own at the place the member was reported: an
>   author who defers the root cause would take that local fix, and it handles only the inputs the member names. It
>   says instead what becomes of the member if the root-cause fix is deferred: the member is deferred with it, or the
>   change takes out the decisions that depend on the cause.
>   Only `change` findings and `preexisting` findings with `disposition: extend_scope` join a class; the author fixes
>   neither of the others in this change.
> - Set each remaining finding's `family` from `families.json` (`[]` in a first round): the family whose property it
>   gets wrong at the family's sites, a new family where two findings of this round about what the code does share a
>   property and sites, or `null`. Add this round's members to each family, and mark it `recurring` by the rule in
>   *Track defect families* in `<skill dir>/SKILL.md`. Then check each fix, wherever its finding states it, against
>   *Content* in `finding-rules.md`, now that the families are known. Rewrite a fix that adds a case where that rule
>   forbids it. Decide `split_out` by `origin.md` for each family and for each architecture finding about a case list
>   whose `family` is `null`.
> - *Recheck suggestions*. After these edits, correct or remove any `suggestion` that no longer gives the whole fix.
> - Assign ids `F1`, `F2`, ... in severity order. Where `<previous>` or an entry of `previous_findings` has a finding
>   this one continues (same defect at the same place, or its `prior_thread`), keep that id. Number new findings after
>   the highest id used so far in this review: in the `review.json` of every earlier round, whose directories are beside
>   `<work>`, in this round's, and in the tags of every note of `<work>/notes.json`, a note outside any thread included.
> - In each `previous_findings` entry that a finding continues, matched by its `prior_thread` or, where that is null, by
>   the entry's `previous_id`, set `finding_id` to that finding's id, or to the id of the finding it was merged into;
>   delivery reads the severity of what remains from it.
>
> Write `<work>/review.json` by `<schema>`: every field of `<work>/review-head.json` as it is, except the
> `previous_findings` entries changed above, plus `findings`, `classes`, and `families`. Reply with: findings kept per
> severity, findings dropped with a one-line reason each, the classes, and the recurring families.

## Merge brief

After the sweeps of *Run the sweeps* in [the sweep reference](sweep.md) reply or fail, give this to one fresh subagent.
`<name>` in it stands for the name of each sweep, as the sweep reference defines it, so the brief names every sweep's
files:

> You verify the results of family sweeps and merge them into a pull request review. Read
> `<skill dir>/references/verify.md`, `<skill dir>/references/finding-rules.md`, and
> `<skill dir>/references/origin.md` first.
> The verified review is `<work>/review-verified.json`. The sweeps wrote `<work>/sweeps/<name>.json` (findings),
> `<name>-sites.md` (the sites of each family's property, right and wrong), and, where they found that a finding of the
> review is wrong or reaches further, `<name>-known.md`. The review input is `<work>/input.md`; the code at the reviewed
> head is in `<workspace>`; the change is `git diff <base>...<head>`. Out of scope: `<exclusions or "nothing">`. The
> earlier round's result, if any, is `<previous>`. To run anything, add your own worktree first
> (`git -C <workspace> worktree add <work>/merge-wt <sha>`) and run there, never in `<workspace>`.
>
> 1. Check every finding of the sweeps by steps 1–7 of the verifier's brief in `verify.md` and by its rule on a finding
>    that raises again a `previous_findings` entry, and set its `origin`, `introduced_by`, and `disposition` by
>    `origin.md`.
>    `<naive-reader severity>`
> 2. Merge a sweep finding that asks for the same change as a finding of the review into that finding: it keeps its id,
>    the higher severity, the evidence of both, any `prior_thread` and `answer`, and the axes of both. Check each entry
>    of a `<name>-known.md` file as you check a `fact`, and drop, narrow, or widen the finding it names by it. Where you
>    drop or merge a finding, remove its id, or put in the id it merged into, wherever this round's review names it: a
>    class, the members and `root_cause` of a family's entry for this head, and the `finding_id` of a
>    `previous_findings` entry; entries for earlier heads stay as they are. Where a dropped finding continued a
>    `previous_findings` entry, also set that entry's `status` and `reason` as the verifier's brief says for a finding
>    dropped from `axes/previous.json`.
> 3. For each root-cause finding, the one whose `proposed_solution` lists every site of a property: check the list
>    against the site table, and check that the mechanism it proposes computes the property right at every wrong
>    site. Put it and the members of its family that this round keeps and that may join a class (`change` findings, and
>    `preexisting` ones with `disposition: extend_scope`) into one class, the class most of them already
>    share or a new one, with a `root_cause` that names it, and rewrite the members' `proposed_solution` by the class
>    rule of the verifier's brief, except in a `split_out` family, whose members keep the two-line form of `origin.md`.
>    Apply *Recheck suggestions* from the verifier's brief to every finding changed by the merge.
> 4. Add the new findings to the family's entry for this round's head in `families`, which you add where the family has
>    none, with the members the sweep found, possibly none. Add to the family's `sites` the symbols of the site table
>    that it lacks, set the entry's `swept` to `true`, and its `root_cause` to the id of the root-cause finding of its
>    property, where the sweep wrote one. Write the site table, as you checked it, to the entry's `site_verdicts`: one
>    row per site with its symbol, `path:line`, verdict, and the id of the finding that reports a wrong site, as step 5
>    assigns it.
> 5. Give each new finding its id by the id rule of the verifier's brief; this round's `review.json` there is
>    `<work>/review-verified.json`. Then set `finding_id` in the `previous_findings` entries by the brief's rule on that
>    field.
>
> Write `<work>/review.json` by `<schema>`: `<work>/review-verified.json` with these changes. Reply with the findings
> kept per severity and family, the merges, the findings changed by a `<name>-known.md` entry, and the findings dropped
> with a one-line reason each.
