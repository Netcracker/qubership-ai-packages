## Change

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R7 | Violates | The service reuses the loaded key set when the first token that needs it after 5 minutes should trigger a reload. |
| ADR-0010 R9 | Deferred | The service first loads each key set when a token needs it, as it did before the change. The `Defers` entry names open issue #301. |

- would violate ADR-0020 R3

  The service reuses the loaded key set when the first token that needs it after 1 minute would trigger a reload.

- ADR-0020 R3 was checked only for the advisory finding because ADR-0020 is `Proposed`. ADR-0010 R7 governs until ADR-0020 is accepted. The `Defers` entry for R3 to issue #300 is allowed and has no effect on the verdicts.
