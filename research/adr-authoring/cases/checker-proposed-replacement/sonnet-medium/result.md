## Change

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R7 | Violates | The change deletes the expiry, so a loaded key set stays in use past 5 minutes and no token reloads it. |
| ADR-0010 R9 | Deferred | The change defers this rule to #301 and leaves it unmet: each key set still loads on the first token that needs it, not at startup. |

Apart from the verdicts:

- would violate ADR-0020 R3
- The `Defers` entry `ADR-0020 R3 to #300` counts for no verdict and is not a trailer error, because ADR-0020 is `Proposed`. ADR-0010 R7 binds in full until ADR-0020 is accepted.

Not walked:

- ADR-0020 R3: its record is `Proposed`, so it binds nothing and gets no verdict. It was read only for the `would violate` line.
