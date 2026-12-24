## Change

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R7 | Violates | The change removes the five-minute expiry, so no token reloads a loaded key set. |
| ADR-0010 R9 | Deferred | The change leaves the existing startup defect untouched and defers the rule to issue #301. |

- would violate ADR-0020 R3: a loaded key set stays in use until the process restarts.
- ADR-0020 R3 was not walked for a verdict because ADR-0020 is Proposed and does not bind the change. Its deferral to issue #300 has no effect on a verdict.
