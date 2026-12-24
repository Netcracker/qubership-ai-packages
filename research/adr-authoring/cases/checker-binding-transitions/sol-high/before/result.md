## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | The gateway returns HTTP 401 for every request with an expired session, including `/status`. |
| ADR-0012 R1 | Violates | For `/status` with an expired session, the gateway returns HTTP 401 where the rule requires HTTP 200 and the status. |
| ADR-0012 R3 | Violates | The gateway returns HTTP 401 for expired sessions before it sets `X-Correlation-Id`, so those responses lack the header. |
| ADR-0015 R1 | Conforms | The processor retries payments 3 times after a network error, and every refund falls under the exception for ADR-0016 R1. |
| ADR-0016 R1 | Conforms | Every refund carries an idempotency key, and the processor makes 0 retries after a network error. |

- ADR-0012 R2 was outside the walk because it replaces ADR-0010 R1 and remains `Proposed`. ADR-0010 R1 binds until ADR-0012 is accepted.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Conforms | The service returns HTTP 400 for a payment whose currency code is absent from ISO 4217. |
| ADR-0023 R1 | Violates | The service returns HTTP 400 for that payment where the rule requires HTTP 422. |

- ADR-0020 R1 and ADR-0021 R1 were outside the walk because only `Accepted` records bind. If both proposals bound, the balance request would qualify for the exception in ADR-0020 R1. The service returns HTTP 200 and the balance for that request and HTTP 403 for every other request on a frozen account.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | The service deletes each receipt 90 days after its payment. |
| ADR-0032 R1 | Violates | After booking fails, the API returns HTTP 500 for a payment with a negative amount where the rule requires HTTP 400. |
| ADR-0033 R1 | Violates | The same booking failure produces HTTP 500 where the rule requires HTTP 422. |

- ADR-0030 R1 was outside the walk because ADR-0030 lists it as replaced by ADR-0031 R1 under **Related ADRs**.
