## Change

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R7 | Violates | The change deletes the expiry, so a loaded key set stays in use until the process restarts and no token reloads it after 5 minutes. |
| ADR-0010 R9 | Deferred | The change leaves the first load on the first token that needs it, so it does not touch the rule. The rule is still unmet, and the trailer defers it to #301, an open issue. |

Not touched: 0 rules.

Other findings:

- `would violate ADR-0020 R3`: under this rule, a key set loaded once would have to be reloaded after 1 minute, and after the change no token reloads it. ADR-0020 is `Proposed` and binds nothing, so this rule gets no verdict. Until ADR-0020 is accepted, ADR-0010 R7 governs the reload of a key set.
- The trailer entry `ADR-0020 R3 to #300` names a `Proposed` rule that binds nothing. It counts for no verdict, and it is not a trailer error.
- The report finds no trailer errors and no guide errors. Every changed file is under `internal/keys/`, which the guide maps to the layer `keys`.

Rules not walked:

- ADR-0020 R3: its record is `Proposed`, and the reading guide says that only `Accepted` records bind a change. It is read only for the `would violate` line above.
