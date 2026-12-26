# GitHub pull request review

Read this reference only when the target is a GitHub pull request. The main skill owns authorization, content, and the
write protocol; this file owns only the `gh` mechanics.

## One review per round

Post the inline findings and the general comment as one review attached to `revision.head`, so the author gets one
notification and the comments stay grouped:

```shell
gh api --method POST repos/<owner>/<repo>/pulls/<number>/reviews --input /path/to/review-payload.json
```

```json
{
  "commit_id": "<revision.head>",
  "body": "<general comment>",
  "comments": [
    { "path": "src/A.java", "side": "RIGHT", "line": 42, "body": "<finding>" },
    { "path": "src/A.java", "side": "RIGHT", "start_line": 40, "start_side": "RIGHT", "line": 44, "body": "<finding>" },
    { "path": "src/B.java", "side": "LEFT", "line": 7, "body": "<finding on a removed line>" }
  ]
}
```

`side: new` in the finding is `RIGHT`, `old` is `LEFT`; always send `side`. Publish the finding's range: where
`end_line` is after `start_line`, also send `start_line` with that value, `start_side` equal to `side`, and `line` equal
to `end_line`; otherwise send `line` equal to `start_line`. GitHub rejects a range whose ends are not in one hunk, so
where part of the range lies outside the hunk that holds most of its lines, clip the range to that hunk before sending
it.

A finding's `suggestion` is a ```` ```suggestion ```` block, at the place the main skill's *One finding* gives it.
GitHub replaces the comment's whole range with it, so where the range had to be clipped, render the suggestion as a
plain code block, as *One finding* says for a platform that cannot take it.

GitHub allows one pending review per account per pull request, and a new review of either mode fails or joins it. List
the reviews first (`gh api --paginate repos/<owner>/<repo>/pulls/<number>/reviews`). Where a `PENDING` one exists that
this delivery created, submit it by *Submit the draft* to publish; where this delivery did not create it, stop and
report it rather than adding to it, submitting it, or deleting it.

- **Draft:** leave out `event`. The review stays `PENDING`, visible only to the publishing account, until it is
  submitted. Where `result` is `review_incomplete` and the account's latest review with `state` `APPROVED`,
  `CHANGES_REQUESTED`, or `DISMISSED` is `APPROVED`, tell the user that the approval stands.
- **Publish:** set `event` from `result`: `APPROVE` for `approve`, `REQUEST_CHANGES` for `request_changes`, and
  `COMMENT` for `review_incomplete`, or from the user's answer where the main skill's *Authorization and attribution*
  asks for the state. GitHub refuses `APPROVE` and `REQUEST_CHANGES` from the account that opened the pull request:
  there, send `COMMENT`; the main skill's *Content* says when the body has the result line. A `COMMENT` review leaves an
  approval the account gave in an earlier round in force: list the reviews
  (`gh api --paginate repos/<owner>/<repo>/pulls/<number>/reviews`), and where the account's latest one with `state`
  `APPROVED`, `CHANGES_REQUESTED`, or `DISMISSED` is `APPROVED`, tell the user it stands, and dismiss it
  (`gh api --method PUT repos/<owner>/<repo>/pulls/<number>/reviews/<review-id>/dismissals -f message=<reason> -f event=DISMISS`,
  which needs write access to the repository) only if they ask. Post the replies of *Replies and thread state* before
  the review, so the review's state does not reach the author ahead of them.

A comment on a line outside every hunk fails the whole request with HTTP 422 (`pull_request_review_thread.line`). Such a
finding belongs in the body (`in_diff: false`); if the request still fails, move the finding the error names into the
body and retry once.

## Submit the draft

```shell
gh api --method POST repos/<owner>/<repo>/pulls/<number>/reviews/<review-id>/events \
  -f event=<event> -F body=@/path/to/review-body.md
```

`event` follows the rules of **Publish** in *One review per round*, and `review-body.md` is the general comment,
rendered again where comments are gone (*Replace the body of a pending review*). The pending review publishes the
replies it holds. Then read the review back, post the replies that the main skill's *Authorization and attribution*
names for a submitted draft, and resolve or reopen the threads.

## Replies and thread state

Reply to an earlier review comment, using the ID of the thread's first comment:

```shell
gh api --method POST repos/<owner>/<repo>/pulls/<number>/comments/<comment-id>/replies -F body=@/path/to/reply.md
```

That reply publishes at once, so use it only in publish mode. In draft mode, add the reply of a finding with
`prior_thread` to the pending review instead, with the review's `node_id` from the create response and the thread's node
ID from the query below:

```shell
gh api graphql -f query='mutation($r:ID!,$t:ID!,$b:String!){addPullRequestReviewThreadReply(input:{
  pullRequestReviewId:$r,pullRequestReviewThreadId:$t,body:$b}){comment{id url}}}' \
  -f r=<review node_id> -f t=<thread-id> -F b=@/path/to/reply.md
```

The latest notes of one thread, with their times, for the comparison with `threads_read_at`; a `PENDING` one is a reply
of the account's own draft, and the second command deletes it by its node ID:

```shell
gh api graphql -f query='query($t:ID!){node(id:$t){... on PullRequestReviewThread{comments(last:20){nodes{
  id url createdAt state author{login}}}}}}' -f t=<thread-id>
gh api graphql -f query='mutation($c:ID!){deletePullRequestReviewComment(input:{id:$c}){clientMutationId}}' -f c=<id>
```

Resolving a thread needs GraphQL and the thread's node ID:

```shell
gh api graphql -f query='query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){pullRequest(number:$n){
  reviewThreads(first:100){nodes{id isResolved comments(first:1){nodes{databaseId author{login}}}}}}}}' \
  -f o=<owner> -f r=<repo> -F n=<number>
gh api graphql -f query='mutation($t:ID!){resolveReviewThread(input:{threadId:$t}){thread{isResolved}}}' -f t=<thread-id>
gh api graphql -f query='mutation($t:ID!){unresolveReviewThread(input:{threadId:$t}){thread{isResolved}}}' -f t=<thread-id>
```

The first comment's `author.login` is the thread owner for the main skill's ownership rule. Paginate `reviewThreads`
when a pull request has more than 100.

## Read-back

Read the created review and its comments back and compare path, side, start line, start side, line, and body with what
was sent:

```shell
gh api repos/<owner>/<repo>/pulls/<number>/reviews/<review-id>
gh api --paginate repos/<owner>/<repo>/pulls/<number>/comments \
  --jq '.[] | select(.pull_request_review_id == <review-id>) | {id,path,side,start_side,start_line,line,body}'
```

The list of the pull request's comments leaves out a pending review, and `reviews/<review-id>/comments` carries no line
or side. For a pending review, read the range and the side from the threads, and keep the comments whose
`pullRequestReview.databaseId` is the review ID:

```shell
gh api graphql --paginate -f query='query($o:String!,$r:String!,$n:Int!,$endCursor:String){
  repository(owner:$o,name:$r){pullRequest(number:$n){reviewThreads(first:100,after:$endCursor){
  pageInfo{hasNextPage endCursor} nodes{path startLine line startDiffSide diffSide
  comments(first:100){nodes{databaseId body pullRequestReview{databaseId}}}}}}}}' \
  -f o=<owner> -f r=<repo> -F n=<number>
```

Report the review ID and its `html_url`. For a pending review, the URL is visible only to the publishing account, and
the web UI shows its inline comments but not its body.

## Replace the body of a pending review

```shell
gh api --method PUT repos/<owner>/<repo>/pulls/<number>/reviews/<review-id> -F body=@/path/to/body.md
```

The review stays `PENDING`. Only the publishing account's pending review is rewritten this way.

The user may delete inline comments and replies from the pending review before submitting it. To render the general
comment again, list the comments that are left (`gh api --paginate
repos/<owner>/<repo>/pulls/<number>/reviews/<review-id>/comments`, which includes the pending ones), and match each to
its finding by the tag at the start of its body.
