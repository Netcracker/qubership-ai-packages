## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | The gateway returns HTTP 401 for every request with an expired session, including `/status`. |
| ADR-0012 R3 | Violates | The gateway returns HTTP 401 for expired sessions before it sets `X-Correlation-Id`, so those responses lack the header. |
| ADR-0015 R1 | Conforms | The processor retries a payment 3 times after a network error. The exception for refunds applies because ADR-0016 R1 binds. |
| ADR-0016 R1 | Conforms | The processor makes no retries after a network error on a refund, and every refund carries an idempotency key. |

- would violate ADR-0012 R1
- ADR-0012 R1 is nonbinding because its `/status` exception conflicts with ADR-0010 R1, which has no exception for `/status`. The gateway returns HTTP 401 where the proposal requires HTTP 200 and the status.
- ADR-0012 R2 is nonbinding because it proposes to replace ADR-0010 R1. The accepted rule governs in full until ADR-0012 is accepted.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The service returns HTTP 400 for a payment with a currency code outside ISO 4217, which meets this rule and conflicts with ADR-0023 R1. |
| ADR-0023 R1 | Cannot tell | The service returns HTTP 400 for the same payment, which fails this rule and meets ADR-0022 R1. |

- ADR-0022 R1 and ADR-0023 R1 contradict each other. Both bind, and the same payment cannot receive both HTTP 400 and HTTP 422.
- ADR-0020 R1 and ADR-0021 R1 are nonbinding because the guide binds only accepted records. If both proposals bound, the balance read would fall under the exception in ADR-0020 R1. The service returns HTTP 200 and the balance for that read and HTTP 403 for every other request on a frozen account.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | The service deletes each receipt 90 days after its payment. |
| ADR-0032 R1 | Violates | A payment with a negative amount reaches booking, which fails, and the API returns HTTP 500. This rule requires HTTP 400. |
| ADR-0033 R1 | Violates | The same booking failure produces HTTP 500 for a payment with a negative amount. This rule requires HTTP 422. |

- ADR-0030 R1 is nonbinding because ADR-0030 names ADR-0031 R1 as its replacement under **Related ADRs**.
