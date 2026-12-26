# Origin of a finding

The verifier reads this file, and the recheck of earlier findings reads *Carried findings* below; the axes do not read
it. An axis records a defect without deciding whether the change made it, and the verifier decides once per finding,
here. Decide which commit made the defect, not which hunk shows it: a defect on a line the change rewrote can still be
older than the change.

`input.md` names the branch the change merges into, and, under *Stack*, the other open requests whose commits the
reviewed range carries or builds on. `<merge-base>` below is `git -C <workspace> merge-base <base> <head>`, where the
diff starts: `<base>` can hold later commits of the target branch, and a defect they fixed is not one this change made.
Take the steps in order and stop at the first that decides: each costs more than the one before it.

1. **The diff decides.** Where the diff itself shows that the change made the defect, the origin is `change`. So is a
   case the change claims to handle, in its description, a commit message, or the issue it closes, however old the code
   that breaks it: the claim is new. For such a case, still read `<merge-base>` as in step 2, to choose its remedy
   below. A defect that no claim of this change covers goes to step 2 instead where it lies in older code that the added
   lines reach, move, or rewrite, or where *Stack* lists a request whose commits the reviewed range carries. Most
   findings stop here.
2. **Reading the base decides.** Read the code the defect lies in at `<merge-base>`
   (`git -C <workspace> show <merge-base>:<path>`). Where the defect is absent there, `git blame <head> -- <path>` over
   the defective lines names the commit that made it; go to step 4. Where it is present, go to step 4 as well, with the
   defect older than `<merge-base>`.
3. **Running the base decides.** Only where reading cannot settle step 2, run the probe at `<merge-base>` in your
   worktree, one worktree for all such findings. Where the run cannot settle it either, the origin is `change` with
   `confidence: medium`, and an `inference` in `evidence` says which part could not be checked.
4. **Attribute it.**
   - Where *Stack* is empty, a defect absent at `<merge-base>` is `change`, and one present there is `preexisting`.
   - Where blame names a commit that *Stack* lists under another request, the origin is `stack`; where it names a commit
     of this request alone, the origin is `change`.
   - Where `<base>` is the head of another open request and the defect exists at `<merge-base>`, read the branch the
     stack merges into the same way, at its merge base with `<base>`: a defect absent there is `stack` too, and blame at
     `<merge-base>` names the commit and *Stack* the request.
   - Where *Stack* is not empty and the defect is missing code, such as an unhandled case or a deleted check, blame has
     no line to name. Where the branch the stack merges into does not have the defect, read the head of each request in
     *Stack* from the bottom up, and run it only where reading cannot settle it: the first one where the defect appears
     made it, and this request did where none has it.
   - A defect on the branch the stack merges into is `preexisting`.

   Set `introduced_by.commit` where one commit makes the defect: blame names it for every line the defect needs, or
   the probe fails at that commit and passes at its parent. Where the defect needs lines of several commits, set it
   only after such a run. Set `introduced_by.request` for `stack` to the URL of the request.

Drop a `preexisting` or `stack` finding, a carried one included, whose defect is present at `<merge-base>` and absent at
`<base>`, and a `preexisting` one absent at the tip of the branch the stack merges into: a branch this request goes into
has fixed it since. A defect that the next paragraph makes `change` stays.

A `preexisting` defect that the change makes worse, claims to fix, or claims behavior it breaks is `change`. Its
`evidence` states what `<merge-base>` gives and what the head gives for the reproducer's input, or, where the finding
has no reproducer, for the case or the text it quotes, so that the author sees what the change added to a defect that
was already there. For any other `preexisting` finding choose a `disposition`:

- `extend_scope`: the change's purpose reaches the defect. The code the change modifies meets a case it does not
  handle, handling the case takes a few lines in the files the change already touches, and it needs no decision the
  change has not already made. `proposed_solution` states the handling, or `suggestion` shows it.
- `follow_up`: everything else, such as a defect in older code that the changed code calls or passes data to, or a case
  whose handling needs a design decision, another component, or more code than the change itself. `proposed_solution`
  states the fix the follow-up issue asks for.

A case the change claims to handle beyond the problem it sets out to fix, which fails at `<merge-base>` too, leaves the
author two ways out: handle the case, or withdraw the claim. `proposed_solution` asks for the handling where the
handling meets the conditions of `extend_scope` above. Otherwise it asks to narrow the description or commit message to
the cases the change handles, or to replace a link that closes an issue with one that leaves the issue open, and names
where the other cases go: the open issue, the follow-up of a `preexisting` finding with the same cause, or a new issue
the author files. `retest` accepts either outcome, unless the narrowed claim would leave the change without its purpose,
as when the closed issue's own reproducer still fails: then `proposed_solution` and `retest` both ask for the handling.

A `change` finding has no `disposition`, except `split_out`: the change makes the defect, and the fix that removes its
cause belongs in a change of its own. Choose it where all of these hold:

- the defect is a wrong answer for a property the change decides, and the finding is in a `recurring` family or is an
  architecture finding about a case list;
- computing the property needs a design decision the change has not made, another component, or more code than the
  change's own purpose;
- the property is not what the change's description or linked issue sets out to fix, so the change keeps its purpose
  without it.

`proposed_solution` is then two lines. `In this change:` names what to take out so that the change no longer decides
the property where it cannot compute it (the checks it adds that depend on it, the cases it lists for it), keeping the
checks whose context the code already knows. `Separate change:` names the change that computes the property, which a
follow-up issue tracks once delivery files it. `retest` names the neighbors and accepts for each either the answer at
`<merge-base>` or the answer the property gives, so that both the narrowing and a full fix pass it. A `split_out`
finding keeps its severity, so the change does not merge until it is narrowed.

Where the finding has a family, decide `split_out` for the whole family: every `change` member whose location the
narrowing takes out is `split_out` with the same `Separate change:` line, and a `preexisting` member of the family is
`follow_up` with the same fix in its `proposed_solution`. Delivery files one issue for them all.

## Carried findings

A finding carried from an earlier round whose defect remains, open or deferred to a follow-up issue, keeps its
`origin`, `introduced_by`, `disposition`, and `follow_up_url`, and its deferral stands. Two decisions can still change
the `disposition`: an author who chose the follow-up for an `extend_scope` finding made it `follow_up`, and the family
can be `split_out` by the rule above.

Where this request has since that round made the defect worse, or now claims to fix it or claims behavior it breaks, the
deferral ends, and a `preexisting` or `stack` finding becomes a `change` finding, with `introduced_by`, `disposition`,
and `follow_up_url` null. Either claim has to be about this request, and can stand in one of its own commit messages,
its description, an issue it closes, or a reply by its author. A reply that says only "fixed" is about this request; one
that credits another request or the base branch is not. A commit of the base branch or of another request in *Stack*,
which a merge or a rebase brought into the range, is not this request's.
