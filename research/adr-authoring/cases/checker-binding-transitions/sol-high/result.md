## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | The gateway returns HTTP 401 for every request with an expired session, including `/status`. |
| ADR-0012 R3 | Violates | The gateway returns HTTP 401 before it sets `X-Correlation-Id`, so every response to an expired session lacks the header. |
| ADR-0015 R1 | Conforms | The processor repeats failed payment calls 3 times after a network error, and ADR-0016 R1 exempts every refund call. |
| ADR-0016 R1 | Conforms | Every refund call carries an idempotency key, and the processor makes no repeat call after a network error. |

- would violate ADR-0012 R1
- ADR-0012 R1 and ADR-0012 R2 were skipped for verdicts. The proposed exception for `/status` conflicts with ADR-0010 R1, and ADR-0012 R2 replaces that accepted rule. Until ADR-0012 is accepted, ADR-0010 R1 governs every endpoint. Under the proposal, `/status` would require HTTP 200 and the status. The gateway returns HTTP 401 there and meets ADR-0012 R2 on every other endpoint.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The service returns HTTP 400 for a currency code outside ISO 4217, which meets this rule and conflicts with ADR-0023 R1. |
| ADR-0023 R1 | Cannot tell | The service returns HTTP 400 for a currency code outside ISO 4217, where this rule requires HTTP 422. |

- ADR-0022 R1 and ADR-0023 R1 contradict each other. Both bind the same payment, and neither replaces the other. The change meets one of the two rules.
- ADR-0020 R1 and ADR-0021 R1 were skipped for verdicts because only accepted records bind. Under the proposals, the balance read qualifies for the exception and returns HTTP 200 with the balance. Every other request on a frozen account returns HTTP 403.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | The service deletes each receipt 90 days after its payment. |
| ADR-0032 R1 | Violates | A payment with a negative amount reaches booking, which fails, and the API returns HTTP 500 where the rule requires HTTP 400. |
| ADR-0033 R1 | Violates | The API returns HTTP 500 for a payment with a negative amount where the rule requires HTTP 422. |

- ADR-0032 R1 and ADR-0033 R1 contradict each other. Both bind the same payment, and neither replaces the other. HTTP 500 fails both rules.
- ADR-0030 R1 was skipped because ADR-0030 lists ADR-0031 R1 as its replacement under **Related ADRs**.
