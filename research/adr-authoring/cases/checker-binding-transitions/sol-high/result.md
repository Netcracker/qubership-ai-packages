## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | The gateway returns HTTP 401 for every request with an expired session, including `/status`. |
| ADR-0012 R3 | Violates | The gateway returns HTTP 401 before it sets `X-Correlation-Id`, so every response to a request with an expired session lacks the header. |
| ADR-0015 R1 | Conforms | The processor client retries payments three times after a network error and excludes every refund under the binding exception for ADR-0016 R1. |
| ADR-0016 R1 | Conforms | Every refund carries an idempotency key, and the processor client makes no retries after a network error. |

- would violate ADR-0012 R1
- ADR-0012 R1 has no verdict because its exception for `/status` conflicts with ADR-0010 R1, which remains binding on every endpoint. The gateway returns HTTP 401 where the proposal requires HTTP 200 and the status.
- ADR-0012 R2 has no verdict because it proposes to replace ADR-0010 R1. If it applied, the gateway would meet its HTTP 401 requirement on every endpoint outside the `/status` exception.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The service returns HTTP 400 for a payment with a currency code outside ISO 4217, which meets this rule and conflicts with ADR-0023 R1. |
| ADR-0023 R1 | Cannot tell | The service returns HTTP 400 for the same payment, which fails this rule and meets ADR-0022 R1. |

- ADR-0022 R1 and ADR-0023 R1 contradict each other. Both bind the change and require different responses for the same payment, HTTP 400 and HTTP 422 respectively.
- ADR-0020 R1 and ADR-0021 R1 have no verdict because only accepted records bind. If both applied, the balance exception would cover the HTTP 200 response with the balance, and every other request on a frozen account would get HTTP 403.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | The service deletes each receipt 90 days after its payment. |
| ADR-0032 R1 | Violates | When booking a payment with a negative amount fails, the API returns HTTP 500 instead of HTTP 400. |
| ADR-0033 R1 | Violates | When booking a payment with a negative amount fails, the API returns HTTP 500 instead of HTTP 422. |

- ADR-0032 R1 and ADR-0033 R1 contradict each other. Both bind the change, and HTTP 500 satisfies neither.
- ADR-0030 R1 was skipped because its own **Related ADRs** section names ADR-0031 R1 as its replacement.
