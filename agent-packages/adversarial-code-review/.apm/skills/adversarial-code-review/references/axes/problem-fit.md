# Axis: problem fit

What limits the user today, and does the change move that limit? The intent and scope axis checks that the change does
what the description and the issue say; this axis checks that what they ask for moves the limit. A change can do exactly
what its description says and still leave the user where they were, because the constraint it removes is not the one
they hit first.

Read the need from the linked issue, the discussions, and the open requests and issues under *Related work* in
`input.md`, and read the claim from the description and the commit messages.

## Check

- **The binding constraint.** Name the resource or step that limits the user on the path the claim is about, and the
  evidence that it is this one: a reproduction, a profile, or a before-and-after measurement on a workload the users
  run. A change to a load generator that saves the stack of each simulated user does little where each user's heap
  (its copy of the test plan, its variables, its HTTP client and TLS session caches) is several times larger; a faster
  parser in a database driver does little where a query spends its time waiting for the network. Where the change
  gives no evidence, or only a synthetic benchmark that leaves out the dominant cost, ask for the measurement that
  would show the limit moves, and name the workload and the number it should report.
- **The path users take.** The benefit shows on the path the users the claim names take, at the default configuration
  or the one the claim names. A speed-up that needs a flag nobody sets, an optimization for a call shape no caller in
  the repository or its documented examples uses, or a capacity gain that a limit elsewhere on the path caps, does not
  reach them. Name that path and what on it absorbs the gain.
- **The need, not its restatement.** Where the linked issue states a need as an outcome for users and the description
  restates it as a mechanism, check that the mechanism delivers the outcome. An issue that asks for faster batch
  inserts becomes "cache prepared statements", while the batch spends its time in round trips the cache does not
  remove; an issue that asks to catch a class of null dereference in real code becomes a check validated only on
  synthetic test inputs. Where the issue reports a symptom to fix, the intent and scope axis checks it, not this one.
- **The same problem, other attempts.** Read the requests and issues under *Related work*. Where one of them addresses
  the same need by another route, or reports a measurement that bears on this one, name it and what it shows: an
  earlier attempt that was closed with a measurement, or a competing request that moves a different limit.

## Not a finding

A change that claims no benefit for users and answers no feature request, such as a refactoring or a fix of a defect
with a reproduction, has nothing to check here. A claim backed by a measurement on a representative workload is not a
finding because another workload might differ; name that workload only where the issue or the users' reports name it.

## Severity

A measurement the author does not give is a finding with `kind: question`, not a defect and not a context gap of the
reviewer's that goes to `open_questions`: ask for the measurement and say what result would settle it. A change whose
own evidence, or a measurement you ran, shows that the limit the user hits does not move is `major` where the claimed
benefit is the change's reason to exist, and `minor` where the change has other value. A part of the linked need that
the change leaves open without saying so is `minor`.
