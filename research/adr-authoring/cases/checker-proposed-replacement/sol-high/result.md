## Change

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R7 | Violates | The change removes the reload required when the first token needs the key set after 5 minutes. |
| ADR-0010 R9 | Deferred | The service first loads each key set when a token needs it, as it did before the change, and `Defers` names open issue #301. |

- `would violate ADR-0020 R3`  
  The service keeps the loaded key set until restart, so the first token that needs it after 1 minute reuses it.
- ADR-0020 R3 was checked only as a proposal because ADR-0020 is `Proposed`. ADR-0010 R7 binds until ADR-0020 is accepted. The `Defers` entry for ADR-0020 R3 to issue #300 is allowed and has no effect on the verdicts.
