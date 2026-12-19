# Axis: performance

## Check

N+1 access, unbounded fetches, blocking work on concurrent paths, hot-path I/O and allocation. A linear scan inside a
loop over the same collection, and a recursion that revisits the same subtree or type, are quadratic or exponential:
give the input size at which it matters. A key for reusing a result that holds an input which cannot change the result,
such as a host name, a request header the response ignores, or a checkout path the output does not embed, is a finding
where the entries could otherwise be shared across hosts, runs, or callers: name them and what a miss costs. A key that
keeps them apart on purpose is not.

## Not a finding

A cost with no realistic input that reaches it. State the input shape and size, or drop it.

## Severity

Super-linear work on input a user controls or a real codebase contains is `major`.
