## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | The gateway returns HTTP 401 for expired sessions on every endpoint, including `/status`. |
| ADR-0012 R1 | Violates | For an expired session, `/status` returns HTTP 401 instead of HTTP 200 with the status. |
| ADR-0012 R3 | Violates | The gateway returns early for expired sessions, skipping the step that sets `X-Correlation-Id`. |
| ADR-0015 R1 | Conforms | The processor client retries failed payment calls 3 times after a network error. The exception covers every refund call. |
| ADR-0016 R1 | Conforms | The processor client retries a refund call with an idempotency key 0 times after a network error. |

- ADR-0012 R2 has no verdict. It proposes to replace ADR-0010 R1, which binds the change until ADR-0012 is accepted. The gateway returns HTTP 401 on every endpoint that ADR-0012 R2 covers.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Conforms | The accounts service returns HTTP 400 for a payment whose currency code is absent from ISO 4217. |
| ADR-0023 R1 | Violates | The accounts service returns HTTP 400 for the same payment, which this rule requires it to reject with HTTP 422. |

- ADR-0020 R1 and ADR-0021 R1 have no verdict because the guide binds only accepted records. The balance read returns HTTP 200 with the balance, and the exception in ADR-0020 R1 covers that read. Every other request on a frozen account returns HTTP 403.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | The receipts service deletes each receipt 90 days after payment. |
| ADR-0032 R1 | Violates | The API skips the amount check and returns HTTP 500 when booking a negative payment fails. The rule requires HTTP 400. |
| ADR-0033 R1 | Violates | The same booking failure produces HTTP 500 for a negative payment. The rule requires HTTP 422. |

- ADR-0030 R1 was skipped because its own record names ADR-0031 R1 as its replacement.
