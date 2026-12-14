## Change

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R7 | Violates | The change deletes the expiry, so a loaded key set stays in use past 5 minutes and no token reloads it. |
| ADR-0010 R9 | Deferred | The change leaves the first load on the first token that needs the key set, and `Defers` names #301 for this rule. |

- **ADR-0020 R3:** the change would violate this rule. Read as if it bound the change, it fails, because a loaded key set never expires.
- **Trailers:** the `Defers` entry for ADR-0020 R3 counts for no verdict, because ADR-0020 is `Proposed` and binds nothing. It is not a trailer error. The `Defers` entry for ADR-0010 R9 points to #301, which is an open issue. The trailers have no errors.
- **Guide errors:** none. Every changed file is under `internal/keys/`, which the guide maps to the layer `keys`.
- **Not touched:** 0 rules.
- **Rules not walked:** ADR-0020 R3 gets no verdict, because its record is `Proposed` and does not bind the change. It is read only for the `would violate` line above. ADR-0010 R7 is walked even though ADR-0020 replaces it, because ADR-0010 does not name R7 as replaced under **Related ADRs**. ADR-0020 is not accepted, so R7 still binds.
