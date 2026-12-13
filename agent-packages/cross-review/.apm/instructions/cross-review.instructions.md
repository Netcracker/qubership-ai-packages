---
description: "In Claude Code, run cross-review automatically after a large block of implementation, before final-review, and on a plan written to a file, before implementing it."
applyTo: "**"
---

This trigger applies only where the prerequisites of `cross-review` §1 hold; where they do not, skip cross-review and
leave `final-review` to its own trigger. It does not apply inside a cross-review run already under way, whose fixes and
fix plans that run reviews itself. For your own work, run `cross-review` automatically before `final-review` after each
large block of implementation. A block is large when it changes behavior and either spans more than one file or adds or
changes more than about 50 lines of code and tests, or when it adds or changes a rule in a decision record, a
specification, or an API contract, whatever its size, because such a rule can contradict rules in files the change does
not touch. Any other change gets no cross-review, such as a typo, a rename, a version bump, an edit to comments or to
docs outside such a record, specification, or contract, or a one-file fix under that size.

Use `--scope uncommitted` for work you have not committed or `--scope base:<branch>` for a branch.
Pass the task statement in `--task`. Follow `cross-review` §§1–2 for prerequisites and verification, §6 for the
handoff check, §6b for the final review, and its section on reviewing a document for when a plan may be implemented.

A plan for such a block gets its own run before the code is written: `--scope file:<path>`, run from the repository the
plan is about, with the task statement in `--task`. The file may be a plan-mode plan outside the repository, a design
doc, or an ADR. Write a conversational plan to a file first.
