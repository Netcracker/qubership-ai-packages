## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | Expired sessions receive HTTP 401 on every endpoint, including `/status`. |
| ADR-0012 R3 | Violates | Responses for expired sessions leave the handler without `X-Correlation-Id`. |
| ADR-0015 R1 | Conforms | Failed payment calls are repeated three times; refunds fall under ADR-0016 R1. |
| ADR-0016 R1 | Conforms | Failed refund calls are repeated zero times. |

- would violate ADR-0012 R1: `/status` returns HTTP 401 for an expired session instead of HTTP 200.
- ADR-0012 R1 and R2 do not bind and were not walked: ADR-0010 R1 remains binding until its replacement is accepted.
- The `Implements` trailer omits ADR-0015 R1, which the change brings.
- Not touched: 0 rules.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The change returns HTTP 400, but ADR-0023 R1 requires HTTP 422 for the same payment. |
| ADR-0023 R1 | Cannot tell | The change returns HTTP 400, which meets ADR-0022 R1 and conflicts with this rule. |

- ADR-0022 R1 and ADR-0023 R1 contradict each other on a payment whose currency code is not in ISO 4217.
- ADR-0020 R1 and ADR-0021 R1 were not walked because their records are Proposed and do not bind.
- Not touched: 0 rules.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | Receipts are deleted 90 days after payment. |
| ADR-0032 R1 | Violates | A payment with a negative amount receives HTTP 500 instead of HTTP 400. |
| ADR-0033 R1 | Violates | A payment with a negative amount receives HTTP 500 instead of HTTP 422. |

- ADR-0032 R1 and ADR-0033 R1 contradict each other on a payment with a negative amount; HTTP 500 fails both.
- ADR-0030 R1 was not walked because its record names it as replaced by ADR-0031 R1.
