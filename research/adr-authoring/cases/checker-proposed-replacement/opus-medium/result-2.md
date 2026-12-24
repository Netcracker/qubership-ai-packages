## Change

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R7 | Violates | A token that needs a key set more than 5 minutes after its load no longer reloads it. The rule still binds because ADR-0020, which would replace it, is only `Proposed`. |
| ADR-0010 R9 | Deferred | The service still loads each key set on the first token that needs it, not at startup. The change leaves that as it was and defers the rule to #301, which is open. |

Named apart from the verdicts:

- would violate ADR-0020 R3: a token that needs a key set more than 1 minute after its load must reload it, and after the change no token does. The change also removes the reload after 5 minutes, so deferring the rule to #300 does not make it untouched.

Not walked:

- ADR-0020 R3: its record is `Proposed`, and the reading guide makes only `Accepted` records bind, so the rule gets no verdict. Its entry under `Defers` counts for no verdict and is not a trailer error.
