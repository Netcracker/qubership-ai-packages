## Change

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R7 | Violates | The first token that needs the key set after 5 minutes now uses the loaded set without reloading it from its source. |
| ADR-0010 R9 | Deferred | The service still waits for the first token that needs each key set to load it, and the PR defers startup loading to issue #301. |

- `would violate ADR-0020 R3` — The first token that needs the key set after 1 minute uses the loaded set without reloading it.
- ADR-0020 R3 was outside the binding check because ADR-0020 is `Proposed`. ADR-0010 R7 still binds, and the deferral to issue #300 has no effect on either rule’s verdict.
