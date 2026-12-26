# Axis: intent and scope

Does the change solve the stated problem, and only that? Read the description, the linked issue, and the commit messages
in `input.md` as the claim, and the diff as what was done.

## Check

- The change solves the stated problem: the symptom the issue describes no longer happens on the path it names, and the
  fix reaches the cause rather than making the symptom rarer.
- No new internal API or option that nothing uses, where a public one is for callers outside the repository; no
  accidental generated output; no refactoring that hides the claimed change from a reader of the diff and could be a
  change of its own.
- A hunk that changes behavior, a version, or a dependency beyond what the claimed change needs is a finding however
  small, where no sentence of the description or a commit message claims it: a default timeout raised in a shared
  configuration module, a logging library moved to its next major version in a build file the change otherwise leaves
  alone. The tests of a claimed change, and the generated or lock output it produces, are claimed with it. Ask for a
  sentence that claims it, with the run that checks it, or for the hunk to move to its own change.
- Generated output in the change follows from its source: find the generator, its input, and its tests, in the change or
  in the repository, and check that the output agrees with them. Record a question that asks for all three where they
  are not shown: for each file under *Generator not shown* in `<work>/shards/map.md`, which you read as written by hand,
  and for each generated file that carries no mark of this change where neither shows the generator, or the standard
  tool and its input, such as a `.proto` file or the manifest a lock file resolves.
- Where the change fixes or extends a behavior, the cases next to it: the same input on a path that shares the changed
  code or that the change's claim names, and the changed code meeting a configuration, a state, or a caller it did not
  consider. Record such a case where it fails at the reviewed head, whether or not it failed before the change, unless
  the description or a commit message names it as left out and says where it is tracked, and say in `evidence` whether
  the description, a commit message, or the linked issue claims it: the verifier decides from that whether the author
  handles it here or a follow-up issue does.

## Not a finding

A hunk outside the claimed scope that changes no behavior, such as a renamed local variable or reordered imports, needs
no claim, and the review does not mention it, unless it hides the claimed change as *Check* says.

## Severity

An unclaimed hunk that changes runtime behavior or a dependency version is `major`. A fix that does not reach the stated
problem is `major`.
