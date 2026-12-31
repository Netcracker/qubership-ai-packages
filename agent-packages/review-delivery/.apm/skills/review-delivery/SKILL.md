---
name: review-delivery
description: Render a finished code review (a review.json file) as a chat report, a ledger file, an email, a GitHub pull request review, or GitLab merge request discussions, and publish it with the user's authorization. Use when a review skill hands over its review.json, or when the user asks to post, draft, email, or write out the findings of a review that already ran.
---

# Deliver a code review

This skill turns a finished review into the form the user asked for. It does not review: it never adds, drops, or
re-grades a finding, and it never reads the code to decide whether a finding holds. The one field of `review.json` it
writes is `follow_up_url` (see *Follow-up issues*). Its input is a `review.json` that
follows [the schema](schema/review.schema.json), written by `adversarial-code-review` or by another review skill.

Read the file and check it against the schema before rendering. A file that does not validate goes back to whoever wrote
it, with the failing field; do not repair it here. So does a file in which two parts it would publish contradict each
other, within one finding or across findings, with both passages quoted: a proposed solution and its own `retest`, two
findings that ask for opposite results, a class's shared fix and a member's own fix, or a proposed solution that
instructs a step it then says fails. Parts contradict where no single change satisfies both; parts that differ only in
how much they ask do not. Never pick one reading. This check gates an email and a platform write; the chat report and
the ledger still render such a file, and the chat report quotes the contradiction under *Needed to complete the
review*.

## Choose the renderer

Render what the request names. With no request, render the chat report. The ledger is written whenever the chat report
is: the chat report points at it.

| Renderer | Output | Writes outside the machine |
| --- | --- | --- |
| chat | the report in the conversation | no |
| ledger | `ledger.md`, every finding, grouped by class | no |
| email | `email.md`: a subject line and a plain body the user sends | no |
| GitHub | a pending or submitted review on the pull request | yes |
| GitLab | Draft Notes or published notes on the merge request | yes |

Only the last two need authorization (see *Publish to a platform*).

## Rules for every renderer

**Language.** The chat report uses the language of the user's request. The ledger is in English, the language of
`review.json`, because a script renders it. An email and a platform publication are in English unless the user names
another language. Translate headings and labels; keep identifiers, paths, severities, result labels, and the words
`Reviewed at` as they are: the next round finds the reviewed head by them.

**Every finding is rendered.** There is no cap on the number of findings: the user reads the draft and deletes what is
not worth sending. The exceptions are held findings (next paragraph), findings an earlier round already settled, which
appear only under *Previous findings*, and the findings *Findings the change did not make* keeps off the platform.

**Held findings.** A finding with `gate: code_settled` asks for something that the next round of fixes would redo:
squash the commits, rebase, reword a commit message, retitle the request, or shorten its description. While any other
`major` finding (one with `gate: none`) is open, do not publish it: the pull or merge request goes back to the author,
and the next round changes the history and the description anyway. With none, it may merge after this round, so publish
the finding. A finding counts here where it has `origin: change` (or no `origin`): no other finding sends the request
back. Only a `change` finding is ever held. An earlier thread that `previous_findings` lists as `fix_not_accepted`
counts at the severity of the finding its `finding_id` names, and as open where it names none in this file. Held
findings are not counted in the result line of an email or a platform publication, which shows only what it publishes.
The ledger lists them in their own section, so nothing is lost, and the chat report counts them on its own line.

**Order.** Major before minor before nit; within a severity, by id, which the verifier assigns in severity order. In the
ledger, by class first, and the classes, with the findings without a class as one more group, by their highest severity.

**Result line.** The same form in every renderer that shows it, with every severity counted, zeros included; *Held
findings* says where held findings are not counted. It counts only
findings with `origin: change` (or no `origin`): the others do not decide the result. A GitHub review
shows it only where the review is sent as `COMMENT` (see *Content*):

```markdown
Result: REQUEST_CHANGES (1 major, 2 minor, 3 nit)
Result: APPROVE (0 major, 1 minor, 0 nit)
Result: REVIEW_INCOMPLETE
```

`REVIEW_INCOMPLETE` has no counts, because the totals may be incomplete, and is followed by `Coverage: <coverage_gap>`.
Never write `Coverage: complete`.

**One finding**, in an email and on a platform: the first line, then these parts in this order, each where it is not
empty: the `answer`, in a reply (*Synchronize discussion state*); `Problem:`; the reproducer; `Proposed solution:`;
`Accepted when:`; the suggestion; and the `Follow-up:` paragraph of *Findings the change did not make*. The rules below
say when each part is empty.

```markdown
**F36 minor** The import error copies every rejected row's reason, unbounded and unescaped, into each failed batch.

Problem: a batch of 50000 bad rows gives a 9 MB error; a raw newline from a CSV field reaches the log as is; the warning already listed the same rows.

Proposed solution: cap the list at N reasons with "and M more", quote each value, and drop the list from the error or from the warning.
```

- The first line is the tag and the claim. A collapsed thread and a notification email show only that line, so the
  claim, from `title`, is a sentence that stands alone. There is no separate title line. A reply may shorten the claim
  (*Synchronize discussion state*); it still stands alone, and a question stays a question.
- The tag is `**F<id> <severity>**`: the id, the severity in lowercase, and nothing else in bold. `confidence: medium`
  adds `, medium confidence` inside the bold; `high` adds nothing. `kind: question` adds `, question`, and the claim is
  worded as a question: `**F1 minor, medium confidence, question**`. The tag stays in English whatever the language of
  the rest, so that an agent can match a comment to its finding with `^\*\*F(\d+) (major|minor|nit)\b`.
- `Problem:` is `problem` followed by every `evidence` item, each fact said once and none restating the first line: an
  item whose fact `problem` or the first line already states adds only its locator. The locator is what lets the author
  find the item: another file of the reviewed project as a `path:line` linked at the reviewed head; anything outside the
  reviewed repository or revision by its `url`, or, where it has none, such as a local copy of a specification, by its
  source, version, section, and a quotation; text that can change, such as a description or an issue, by the phrase it
  quotes; a run by what it showed and the command that reproduces it. An item with no such locator whose fact is already
  said is left out; one whose fact is new is rendered as it stands, without a path the author cannot open, and nothing
  is added. Where `problem` is empty, the review judged the first line enough: the paragraph is then one sentence that
  gives the locators of the items outside the lines the comment is on, and is absent where every item is on those lines.
- A code block, a suggestion included, is fenced with more backticks than the longest run of backticks inside it. A
  `reproducer` is a code block tagged with its `language`, after a lead-in that says what the block is, read from the
  block and the finding: `Reproducer:` where it shows the current wrong result, `Test to add:` where it is the case a
  missing test needs, `To check:` for the scenario of a question. Where the file does not tell which, the lead-in is
  `Example:`, so that no lead-in claims a run the file does not show. A code block of more than 10 lines, here or in
  `Proposed solution:`, goes in a collapsed block whose summary is its lead-in, so the comment still reads in a few
  lines:

  ````markdown
  <details><summary>Test to add</summary>

  ```python
  …
  ```

  </details>
  ````

  An email has no collapsed blocks: there it is the lead-in and the code block.
- `Proposed solution:` is from `proposed_solution`, never a restatement of a fix the first line names or the suggestion
  shows. Where it is empty, the paragraph is absent. A code block inside it keeps the sentence the producer wrote before
  it, and the renderer adds no lead-in. A finding whose other parts are all empty is its first line alone, which then
  names the fix too: ``**F12 minor** The migration adds `orders.customer_id` with no index; add one, as the other
  foreign keys have.``
- `Accepted when:` is from `retest`: what it asks beyond what the first line, `Problem:`, the reproducer, and `Proposed
  solution:` already say, in the author's terms. That is the further inputs and the results they must give, the controls
  that must keep theirs, the outcomes it accepts besides the proposed one, and, for a question, the answer that settles
  it. It is one paragraph, of whatever length that takes. A command the author can run to check the result stays; a file
  of the review's work directory does not (*The review's own material*). It is absent where nothing is left, such as
  where `retest` only restates the proposed solution or only names other findings. The ledger keeps `retest` whole.
- A `suggestion`, in an inline comment that is not a reply to an earlier thread, is the platform's suggestion block,
  which the author applies with one click (each platform reference says how), and needs no lead-in. Anywhere else,
  such as in an email, in a reply, or where the platform cannot take the suggestion, it is a code block tagged with the
  file's language, after `Suggested change:`. A nit is often the first line and this block alone:

  ````markdown
  **F28 nit** The second `margin` declaration overrides the first; keep one.

  ```suggestion
    margin: 1rem 0;
  ```
  ````

- ``Introduced in [`<short sha>`](<commit url>).`` ends the `Problem:` paragraph, or forms it where it would be absent,
  in a `change` finding whose `introduced_by.commit` is set, where the reviewed range has more than one commit and
  `problem` does not name that commit already: it shows which earlier fix broke the case.
- In an inline comment or a reply, the first mention of another finding that this publication carries links to it: to
  its `prior_thread` (`[F22](<prior_thread>)`), or to the line of its inline comment, linked at the reviewed head, or,
  for a finding on removed lines, at the old side of the reviewed diff (the merge base for a three-dot diff); a finding
  in the general comment is named with "in the general comment". The general comment links an id to its `prior_thread`
  where it has one; an email keeps finding ids plain. No publication names by id a finding of this file that it does not
  carry, such as a held finding, or one that *Findings the change did not make* keeps off the platform: the sentence
  says in words what the fix depends on.
- The lead-ins (`Problem:`, the reproducer's, `Proposed solution:`, `Accepted when:`, `Suggested change:`) are plain
  text, not bold.
- Each paragraph is one line, with no hard wraps: the platform wraps it.
- A finding with `origin: preexisting` adds `, pre-existing` to the tag, after the severity, and changes its last
  paragraph (see *Findings the change did not make*).
- An inline comment carries no location: the platform shows it. Anywhere else, the location follows the tag:
  ``**F50 nit** `internal/x.go:122`, outside the diff: …``. A finding with no location names what it is about in the
  claim (the description, a commit message).

Word an `evidence` item with `basis: inference` conditionally (`can`, `may`, or the condition it depends on). In a
finding with `confidence: medium`, an `evidence` item that states what the review assumed or could not observe is
rendered whole, never cut to its locator; where no item states one, the renderer adds none. Add nothing to a finding
that the file does not say: its length is the review's decision. The tone is direct and neutral: no praise, thanks,
apology, greeting, or closer, and no softening of a defect.

**Scope.** Near the result, state `scope_exclusions`, where not empty, once as `Out of scope: …`, naming what was not
reviewed and not who excluded it, and `unchecked`, where not empty, as `Not checked: …` on the next line, or alone. The
reader must know what was not reviewed.

**The review's own material.** An email or a platform publication cites only what the author can open. It keeps the
finding ids (`F12`), what publication requires word for word (the tag, the result label, a status in *Previous
findings*), and the identifiers of the reviewed project. The rest of the review's bookkeeping means nothing to the
author, and a label the author has to learn makes every comment that uses it unreadable on its own: the ids in `classes`
and `families`, the values of `fix_shape`, `shape`, and `disposition` (`adds_case`, `split_out`), round numbers (write
"my previous review"), axis names, shorthands the run coined (a term the file uses that neither the reviewed project nor
the author's messages use), refs that exist only where the review ran, and files of the review's work directory, such as
a probe log or a list of the sites a sweep checked. Where a part of a finding or a `reason` carries one, reword that
sentence to say what it stands for, such as the inputs another case would miss or the finding that carries the fix, and
a file of the run to what the run showed and the command that reproduces it, where the file says so; where it does not,
leave the path out and add nothing. A family's `name` may stand in for that wording only where the author, an issue, or
another request already uses it. Before each write, search its body for the ids, values, refs, and paths in this list
(the ids and values outside code spans and blocks, the refs and paths inside them too), and read it for the shorthands.

## Findings the change did not make

A finding's `origin` says whose defect it is. The author of this change owes a fix only for `change` findings, so a
comment on any other has to say so, and the comment for a defect that is older than the change points at the issue
that tracks it rather than asking for a fix here.

| `origin` and `disposition` | Email and platform |
| --- | --- |
| `stack` | Not published on this request. |
| `preexisting`, `extend_scope` | Published, with the last paragraph below. |
| `preexisting`, `follow_up`, with `follow_up_url` | Published, with the last paragraph below. |
| `preexisting`, `follow_up`, no `follow_up_url` | Not published. |

The last paragraph of a published `preexisting` finding, in place of `Proposed solution:`, `Accepted when:`, and the
suggestion:

```markdown
Follow-up: this fails before this change too, so I filed <follow_up_url> to fix it separately.
```

- Write `filed` where this delivery filed the issue, and `it is tracked in <follow_up_url>` where it already existed.
- For `extend_scope`, keep `Proposed solution:` and the suggestion, and add the choice after them: `Follow-up: this
  fails before this change too. If you like, fix it here, or file a separate issue for it; or I can file a follow-up
  issue.` Where `follow_up_url` is set, the author already chose the follow-up: render it as `follow_up`.
  Where `target.platform` is `local`, leave out the offer to file an issue.

A `change` finding with `disposition: split_out` is the author's to fix, and is published like any `change` finding.
Its `proposed_solution` has two lines, `In this change:` and `Separate change:`; render them as two lines under
`Proposed solution:`, and end the comment with `Follow-up: <follow_up_url>` where an issue tracks the separate change.
In the chat report its tag ends with `, split out`: `**F4 major, split out**`.

### Follow-up issues

Before the first email or platform write, and in the chat report when nothing is published, ask once about every
`preexisting` finding with `disposition: follow_up` and no `follow_up_url`, about every family of `split_out` findings
with no `follow_up_url` (one issue per family, from its `Separate change:` line), and about every `split_out` finding
with no family and no `follow_up_url`. A `preexisting` member of a `split_out` family shares the family's issue and gets
no question of its own. Where there is such a finding and `target.platform` is `local`, there is no tracker to file in:
say so in one sentence in place of the question.

> F7 and F9 are older than this change. File a follow-up issue for each, and link it from the review?

For a `split_out` finding:

> F4 asks to fix the other renderers in a separate change. File an issue for it, and link it from the review?

Filing writes to the tracker, so it needs this answer even where publication is already authorized; a draft mode
authorizes no issue. Where the user agrees, for each issue:

1. Load `problem-report-authoring`, and the developer-style skill of the language the issue is written in
   (`english-developer-style` for English). It searches for a report that already exists and writes the issue from the
   `title`, `problem`, `evidence`, `reproducer`, `introduced_by.commit`, `proposed_solution`, `suggestion`, and `retest`
   of every finding the issue covers, at the reviewed head's revision.
2. File the issue in the repository that `problem-report-authoring` finds owns the defect, or link the report its
   search found.
3. Set `follow_up_url` in `review.json` on every finding the issue covers, and render the ledger again.

Where the user declines, a `preexisting` finding stays in the chat report and the ledger, and is not published: a
comment that names an old defect with no issue to track it asks the author for a fix the change does not owe.

A `stack` finding belongs to the request its `introduced_by.request` names. The chat report lists it under that
request and offers to review that request together with this one, as a stack: the stack review moves the finding to
that request.

## Chat report

```markdown
# Review: <title>

Result: REQUEST_CHANGES (1 major, 2 minor, 0 nit)
Revision: <GitHub: base...head | GitLab: base=<sha>, start=<sha>, head=<sha>>
Out of scope: <scope_exclusions, when present>
Not checked: <unchecked, when present>
Held until the code is settled: <n> findings (in the ledger)

## Previous findings

Fixed since the previous round: <n>.

- [<short reference>](<thread_url>): <status>; <reason, with the decisive replies linked; for a disputed `major`,
  the assessment of each counterargument>.

## Main problems

1. <class title> (<highest severity>): <root cause>. Findings F1, F4, F9.
2. ...

## Findings

- **F1 major** `path/to/file:42`: <claim>
- **F2 minor, medium confidence** ...
- **F8 minor, pre-existing** `path/to/file:120`: <claim>

## Older than this change

- **F7 minor, pre-existing** `path/to/file:88`: <claim>. Follow-up issue: <follow_up_url, or "not filed">.

## Made by other requests

- <introduced_by.request>: **F9 major** `path/to/file:17`: <claim>.

## Needed to complete the review

- <open question and why it can change the result>
```

*Previous findings* counts the `fix_accepted` threads and lists every other one with its reason. The ledger links the
`fix_accepted` threads on one line, and `review.json` keeps their reasons.

*Main problems* lists the classes, ordered by the highest severity among their findings, so the author sees the few
causes before the many symptoms; it is absent when no class has two findings. *Findings* gives each finding one line:
its tag as in *One finding*, its location, and its claim in the request's language. The problem and the proposed
solution are in the ledger, which the chat report does not repeat. *Findings* holds the findings the author is asked
to fix in this change: `change` findings, and `preexisting` findings with `disposition: extend_scope` and no
`follow_up_url`. The other `preexisting` findings go to *Older than this change*, the `stack` findings to *Made by
other requests*, and the question from *Follow-up issues* follows them.
Omit an empty section. End with the path of `review.json`, and of every file this delivery wrote.

## Ledger

The ledger is the input of whoever fixes the findings, and it keeps everything the chat report folds: the class of each
finding, its axis, its evidence, its `retest`, and the held findings. Render it with the script; do not write or edit
it yourself:

```bash
<skill dir>/scripts/render-ledger.py <review.json>
```

It writes `ledger.md` next to `review.json` and prints the path. Its classes hold the same findings as the chat report's
*Findings*, and its *Older than this change* and *Made by other requests* sections the rest. Where it exits with status
2, `review.json` lacks a field the ledger reads or holds values that exclude each other, such as `approve` beside a
`major` finding the change makes; send the file back with the message, as for a file that does not validate.

## Email

`email.md` holds a `Subject:` line (`Review of <title>: <result line>`), a blank line, and a plain-text body: the
result, the revision, the out-of-scope and not-checked lines, the recurring causes and open questions as *Content*
words them, then the findings in the order above, in the *One finding* form without the bold markers. Each location
is a link to the line at the reviewed head
(`https://github.com/<repo>/blob/<head>/<path>#L<line>`, or the GitLab `/-/blob/<head>/<path>#L<line>` form), and a
location on the `old` side to the line at the old side of the reviewed diff (the merge base for a three-dot diff).
Held findings, and those *Findings the change did not make* keeps off a platform, are left out, as on a platform.
Sending is the user's step.

## Publish to a platform

### Authorization and attribution

Select the mode once. A reply that names publishing, in any words ("publish", "post it"), authorizes immediate
publication, and a bare "yes" or "go ahead" to the question below names neither mode; "draft" or "prepare comments"
authorizes an unpublished draft. Other replies authorize no write. If the target is a GitHub or GitLab request and no
mode was selected, ask after a completed `APPROVE` or `REQUEST_CHANGES` result:

> Publish now (this `<approves the pull request>`) or prepare a draft? To include `Assessed by`, explicitly confirm that
> you personally reviewed the report and agree with its findings.

The words in parentheses name what publication does to the state of the request besides adding comments: it approves the
request, requests changes, or revokes the approval the account gave earlier. Leave the parentheses out where it does
none of these, as on a pull request the account itself opened.

Publication, the submission of a draft included, gives the request the state `result` calls for, an approval included,
with no separate consent. One case is the user's to decide: `result` is `request_changes`, and no `major` finding of the
change is left to publish, and none was skipped only because its open thread already says the same. Ask whether to
request changes, approve, or only comment; with only a comment, change no approval. On a pull request the account itself
opened, GitHub takes only a comment, so do not ask. *Content* says whether the general comment has a result line.
`review.json` keeps its `result`.

Where this delivery already left a draft on the platform, publishing means submitting that draft, by *Submit the draft*
of the platform reference, with its inline comments and replies as they stand: the user may have deleted or reworded
them, and rendering or posting them again would undo that. Only the general comment is rendered again, where a comment
is gone. Everything else publication does in immediate mode follows the submission: the replies that *Synchronize
discussion state* asks for on an entry that no finding continues, such as the explanation of a withdrawn claim, then the
discussion states, and the request's state. A finding's reply that is gone from the draft was deleted by the user: do
not post it. A draft is this delivery's, also when an earlier session wrote it, where each comment in it opens with the
id of a finding in this `review.json` or is the general comment, whose `Reviewed at` line names `revision.head`.

Do not ask after `REVIEW_INCOMPLETE`, repeat an answered question, or follow up on an ambiguous answer. Once authorized,
publish or draft without asking to confirm it again. A question that this skill puts before a particular write is not
such a confirmation, and is still asked.

Include `Assessed by: <publishing account display name, or exact login>` only with explicit confirmation of both
personal review and agreement. Publication authorization, generic approval, or agreement alone is insufficient; omit
the line without asking again. Resolve the publishing account on the target host and never attribute the review to
the user without that confirmation.

### Synchronize discussion state

Only resolve or reopen discussions whose first comment was authored by the publishing account on the same host
(`thread_author`); prefer account IDs. Human or model origin and signatures do not matter. Later replies do not transfer
ownership. Unknown or other original authors mean no state change, even when platform permissions allow it. A
`previous_findings` entry whose `thread_url` is a review body or a general comment has no discussion to change:
*Previous findings* of the general comment reports it.

Follow-up publication authorizes these operations. In chat, ledger, email, and draft modes, leave published discussions
untouched. Resolution neither approves the request nor dismisses a review.

| `previous_findings` status | Action on an owned discussion |
| --- | --- |
| `fix_accepted` | Resolve without a courtesy reply. |
| `withdrawn`, `resolved_by_clarification` | Explain the reason when retracting a claim or the reason is unclear; then resolve. |
| `fix_not_accepted` | Reply, then keep open or reopen after verifying the reply. Where a finding continues the thread (`prior_thread`), its comment is the reply; otherwise the reply says what is new: the condition, impact, or counterargument assessment the thread does not have yet. |
| `scope_deferred` | Explain and link `follow_up_url`, then resolve without claiming a fix. |
| `unable_to_verify` | Preserve state; request evidence only when the author can supply it. |

A finding with `prior_thread` set is a reply in that thread, not a new comment. Its `answer`, where set, is the
paragraph after the first line, with no lead-in, so the author reads the reply to their question before the finding's
parts. The reply leaves out what the publishing account's earlier comments in the thread already say and the author has
not disputed, and does not restate the author's own reasoning back to them. That covers every part of *One finding*, the
suggestion and the `Follow-up:` paragraph included: the unchanged parts together
become the shortened claim on the first line and at most one sentence that says the rest still holds, and a deferral the
author filed an issue for is one line. A part the author disputed stays, and the reply answers the dispute. In draft
mode the reply goes into the draft too, as each platform reference describes, never as an immediate reply. With no new
evidence, skip equivalent replies and state changes already satisfied.

### Content

Publish each finding once: in its thread where `prior_thread` is set (*Synchronize discussion state*), otherwise inline
at its `location`, or in the general comment where it has no location or `in_diff: false`.

In the one case that *Authorization and attribution* makes the user's to decide, asked or not, the general comment has
no result line, unless the user chose to request changes. Otherwise, on GitLab, start it with the result line. On
GitHub, leave it out for `APPROVE` and `REQUEST_CHANGES`: the state of the submitted review (approved, or changes
requested) shows the decision. Keep it where the review is sent as `COMMENT`, which shows no decision: for
`REVIEW_INCOMPLETE`, and on a pull request the publishing account opened (`references/github.md`). The rest of the
general comment is only these parts, in this order:

```markdown
Out of scope: the retry rules of `docs/decisions/0012-retries.md`, which an earlier request implements.
Not checked: an export that runs while invoices are still being posted; no test of this change runs the two at once.

Two things block the merge for me. An invoice with no line items now fails the export of its whole batch (F31), and no test exports a batch that holds such an invoice (F33).

F35 and F47 are one change: build the batch summary line in a fixed order, and pin the whole line in its test.

F31 and F44 are one cause: one invoice the export cannot render drops the whole batch. F31 asks for one export result per invoice, which covers both.

Should an export whose every invoice fails still write an empty file? The answer decides whether F44 is a defect.

**Not inline**

**F40 minor** Two log texts quoted in the description and the top commit differ from what the code emits.

Problem: …

**F50 nit** `internal/billing/export_test.go:122`, outside the diff: the comment on flush says it writes "every invoice of the day", which no longer holds for batches.

Reviewer model: claude-opus-5-5

Reviewed at [`0c8d9fd3`](https://github.com/<owner>/<repo>/compare/3c85f644...0c8d9fd3).
```

The parts are paragraphs with no headings, except the lead-in of *Not inline*, and each is absent when it would be
empty:

- *Out of scope* and *Not checked*: one line each, first (*Scope*).
- *Previous findings*: the entries whose status the author learns nowhere else, one line each: `- [F6](<thread_url>):
  <status>; <reason>`, with the entry's `previous_id`, or `thread` where it has none, as the link text. These are the
  threads the publishing account does not own and the findings it sent in a review body, which has no thread to answer
  in; in both, only a status other than `fix_accepted`, and only where no published finding of this round continues the
  entry. An owned thread is resolved or answered in place (*Synchronize discussion state*), so the general comment does
  not repeat it.
- *What blocks the merge*: one clause for each published `major` finding of this change, saying what goes wrong for
  which input in the author's terms, with its id in parentheses, in the order of *Order*. A commit hash or the inner
  workings of a method do not belong here; the inline comment carries them. Past five such findings, the first five get
  their clauses and the rest one sentence that names their ids; a count in the lead-in counts them all. This part never
  groups findings by class; *Shared fixes* does.
- *Shared fixes*: one sentence per class with at least two published findings, saying which one change resolves them,
  with their ids. A class left with one published finding is dropped, because that finding already
  stands on its own; a held finding, or one whose comment the user deleted from a draft, is not published.
- *Recurring cause*: for each family marked `recurring` with at least two published members, one or two sentences in
  place of the *Shared fixes* sentence of the class those members share: the property the code gets wrong, in the
  author's terms, every published member whose fix is that cause's by id, and the finding that carries the fix of the
  cause (the `root_cause` of the entry for `revision.head`), where it is published. It looks forward: it does not
  retell the author's earlier fixes or link their commits.
  The members' comments carry no mark of the family, and the sites the sweep checked stay in the ledger.
- *Open questions*: each `open_questions` entry that no published finding already asks, once, as a question, with why
  its answer can change the result.
- *Not inline*: the findings without `prior_thread` that cannot be placed inline, each in the *One finding* form, with
  the location and the reason after the tag, and nothing between them.
- *Reviewed at*, last: the head as a link to the reviewed range. Before it, each a paragraph of its own, stand `Assessed
  by`, and `Reviewer model: <reviewer.model>` where `review.json` records the model. On GitHub the link is
  `https://github.com/<owner>/<repo>/compare/<base>...<head>`: the pull request's files view accepts only its own
  commits, and the base is not one. On GitLab the link is `<project web_url>/-/compare/<base>...<head>`.

Write the general comment to `review-body.md` next to `ledger.md`, and give the user its path with the review's URL. The
GitHub web UI does not show the body of a pending review, and the text of its submit dialog replaces that body, so for a
GitHub draft tell the user to paste `review-body.md` into the dialog and which of its options to choose (`Comment`,
`Approve`, or `Request changes`, by the event that **Publish** in `references/github.md` gives), or to ask for the draft
to be submitted here.

Do not copy inline findings, their problems, or pointers such as "See inline comment" into the general comment.

The user may delete inline comments and replies from a draft before submitting it. When they ask for the general comment
again, read the draft's comments back from the platform first (each platform reference says how), match each to its
finding by the tag, and render the general comment again as above, leaving out every finding whose draft comment, inline
or a reply, is gone.

### Write protocol

Write each request body and JSON payload to a file with the agent's file-writing tool, or build the JSON with a script
that serializes the strings, never through a shell heredoc or a quoted command-line argument. A finding's text carries
backticks, `$`, and quotes: an unquoted heredoc runs the backticks as commands and expands the `$`, and the published
comment loses its code spans.

For every platform write:

1. Reread the platform revision. If any of its commits differs from `revision` (`base`, `head`, and on GitLab `start`),
   stop: the positions and the diff were computed against that revision, and the review has to run again. For a write to
   an earlier thread, a draft reply included, also reread the thread: skip a duplicate action, and write nothing there
   where it holds a note later than `threads_read_at` that this delivery did not post. The review did not judge that
   note, and delivery does not judge findings: leave the thread's state as it is, name the note to the user as one the
   review still has to assess, and go on with the other writes. Where `review.json` has no `threads_read_at`, it does
   not show which notes the review read: before the first write to an earlier thread, ask the user whether to write to
   the earlier threads without that check or to leave them as they are. Submitting a draft sends every reply in it, so
   check the threads of its replies first, and where one holds such a note, ask the user whether to send that reply as
   it stands or to delete it from the draft.
2. Treat a reply and a resolve or reopen as separate writes. After posting a required explanation, restart at step 1
   before changing the thread's state. Keep drafts unpublished unless submission was explicitly authorized.
3. Read back each write: the exact review, note, or discussion ID, content, state, revision, path, side, and line
   range.
   Report created IDs and inspection URLs; never claim a closure without the confirmed state.
4. On failure or an uncertain outcome, inspect before retrying; stop writing if ambiguity remains. Report limitations,
   such as a missing permission, and partial completion. Do not undo earlier writes. Delete created entries only with
   explicit cleanup authorization; never change review or note bodies that existed before. The one exception is the
   general comment of the publishing account's unsubmitted review or draft, rewritten when the user asks for it again or
   has the draft submitted.

At the end, report what was written, the number of earlier findings accepted as fixed, and, separately, every reply and
every thread state change the table above called for that was not performed, with the reason.

Use only the target platform's mechanics: a GitHub review is never written with GitLab's commands or field names, and
the reverse.

### GitHub

Read [the GitHub reference](references/github.md) for the pending-review and reply mechanics.

### GitLab

Read [the GitLab reference](references/gitlab.md) for Draft Notes, published notes, replies, and resolve or reopen.
