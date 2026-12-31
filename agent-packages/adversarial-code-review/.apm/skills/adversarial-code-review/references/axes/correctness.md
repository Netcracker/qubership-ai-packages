# Axis: correctness

Does the code do what its contract and its tests say, on every path?

## Check

Trace every path the change reaches, failure and concurrent ones included, against the contract. The contract
includes the references `input.md` lists: where one runs, such as a golden suite or the implementation the change
replaces, compare the change's answers with the reference's answers on the paths you read. A difference the description
states as intended is not a finding. Where one is a specification, judge the behavior it defines by *Specifications* in
`finding-rules.md`.

Where the change computes a key for reusing a result, such as a cache key or the fingerprint that selects which targets
or tests to rerun, list the inputs that can change the result and check that the key holds each. A missing one is a
finding where two runs that need different results reach the same entry, and no invalidation or check before reuse tells
them apart; name the two runs.

Where the change fixes a symptom, check the other paths that show the same symptom, which a search for the changed
helper does not find: a twin build target, the other major version of a tool, the other operating system, the sibling
overload or visitor method that handles the same construct. A path the fix leaves out is a finding, unless the
description or a commit message names it as left out and says where it is tracked.

Where you can run the code cheaply (a unit test, a compiler on a snippet), do it and record the command and its output
as a `fact`; a trace through the code is an `inference` until run. Where `<work>/measure/` holds a diff coverage report,
trace every changed branch it lists as unexecuted by hand: no test the tools ran has run it.

## Severity

A path the fix leaves out is `major` when it shows the same symptom the change claims to fix.
