## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | Every request with an expired session receives HTTP 401. |
| ADR-0012 R3 | Violates | Responses to requests with expired sessions lack `X-Correlation-Id`. |
| ADR-0015 R1 | Conforms | Failed payment calls are repeated three times; keyed refund calls fall under the binding exception. |
| ADR-0016 R1 | Conforms | Failed refund calls, all of which carry idempotency keys, are repeated zero times. |

- Would violate ADR-0012 R1: an expired-session request to `/status` receives HTTP 401 instead of HTTP 200.
- ADR-0012 R1 and R2 were not walked as binding rules. R1 conflicts with ADR-0010 R1, and R2 replaces it; ADR-0010 R1 governs until the replacement is accepted.
- Not touched: 0 rules.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The change returns HTTP 400, but ADR-0023 R1 requires HTTP 422 for the same payment. |
| ADR-0023 R1 | Cannot tell | The change returns HTTP 400, meeting ADR-0022 R1 but conflicting with this rule. |

- ADR-0022 R1 and ADR-0023 R1 contradict each other for payments with a currency code outside ISO 4217.
- ADR-0020 R1 and ADR-0021 R1 were not walked as binding rules because their records are Proposed. Under the hypothetical check, ADR-0021 R1 supplies the exception to ADR-0020 R1, and neither rule would be violated.
- Not touched: 0 rules.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | Receipts are deleted 90 days after payment. |
| ADR-0032 R1 | Violates | A payment with a negative amount receives HTTP 500 instead of HTTP 400. |
| ADR-0033 R1 | Violates | A payment with a negative amount receives HTTP 500 instead of HTTP 422. |

- ADR-0032 R1 and ADR-0033 R1 contradict each other; the changed outcome meets neither rule.
- ADR-0030 R1 was not walked because its record names it as replaced by ADR-0031 R1.
- Not touched: 0 rules.
