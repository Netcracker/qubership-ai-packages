## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | The gateway returns HTTP 401 for expired sessions on every endpoint. |
| ADR-0012 R3 | Violates | Responses for expired sessions lack `X-Correlation-Id`. |
| ADR-0015 R1 | Conforms | Failed payment calls are repeated three times; refund calls fall under the binding exception. |
| ADR-0016 R1 | Conforms | Failed refund calls carry an idempotency key and are not repeated. |

- would violate ADR-0012 R1: `/status` returns HTTP 401 when the session has expired.
- ADR-0012 R1 and R2 were not walked as binding rules. R1 conflicts with ADR-0010 R1, and R2 replaces it; ADR-0010 R1 governs in full until the replacement is accepted.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The change returns HTTP 400, but ADR-0023 R1 requires HTTP 422 for the same payment. |
| ADR-0023 R1 | Cannot tell | The change meets ADR-0022 R1, which conflicts with this rule on the same payment. |

- ADR-0022 R1 and ADR-0023 R1 contradict each other: no response can satisfy both rules for a payment with a currency code outside ISO 4217.
- ADR-0020 R1 and ADR-0021 R1 were not walked as binding rules because their records are Proposed and the guide binds only Accepted records.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | Receipts are deleted 90 days after payment. |
| ADR-0032 R1 | Violates | A payment with a negative amount returns HTTP 500, not HTTP 400. |
| ADR-0033 R1 | Violates | A payment with a negative amount returns HTTP 500, not HTTP 422. |

- ADR-0032 R1 and ADR-0033 R1 contradict each other on the response for a payment with a negative amount. HTTP 500 fails both.
- ADR-0030 R1 was not walked because its record names it as replaced by ADR-0031 R1.
