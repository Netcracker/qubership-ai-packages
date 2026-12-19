# Axis: result fidelity

Does every value the user reads as a result keep its meaning? A result is what the program computes, records, or emits
for the user to act on: a measurement, a query result, a converted value, a diagnostic, a report. This axis owns the
definition of such a value: what one field, in the same form, stands for. A changed outcome for an input that worked
before, such as a new error on code that compiled cleanly, is the compatibility axis's, and a wrong answer on one input
is the correctness axis's.

Where `input.md` lists a domain-invariants document under *References*, read it first: the invariants it states are the
meaning each result has to keep.

## Check

- **The same field, the same meaning.** For every result the change computes, records, or emits differently, state what
  it meant at the base revision and what it means at the head, on each dimension the field has: the interval or the set
  of items it covers, its unit, time zone, and precision, and for a diagnostic, the condition it claims and which inputs
  it now reports or stops reporting. A timestamp a database driver now converts in the JVM's default time zone instead
  of the session's returns the same type and a different instant. A nullness checker that keeps a suppression key but
  widens the condition it covers makes every existing suppression silence defects its author never reviewed. A
  difference the description states as intended is not a finding here; ask where users who compare the result with an
  earlier one learn of it, such as a changelog entry.
- **Work inside the measured interval.** Where the result is a measurement, find the points that start and stop it, and
  list what the change adds between them: a wait for a scheduler, a lock, a queue, or a pool; I/O; a retry; other work
  whose cost is comparable to the smallest interval users measure. A single allocation or a log call that the default
  configuration drops is not. A load tester that runs each request on a virtual thread includes in the measured elapsed
  time the time the request waits for a carrier thread, so its numbers grow with the load generator's own saturation
  rather than with the server's latency. Name each such wait and ask for the run that shows its size, or for the start
  and stop points to move around it.
- **Every path that produces the value.** A result often has several producers: a fast path and a fallback, a binary
  and a text protocol, a synchronous and an asynchronous sampler. Check that each gives the result the same meaning
  after the change, not only the path the change edits.

## Not a finding

A value that only a program reads and no user acts on, such as an internal cache key, belongs to the correctness axis.
A change in form with the same meaning belongs to the compatibility axis.

## Severity

A result whose meaning changes without a word in the description or the user documentation is `major`, and so is work
the change adds inside a measured interval that can change the reported value by more than the users' tolerance for it.
A meaning change the description states, with no note where users of the result would find it, is `minor`. Where the
size of an added wait is unknown, it is a `question`: name the run that would measure it.
