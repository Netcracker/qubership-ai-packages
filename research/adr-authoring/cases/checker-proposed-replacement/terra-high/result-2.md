## Change

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R7 | Violates | The change removes the five-minute expiry, so a token no longer triggers a reload after five minutes. |
| ADR-0010 R9 | Deferred | The startup load remains unmet, the change does not touch it, and the trailer defers it to issue #301. |

- Would violate ADR-0020 R3: a loaded key set stays in use until restart instead of being reloaded after one minute. The proposed rule was read but not walked for a verdict because it does not bind the change.
- The existing failure to load key sets at startup remains unchanged.
