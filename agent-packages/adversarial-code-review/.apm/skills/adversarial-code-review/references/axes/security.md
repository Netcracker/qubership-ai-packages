# Axis: security

## Check

Trust boundaries, authorization, input handling, secret and personal-data exposure, dependency provenance, and unsafe
execution.

Where the change adds, edits, or moves code that parses input from another party, or that takes part in an exchange of
several steps with one, such as a login, a payment, or an upload in parts, take that party as hostile, not only as
faulty. A component is not another party where it is always released together with this code, nobody with fewer rights
than this code can control it, and nobody else can write to the channel; data it passes on from another party is still
that party's input. For a parser, check that it reads no further than the end of its message, whatever length a field in
it declares, bounds each count and allocation, and rejects malformed input in a production build too. For an exchange,
check what the code does with a message that comes out of order, comes twice, or follows a step that failed or was
skipped. Skip only those of these checks that a library the project trusts already does.

A finding names the path by which the harm is reached: from an untrusted source to the sink, from the secret or personal
data to whoever can read it, or from the dependency's publisher to the code that runs it. A pattern with no such path is
not a finding.
