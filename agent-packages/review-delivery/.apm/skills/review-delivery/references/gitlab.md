# GitLab merge request publication

Read this reference only when the target is a GitLab merge request. The main skill owns authorization, content, the
thread-ownership rule, and the write protocol; this file owns only the `glab` mechanics of writing and reading back, and
the rule on tokens. Unless this session has already read the merge request with `glab`, run `glab --version` and
`glab mr view <iid> --repo <repository-url> --output json` first. Where either fails, tell the user what to install or
which host to authenticate, and write nothing until both pass.

Use the revision from `review.json` (`base`, `start`, `head`) for every inline position, after the main skill's step 1
confirmed it is still the merge request's current `diff_refs`.

## Tokens

Keep tokens in the operating-system keyring; never print them or put them in a remote URL, repository, or report.

## Write commands

`<host>` is the merge request's host, and `<repository-url>` the full URL of its project. Pass them as shown: without
them `glab` takes the host of the current directory's repository, or gitlab.com.

```text
Published summary glab api --hostname <host> --method POST projects/<id>/merge_requests/<iid>/notes --field body=@/path/to/summary.md
Published inline  glab mr note create <iid> --repo <repository-url> --file <path> --line <line or start:end> < /path/to/comment.md
Removed-line note glab mr note create <iid> --repo <repository-url> --file <path> --old-line <line> < /path/to/comment.md
Published notes   glab api --hostname <host> 'projects/<id>/merge_requests/<iid>/notes?per_page=100' --paginate
Published note    glab api --hostname <host> projects/<id>/merge_requests/<iid>/notes/<note-id>
Published threads glab api --hostname <host> 'projects/<id>/merge_requests/<iid>/discussions?per_page=100' --paginate
Published thread  glab api --hostname <host> projects/<id>/merge_requests/<iid>/discussions/<discussion-id>
Draft Notes       glab api --hostname <host> 'projects/<id>/merge_requests/<iid>/draft_notes?per_page=100' --paginate
```

The summary goes through the Notes API, which posts a note that cannot be resolved, so it does not block a merge request
in a project that requires every thread resolved until someone replies to it: `glab mr note create` opens a resolvable
thread, and only `glab` 1.101.0 and later can turn that off.

For an immediate-publication operation, capture the create response and use its note or discussion ID for read-back. If
a high-level command returns only a URL, resolve the ID from that URL. As a fallback, snapshot IDs before creation and
match new entries by the publishing account, exact body, position, and creation interval. Treat zero or multiple matches
as an ambiguous write result and make no further mutations. Return the created IDs, bodies, positions, paths, sides,
lines, and revision tuple to the main skill.

Use the published-note commands for an immediate-publication operation or the Draft Notes flow below for a draft
operation.

## Approve the merge request

A GitLab approval outlives later notes, so an immediate-publication operation sets it from `result`, or from the user's
answer where the main skill's *Authorization and attribution* asks for the state, after the notes are published. Read
the approvals first: where `result` is `approve` and `approved_by` does not list the publishing account, approve; where
`result` is `request_changes` and it does, revoke the approval from an earlier round; where `result` is
`review_incomplete` and it does, leave the approval, tell the user it stands from an earlier round, and revoke it only
if they ask. Pass the reviewed head when approving, so that GitLab refuses the approval if a commit was pushed after the
review:

```text
Approvals glab api --hostname <host> projects/<id>/merge_requests/<iid>/approvals
Approve   glab mr approve <iid> --repo <repository-url> --sha <head>
Revoke    glab mr revoke <iid> --repo <repository-url>
```

Read the approvals again to confirm the change. A draft operation changes no approval: where `result` is `approve`, the
user approves when publishing the draft in the web UI, and where it is `request_changes` and `approved_by` lists the
publishing account, ask the user to revoke that approval when publishing; where it is `review_incomplete` and
`approved_by` lists the account, tell the user that the approval stands.

## Reply to and resolve discussions

Use the main skill's ownership and authorization rules. Collect all discussion pages with the commands
above and retain full IDs, replies, authors, and each note's `resolvable` and `resolved` fields. Read the target
discussion again before writing. A general note or system note may not be resolvable; skip unsupported state changes
without changing the finding assessment.
Resolution capability does not establish that the publishing account has permission to change it.

Prefer the installed CLI's supported subcommands. Use the full discussion ID and the explicit target repository URL,
including the self-managed host, rather than relying on the current directory or a shortened ID:

```text
Reply    glab mr note create <iid> --repo <repository-url> --reply <discussion-id> < /path/to/reply.md
Resolve  glab mr note resolve <iid> <discussion-id> --repo <repository-url>
Reopen   glab mr note reopen <iid> <discussion-id> --repo <repository-url>
```

Check subcommand help when the installed CLI differs. If it lacks these operations, use the
[Discussions API](https://docs.gitlab.com/api/discussions/#resolve-a-merge-request-thread) through `glab api`:

```shell
glab api --hostname <host> --method POST \
  projects/<id>/merge_requests/<iid>/discussions/<discussion-id>/notes --field body=@/path/to/reply.md
glab api --hostname <host> --method PUT \
  projects/<id>/merge_requests/<iid>/discussions/<discussion-id> --field resolved=true
```

Use `--field resolved=false` to reopen. These operations publish immediately, so do not execute them for a draft.
After a reply or state change, verify the returned note and all resolvable notes' state by reading the discussion:

```shell
glab api --hostname <host> projects/<id>/merge_requests/<iid>/discussions/<discussion-id>
```

Return the discussion ID, note URL, observed state, and any permission or capability error to the main skill. On an
uncertain reply outcome, read back before retrying so a successful but timed-out reply is not duplicated.

## Create an unpublished draft review

For a draft operation routed by the main skill, use GitLab Draft Notes. Do not use regular notes or the Discussions API
because they publish immediately.

`glab mr note create` does not support draft mode and publishes the discussion immediately. Do not use it for a draft
review. Create every unpublished summary and inline comment through `glab api` and the GitLab Draft Notes API.

A reply to an existing discussion, for a finding with `prior_thread`, is a draft note with
`in_reply_to_discussion_id` set to the full discussion ID and no position; it is published with the rest of the draft.

Create the summary as a draft note without a position. GitLab publishes every draft note as a resolvable thread, so in a
project that requires every thread resolved, the published summary blocks the merge request until someone resolves it:
say so when handing over the draft. For each inline draft note, supply the pinned base, start, and head SHAs,
`old_path`, `new_path`, `position_type: text`, and the correct old or new line. Use `new_line` for added lines,
`old_line` for removed lines, and both only when GitLab identifies an unchanged line in both sides. Where the finding's
`end_line` is after `start_line`, publish the range as a multiline draft (described below), or, for a published note on
lines of the new side, as `--line <start_line>:<end_line>`, clipped in both to the hunk that holds most of its lines.
Either way GitLab anchors the note at the last line of the range.

Create a summary from a Markdown file:

```shell
glab api --hostname <host> --method POST projects/<id>/merge_requests/<iid>/draft_notes \
  --field note=@/path/to/summary.md
```

For an inline draft, write a JSON request body with this shape:

```json
{
  "note": "Comment body",
  "position": {
    "position_type": "text",
    "base_sha": "<base>",
    "start_sha": "<start>",
    "head_sha": "<head>",
    "old_path": "path/to/file",
    "new_path": "path/to/file",
    "new_line": 42
  }
}
```

Then send the structured body:

```shell
glab api --hostname <host> --method POST projects/<id>/merge_requests/<iid>/draft_notes \
  --input /path/to/draft.json \
  --header 'Content-Type: application/json'
```

A finding's `suggestion` is a ```` ```suggestion:-<n>+0 ```` block, at the place the main skill's *One finding* gives
it, where `<n>` is `end_line` minus `start_line`: GitLab counts the lines it replaces up and down from the line the note
is anchored at, which is `end_line` in both a draft and a published note (`--line`). Where the range had to be clipped,
render the suggestion as a plain code block, as *One finding* says for a platform that cannot take it. Read the note
back and check that GitLab shows the suggestion on the intended lines.

For a multiline draft, set the top-level `old_line` or `new_line` to the end of the range, as in
`position.line_range.end`, and add `position.line_range.start` and `position.line_range.end`. Each boundary needs
`line_code`, `type`, and its old or new line. A line code has the form `<SHA1(file path)>_<old>_<new>`; use `0` for the
side that does not exist. Verify the returned range exactly instead of trusting the create response alone.

Before the first create, list the draft notes; where the publishing account already has draft notes on the merge request
that this delivery did not create, stop and report them rather than adding to them or deleting them. Update or delete
only draft notes this skill created, and only as the main skill's *Write protocol* allows:

```text
List    glab api --hostname <host> 'projects/<id>/merge_requests/<iid>/draft_notes?per_page=100' --paginate
Read    glab api --hostname <host> projects/<id>/merge_requests/<iid>/draft_notes/<draft-id>
Update  glab api --hostname <host> --method PUT projects/<id>/merge_requests/<iid>/draft_notes/<draft-id> --field note=@<file>
Delete  glab api --hostname <host> --method DELETE projects/<id>/merge_requests/<iid>/draft_notes/<draft-id> --silent
```

Send an inline `position` as a structured JSON object through `glab api --input` and set
`Content-Type: application/json`. Do not use bracket-style fields such as `position[new_line]`: `glab` can send them as
unrelated keys, and GitLab can return success while silently creating an unpositioned draft. A successful create is not
enough; require non-null expected SHAs, paths, side and line, and `line_code` in the response and subsequent read-back.

List and read the draft notes after creation. Draft Notes do not appear in the regular Discussions list until
publication, so use the Draft Notes endpoint. Return every created ID, response body, position, path, side, line, SHA,
and API error to the main skill.

The user may delete draft notes before publishing the review. To render the summary again, list the draft notes, match
each one that carries a finding, inline or a reply, to that finding by the tag at the start of its `note`, and replace
the summary draft with the *Update* command above.

## Submit the draft

To publish a draft this delivery created, first list the draft notes: publishing takes every draft note the account has
on the merge request, so where one is not this delivery's, stop and report it. Where the user deleted any, render the
summary again as above. Then publish them all, replies included:

```shell
glab api --hostname <host> --method POST projects/<id>/merge_requests/<iid>/draft_notes/bulk_publish
```

Read the draft notes, which are now gone, and the published threads back. Then post the replies that the main skill's
*Authorization and attribution* names for a submitted draft, resolve or reopen the discussions, and set the approval by
*Approve the merge request*, as for an immediate publication.

## Inspection and errors

Draft Notes responses can omit a per-note `web_url`; expose `<mr.web_url>/diffs` as the inspection URL when that occurs.
If a documented API call fails, return the exact command, endpoint, status, and error to the main skill.
