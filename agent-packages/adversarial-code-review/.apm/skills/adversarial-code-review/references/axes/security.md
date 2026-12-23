# Axis: security

## Check

Trust boundaries, authorization, input handling, secret and personal-data exposure, dependency provenance, and unsafe
execution.

A finding names the path by which the harm is reached: from an untrusted source to the sink, from the secret or personal
data to whoever can read it, or from the dependency's publisher to the code that runs it. A pattern with no such path is
not a finding.
