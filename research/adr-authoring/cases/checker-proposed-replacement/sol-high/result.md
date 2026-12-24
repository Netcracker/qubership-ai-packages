## Change

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R7 | Violates | The first token that needs the key set after 5 minutes now uses the loaded set without reloading it from its source. |
| ADR-0010 R9 | Deferred | The service still loads each key set on first use, leaving the startup requirement unmet. The PR defers it to issue #301. |

- would violate ADR-0020 R3
- ADR-0020 R3 received no verdict because ADR-0020 is `Proposed`. ADR-0010 R7 still binds the change, and the deferral to issue #300 has no effect on the verdicts.
