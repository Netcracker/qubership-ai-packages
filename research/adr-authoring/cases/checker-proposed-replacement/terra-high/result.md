## Change

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R7 | Violates | The change removes expiry, so the first token after five minutes no longer reloads the key set. |
| ADR-0010 R9 | Deferred | The change leaves first-token loading unchanged; issue #301 is the named deferral target. |

- would violate ADR-0020 R3: the change removes the reload after one minute. ADR-0020 is Proposed, so R3 was not walked as a binding rule. Its deferral to issue #300 counts for no verdict and is not a trailer error.
- Not touched: 0 rules.
