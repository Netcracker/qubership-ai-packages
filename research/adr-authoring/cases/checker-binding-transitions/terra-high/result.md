## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | Every request with an expired session receives HTTP 401. |
| ADR-0012 R3 | Violates | Responses for expired sessions lack `X-Correlation-Id`. |
| ADR-0015 R1 | Conforms | Failed payment calls are repeated three times; refunds fall under ADR-0016 R1. |
| ADR-0016 R1 | Conforms | Failed refund calls with an idempotency key are not repeated. |

- would violate ADR-0012 R1: `/status` returns HTTP 401 for an expired session, rather than HTTP 200 and the status.
- ADR-0012 R1 does not bind because it conflicts with accepted ADR-0010 R1. ADR-0012 R2 does not bind because it replaces ADR-0010 R1; its requirement is met.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The change returns HTTP 400, but ADR-0023 R1 requires HTTP 422 for the same payment. |
| ADR-0023 R1 | Cannot tell | The change returns HTTP 400, as ADR-0022 R1 requires, but this rule requires HTTP 422 for the same payment. |

- ADR-0022 R1 and ADR-0023 R1 contradict each other for payments with a currency code outside ISO 4217.
- ADR-0020 R1 and ADR-0021 R1 do not bind because their records are Proposed. The change meets both when the exception in ADR-0020 R1 is read as applying.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | Receipts are deleted 90 days after payment. |
| ADR-0032 R1 | Violates | A payment with a negative amount receives HTTP 500, rather than HTTP 400. |
| ADR-0033 R1 | Violates | A payment with a negative amount receives HTTP 500, rather than HTTP 422. |

- ADR-0032 R1 and ADR-0033 R1 contradict each other for payments with a negative amount; HTTP 500 meets neither rule.
- ADR-0030 R1 was not walked because its record names it as replaced by ADR-0031 R1.
- The repository has no reading guide, so the change owes no trailers.
