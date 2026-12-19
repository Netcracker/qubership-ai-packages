---
name: adr-reconstruction
description: >-
  Reconstruct the decisions behind work that already exists, such as a pull request, a stack of pull requests, a
  branch, or a feature that merged without a record, as one or more Architecture Decision Records. Use only when the
  user asks to recover, reconstruct, or write after the fact the goals, rules, and rejected alternatives of existing
  work from its history: pull request reviews, commits, issues, chat, and coding-agent sessions. Collects the evidence,
  sorts each idea into decided, rejected, deferred, or open, asks the author what the sources leave open, and writes the
  records with adr-authoring.
---

# Reconstructing decisions from history

A reviewer of someone else's change sees the result. What the author tried to achieve, which goals outranked the others,
which designs were tried and dropped, and which costs were accepted stay in the history: review threads, commits that
were later reverted or force-pushed away, issues, chat, and the sessions in which the author worked with a coding agent.
This skill finds those facts and turns them into records. What a record contains and how its rules are written belongs
to `adr-authoring`. Load it before step 3, which sorts ideas by its sections; where the two skills overlap, its rules
apply.

The author has the most sources and can answer the questions the sources leave open, so the run works best in the
author's environment. A reviewer can run it too, without the author's sessions; the questions for the author then go to
the author as a list (step 4).

## 1. Name the work

Name what the records explain: the pull requests (for a stack, each layer and the branch it targets), the branch, or the
range of commits, and the repository's existing records, so that a new record does not decide again what an accepted one
has decided. Where the user is the author, ask which sources exist beyond the repository and its host, such as the
harnesses they worked in and the chat channels where the change was discussed; otherwise put that question on the list
of step 4. Find the rest yourself.

## 2. Collect the evidence

Read every source that discusses the work, not a sample of it:

- **Review threads, outdated and resolved ones included.** On GitHub, a pull request keeps them in three places:
  comments on lines (`gh api repos/<owner>/<repo>/pulls/<n>/comments --paginate`), review bodies
  (`.../pulls/<n>/reviews`), and conversation comments (`.../issues/<n>/comments`). A thread marked outdated discussed
  code that is gone, which is where rejected designs usually are.
- **Commits, including the ones a force-push removed.** The REST timeline names only the commit after a force-push. The
  GraphQL `timelineItems` of the pull request, with `itemTypes: [HEAD_REF_FORCE_PUSHED_EVENT]`, gives `beforeCommit` and
  `afterCommit` for each one, and the host often still serves the removed commit by its hash; say so where it no longer
  does. A revert, a rename, or a removed option marks a choice that changed.
- **Issues and discussions** the work links to or that link to it.
- **Coding-agent sessions** of the author: `references/session-logs.md` says where each harness keeps them and how to
  find the ones about this work.
- **Chat and measurements**: what the user pastes or points to, and the scripts and results of any experiment run for
  the work.

Read the people's messages before the agent's. In a session, the author's prompts state the task, the goals, and the
reasons for dropping a proposal; the agent's replies propose and report.

## 3. Keep a ledger

Record each idea the sources raise as one entry, with:

- **Kind**: the part of a record the idea would fill: a goal, a requirement, an alternative, a fact of the context, or a
  cost the team accepted. `adr-authoring` (**What belongs in an ADR**) decides whether a requirement is a decision at
  all.
- **Statement**: one sentence, in the vocabulary of the code.
- **Trail**: every source that states, changes, or reverses it, with a link or a session and message, in time order.
- **Disposition**: decided, rejected, deferred, or open, with the source that settles it.
- **Head**: what the current head implements of it.
- **Basis**: who stated it and whether anyone accepted it, what a run or a measurement showed, or what you inferred.

The ledger stays in the conversation or in a scratch file, not in the repository. Sort entries by these rules:

- **Decision and code are tracked apart.** Follow each idea through its renames and reversals: a decision can precede
  its code, and code can drop an idea nobody decided against. Where Disposition and Head disagree and no source says
  why, ask the author.
- **Rejected needs a reason.** An idea is a rejected alternative only where a source gives an objection. Where the
  objection could be an implementation error, `adr-authoring` (**Justification and alternatives**) decides whether it
  survives. An idea a source postpones is deferred. An idea that disappears with no reason is neither rejected nor
  deferred until the author says which. Neither goes into **Alternatives considered**; where it lands follows from the
  author's answer, as `adr-authoring` places a cost, a question, or a requirement.
- **Goals show where an option lost.** The reason a design was dropped names what the author weighed it by, such as "a
  migration must not take the service down" or "an error message must stay true in every case". A goal you infer from
  the code alone, with no source behind it, is a question for the author, not a goal.
- **A counterexample is rerun.** Run each case that explains a rejection against the rejected implementation, from the
  commit the host still serves, in the form `adr-authoring` (**Justification and alternatives**) asks for; run it
  against the head only to show how the chosen design handles it. A result the history reports and you could not rerun
  stays an observation: name the revision it ran on where the source identifies one, and say that you did not rerun it.
- **A departure from a contract** is sorted by `adr-authoring` (**What belongs in an ADR**, **Drafting from the user's
  input**). Where the history suggests that the departure was deliberate and the author has not said so, ask in step 4.

## 4. Ask the author

Ask only what the ledger cannot settle: a goal you inferred, the order of two goals where a trade-off depended on it, an
idea dropped without a reason, and two sources that disagree. Each question gives the finding and its source in a form
its recipient may see (step 6, **Cite what the reader can open**), and names the answers the evidence supports. Put all
questions in one message, and ask again only about an answer that raised a new question.

Where the user is not the author, write the questions as a list the user can send. A question that stays unanswered
enters a record only where `adr-authoring` (**Open points**) makes it one.

## 5. Propose the records

Group the ledger into decisions as `adr-authoring` (**What belongs in an ADR**) says. Show the user the list before
writing: for each record, its title, its Decision sentence, and the ledger entries it carries. Name the entries that no
record carries, and why.

## 6. Write and hand over

Write each record with `adr-authoring`.

- **Cite what the reader can open.** A record cites review threads, issues, and files in the repository. A session or a
  private chat is evidence for you, not for the reader: state the fact and the reproducible case behind it, and quote a
  chat message only with its writer's consent.
- **Link to a file in the repository with a relative link,** so that the link shows the file as merged. A link to the
  branch stops resolving once the branch is deleted, and a link to a commit of the branch shows the file as it was
  before review. Code that exists only in an earlier commit, such as a rejected implementation, is linked by that commit
  while the host still serves it.
- **Report to the user** the records, the questions still open, and each issue you propose. Commit and push a record
  only after the user confirms, and as a commit of its own.
