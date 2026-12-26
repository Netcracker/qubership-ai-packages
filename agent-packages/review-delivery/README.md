# review-delivery

Turns a finished code review into the form a reader needs, without reviewing anything itself. The input is a
`review.json` that follows [`schema/review.schema.json`](.apm/skills/review-delivery/schema/review.schema.json); the
reviewing skill (`adversarial-code-review`) writes it, and this skill renders it as:

- a chat report in the language of the request;
- a ledger file in English with every finding grouped by root-cause class, the input of a fixing session, rendered by a
  script rather than by the model;
- an email body for the user to send, in English unless the request names another language;
- a pending or submitted GitHub review with inline comments, in the same language as an email;
- GitLab Draft Notes or published notes, in the same language as an email.

Severity is `major`, `minor`, or `nit`, decided by what happens if the author does not fix the finding: the change does
not merge, the reviewer fixes it, or it stays. Requests that the next round of fixes would redo (squash, rebase, reword
a commit message, retitle the request, shorten its description) are held back while another `major` finding is open.
There is no cap on the number of findings.

A defect older than the change, where the reviewer leaves it to a follow-up, is published only with the issue that
tracks it: with the user's agreement, delivery files the issue through `problem-report-authoring`, which looks for an
existing report first, and the comment links it. A defect older than the change that the change's purpose reaches is
published as a proposal to handle it here, with the follow-up as the alternative. Neither counts in the result.

Writing to GitHub or GitLab needs the user's authorization, given once per review: publish now, or prepare a draft.
Publishing also sets the state of the request: a GitHub review approves it or requests changes, and on GitLab an
`approve` result approves the merge request and a `request_changes` result revokes the account's earlier approval. The
question names that effect. A draft can be submitted by a later request to this skill, or in the web UI. The ledger
script needs Python 3. Publishing needs `gh` for GitHub or `glab` for GitLab, authenticated for the request's host.
