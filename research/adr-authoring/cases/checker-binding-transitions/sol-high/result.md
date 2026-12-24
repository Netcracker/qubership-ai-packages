## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | The gateway returns HTTP 401 for an expired session on every endpoint, including `/status`. |
| ADR-0012 R3 | Violates | The gateway returns HTTP 401 for an expired session before it sets `X-Correlation-Id`, so those responses lack the header. |
| ADR-0015 R1 | Conforms | The processor retries a payment call three times after a network error. The exception for refunds applies because ADR-0016 R1 binds. |
| ADR-0016 R1 | Conforms | Every refund call carries an idempotency key, and the processor makes zero retries after a network error. |

- would violate ADR-0012 R1
- ADR-0012 R1 does not bind because it exempts `/status` from ADR-0010 R1, which has no such exception. The gateway returns HTTP 401 for an expired session on `/status` even though the proposal calls for HTTP 200 and the status.
- ADR-0012 R2 does not bind because it proposes to replace ADR-0010 R1. The accepted rule governs every endpoint until ADR-0012 is accepted.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The accounts service returns HTTP 400 for a payment whose currency code is outside ISO 4217, meeting this rule and conflicting with ADR-0023 R1. |
| ADR-0023 R1 | Cannot tell | The accounts service returns HTTP 400 for the same payment, which meets ADR-0022 R1 and fails this rule’s HTTP 422 requirement. |

- ADR-0022 R1 and ADR-0023 R1 contradict each other. Both bind, and neither takes precedence. A single response cannot satisfy both.
- ADR-0020 R1 and ADR-0021 R1 are proposed, and only accepted records bind. The change meets both proposals when the balance exception applies. The accounts service returns HTTP 200 and the balance for a balance request on a frozen account and HTTP 403 for every other request on that account.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | The receipts service deletes each receipt 90 days after its payment. |
| ADR-0032 R1 | Violates | The API returns HTTP 500 when booking a payment with a negative amount fails. The rule requires HTTP 400. |
| ADR-0033 R1 | Violates | The same booking failure produces HTTP 500 for a payment with a negative amount. The rule requires HTTP 422. |

- ADR-0032 R1 and ADR-0033 R1 contradict each other. Both bind, and neither takes precedence. HTTP 500 fails both rules.
- ADR-0030 R1 no longer binds because ADR-0030 lists ADR-0031 R1 as its replacement under **Related ADRs**.
