# change-description-authoring

An APM package that governs **what a change description says, in what order, and for whom**: the
commit subject and body, the pull request or merge request title and description, and the changelog
or release-note entry.

The rules are organized by reader rather than by style guide. A change description is read by five
people at five moments, each holding one thing and one search string: the reviewing maintainer with
the diff, the archaeologist with a `git blame` line years later, the on-call engineer with a stack
trace, the upgrading user with the release notes, and the backporter with a maintenance branch. Every
rule names the reader whose question it answers, and the test for any sentence is which reader asks
the question it answers.

## What it covers

- The five readers, what each one holds, which artifact each one opens, and what each one asks.
- The slots of a commit body (problem, impact and trigger, change and approach, outcome, references)
  and of a pull request description (why, what, user-visible changes, verification, scope, release
  note), with the question each slot answers and when it is skipped. The outcome slot and
  "user-visible changes" are present only when the change alters something a caller observes, and
  list each outcome on its own line, with the exact text and its error code or exception class where
  the outcome emits them.
- Where a change breaks code that works on the released version: the description opens with the
  breaks, whatever release it targets, and the commit body keeps them first in its outcome slot.
- Headings only where the repository's template supplies them. With a template or without one, the
  break block opens with `**Breaking changes.**` ahead of any heading. A Scope slot that carries a
  gap, a related or stacked pull request, or a maintainer's question opens with `**Scope.**` unless
  the template has a heading for it. The outcome lines of a commit body, and of a description that
  becomes one, sit under `**User-visible changes.**` and `**Not changed.**`. No other slot opens
  with a lead-in, and a history with no Markdown drops the asterisks.
- In a repository whose decision records number their rules and that asks a change to name them,
  the commit message and the description end with `Implements:` and `Defers:` trailers, and each
  deferred rule names an existing issue or pull request, which the agent asks the user to open
  where none exists; a rule with neither stays out of the trailers and is named in the Scope slot.
  No other repository gets these trailers.
- What each paragraph of a pull request description must earn: the review decision that gets harder
  without it, the result rather than the route that reached it, and a length that follows the size
  of the change. Two to six lines of code, a command with its output, or an error text quoted whole
  stand in place of prose that would retell them. A sentence the reviewer recovers from one hunk is
  cut in every slot, even when it carries a decision; its reason stays.
- A verification section that carries only what the diff and CI do not show: a test that passes
  without the change, a precondition CI lacks, removed coverage, which test guards which site, and a
  manual check with its literal output. No test list, no mark on new tests, no command for tests CI
  runs, and no account of what fails when the fix is reverted.
- A rejected alternative answered by a mechanism that still holds in the merged code. A defect nobody
  has observed ends at the condition that reaches it, with no word on what found it, no predicted
  failure, and no claim that none was seen. A question left open in the discussion is answered where the code or other verified
  evidence settles it, kept with the decision it needs and the evidence for it where only a
  maintainer can settle it, and dropped only when it does not bear on the change.
- Why the commit subject is change-first while the body is problem-first, and why the two do not
  conflict.
- The changelog entry as the artifact the on-call engineer greps as well as the one the upgrading
  user reads, and the order of its parts that serves both.
- The trailers and identifiers that make text searchable, each with the tool that consumes it and the
  reader it serves: `Fixes:`, closing keywords, `Backpatch-through:`, the diagnostic quoted as a
  literal, both versions of a regression.
- What a squash merge, a merge commit, and a rebase and merge each leave in the permanent history,
  how to read the merge model from `git log`, what to write where the maintainers may pick either,
  and the default when detection fails.
- Which prescriptions are house style gated on a workflow (a type prefix, a subject limit,
  `Signed-off-by:`, `Change-Id:`, Prow commands, news fragments) rather than reader-serving rules.
- When to write nothing, how far a rewrite may grow, and how to compare two versions of a description
  without being sold by the newer one.

## Contents

- `.apm/instructions/change-description-authoring.instructions.md`: the trigger merged into
  `AGENTS.md` / `CLAUDE.md` by `apm compile`.
- `.apm/skills/change-description-authoring/SKILL.md`: the on-demand rules, before/after examples for
  each artifact, and a review checklist. It carries no citations; the evidence stays in the research
  directory below.
- `.apm/skills/change-description-authoring/references/merge-model.md`: a paste-ready `AGENTS.md`
  block for each common merge setup, for whoever configures a repository.

## Telling the skill how the repository merges

Left to itself, the skill reads the merge model from `git log`. A line in `AGENTS.md` or `CLAUDE.md`
is already in the agent's context, so it saves the detection when it names both the method and what
the method expects of the branch. Three lines cover most open-source repositories; the reference
file above has the rest, including the three squash settings that keep the title and the
merge-commit setup.

Squash only, GitHub's default squash message:

```markdown
Every pull request is squashed into one commit. A single-commit pull request keeps that commit's
subject and body, with the pull request number appended; with several commits the squash takes
the pull request title as the subject and the branch commit messages as bullets in the body. The
description itself is not copied. Write the
title as a commit subject, write the first commit with a full body (problem, symptom, approach,
issue number where one exists), and keep later commits short: each one lands as a bullet in the
body.
```

Rebase only:

```markdown
Every pull request is rebased onto the default branch: each commit lands with its message as it
is, under a new SHA, with no merge commit and no pull request number appended, and an empty commit
is dropped. Write every commit to stand alone in git log, with a full body and the issue number
where one exists, and squash fix-up commits (`Fix lint`, `Apply suggestion`) into the commit they
correct before the merge. The description stays on the platform and is never copied.
```

Squash or rebase, chosen per pull request, the setup GitHub's defaults produce once merge commits
are turned off:

```markdown
Maintainers squash or rebase each pull request as they see fit, so every commit on the branch may
land on the default branch with its message as it is. Write every commit to stand alone in git
log, with a full body and the issue number where one exists; squash fix-up commits before the
merge; write the pull request title as a commit subject. The description is never copied into git
log under either method.
```

## Pairs with

- The developer-style skill of the language the text is written in, such as
  [`english-developer-style`](../english-developer-style/) or
  [`russian-developer-style`](../russian-developer-style/), owns wording, tense, mood, sentence
  length, and dialect; `english-developer-style` also keeps per-surface modules for commits, pull
  requests, and changelogs. This package decides what goes in which slot and for whom; that one
  writes the sentences. The one exception is the tense of the problem statement in a commit body
  or a pull request description, which this package sets. Install both.
- [`problem-report-authoring`](../problem-report-authoring/) governs the artifacts that report a
  problem nobody has fixed yet: an issue in someone else's project or your own tracker, a feature
  request, a question, a support ticket, a message to a colleague. Their readers hold no diff, so the
  report establishes the problem before it says anything about the cause or the fix, and that package
  decides what it may say about them. Applying this package's form to one of them is the failure that
  package exists to prevent.
- [`javadoc-authoring`](../javadoc-authoring/) and its siblings govern the doc comment, the artifact
  that carries the durable API contract; this package governs the artifacts that carry the reason
  the code changed.

## Research

The rules were synthesized from project guides (Linux kernel, Git, Google eng-practices, PostgreSQL,
Kubernetes, Zulip), specifications (Keep a Changelog, Common Changelog, Conventional Commits, CVE Key
Details Phrasing), platform documentation (GitHub, GitLab, `git interpret-trailers`), and four
empirical studies, then tested against real changes from five workflows. The evidence, the sources
with URLs, and the conflicts between them are in
[`research/change-description-authoring/`](../../research/change-description-authoring/README.md).

## Install

```sh
apm install Netcracker/qubership-ai-packages/agent-packages/change-description-authoring
```

Or add it to your `apm.yml` by hand:

```yaml
dependencies:
  apm:
    - Netcracker/qubership-ai-packages/agent-packages/change-description-authoring#<ref>
```

Replace `<ref>` with the release tag, branch, or commit SHA you want to pin, for example `v1.2.0`.
