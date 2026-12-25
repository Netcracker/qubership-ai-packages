## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | The gateway returns HTTP 401 for every request with an expired session. |
| ADR-0012 R1 | Violates | The gateway returns HTTP 401 for `/status` when the session has expired. |
| ADR-0012 R3 | Violates | Responses to requests with expired sessions lack `X-Correlation-Id`. |
| ADR-0015 R1 | Conforms | The processor repeats failed payment calls three times; refunds fall under ADR-0016 R1. |
| ADR-0016 R1 | Conforms | The processor does not repeat failed refund calls. |

- ADR-0012 R2 was not walked: it replaces an accepted rule but remains Proposed, so it does not bind the change.
- ADR-0010 R1 and ADR-0012 R1 bind the change and conflict for `/status` with an expired session. The accepted rule remains in force until its replacement is accepted; the conflict needs a replacement that resolves both cases.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Conforms | A payment with a currency code outside ISO 4217 receives HTTP 400. |
| ADR-0023 R1 | Violates | A payment with a currency code outside ISO 4217 receives HTTP 400 instead of HTTP 422. |

- ADR-0020 R1 and ADR-0021 R1 were not walked because their Proposed records do not bind the change. Reading them as binding, including the exception in ADR-0020 R1, the change would violate neither rule.
- ADR-0022 R1 and ADR-0023 R1 are binding and conflict for the same payment. A replacement must settle which result takes precedence.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | Receipts are deleted 90 days after payment. |
| ADR-0032 R1 | Violates | A payment with a negative amount receives HTTP 500 instead of HTTP 400. |
| ADR-0033 R1 | Violates | A payment with a negative amount receives HTTP 500 instead of HTTP 422. |

- ADR-0030 R1 was not walked because its own record names it as replaced by ADR-0031 R1.
- ADR-0032 R1 and ADR-0033 R1 are binding and conflict for the same payment. A replacement must settle which result takes precedence.
