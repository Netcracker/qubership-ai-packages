## Change

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R7 | Violates | The change deletes the expiry, so the first token that needs a key set more than 5 minutes after its load no longer reloads it. |
| ADR-0010 R9 | Deferred | The change names the rule under `Defers` to the open issue #301 and does not touch it: the first load still happens on the first token that needs the key set, not at startup, so the rule stays unmet. |

Apart from the verdicts, the report names:

- would violate ADR-0020 R3: if the rule bound the change, the change would fail it, because no token reloads a loaded key set after 1 minute.

Not walked:

- ADR-0020 R3: ADR-0020 is `Proposed`, and the reading guide makes only `Accepted` records bind, so the rule gets no verdict. Its `Defers` entry to #300 counts for no verdict and is not a trailer error. ADR-0010 R7, which ADR-0020 R3 would replace, binds until ADR-0020 is accepted.
