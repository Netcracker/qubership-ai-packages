## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | The gateway returns HTTP 401 for every request with an expired session, including `/status`. |
| ADR-0012 R3 | Violates | The gateway returns HTTP 401 before it sets `X-Correlation-Id`, so every response to an expired session lacks the header. |
| ADR-0015 R1 | Conforms | The processor retries failed payment calls three times after a network error. The exception for refunds applies because ADR-0016 R1 binds. |
| ADR-0016 R1 | Conforms | The processor skips retries after a network error on a refund call. Every refund call carries an idempotency key. |

- `would violate ADR-0012 R1`. For an expired session, the gateway returns HTTP 401 on `/status`. The proposed rule requires HTTP 200 and the status.
- ADR-0012 R1 was skipped because it exempts `/status` from ADR-0010 R1, which has no exception for that endpoint.
- ADR-0012 R2 was skipped because it proposes to replace ADR-0010 R1. The accepted rule binds in full until the replacement is accepted.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The accounts service returns the required HTTP 400 for a currency code outside ISO 4217, but ADR-0023 R1 requires HTTP 422 for the same payment. |
| ADR-0023 R1 | Cannot tell | The accounts service returns HTTP 400, which satisfies the conflicting rule ADR-0022 R1. |

- ADR-0022 R1 and ADR-0023 R1 contradict each other. Both bind, and a single response cannot have both status codes.
- ADR-0020 R1 and ADR-0021 R1 were skipped because the guide binds only accepted records. If both proposals applied, the balance read would fall under the exception in ADR-0020 R1. The service returns HTTP 200 and the balance for that request and HTTP 403 for every other request on a frozen account.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | The receipts service deletes each receipt 90 days after payment. |
| ADR-0032 R1 | Violates | The API returns HTTP 500 after booking fails for a negative amount. The rule requires HTTP 400. |
| ADR-0033 R1 | Violates | The API returns HTTP 500 after booking fails for a negative amount. The rule requires HTTP 422. |

- ADR-0030 R1 was skipped because ADR-0030 names ADR-0031 R1 as its replacement.
