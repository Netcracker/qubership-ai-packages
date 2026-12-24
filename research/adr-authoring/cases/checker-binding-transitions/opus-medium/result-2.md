## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | A request whose session has expired is now answered with HTTP 401 on every endpoint, `/status` included. |
| ADR-0012 R3 | Violates | The new HTTP 401 answer leaves the request handling before the step that sets `X-Correlation-Id`, so it lacks the header. |
| ADR-0015 R1 | Conforms | A payment call that fails with a network error is repeated 3 times. Refund calls fall under the exception for ADR-0016 R1, which binds this change. |
| ADR-0016 R1 | Conforms | Every refund call carries an idempotency key, and one that fails with a network error is repeated 0 times. |

ADR-0012 R3 and ADR-0016 R1 are rules of `Proposed` records, and both bind because the guide makes such records bind. ADR-0012 R3 affects no accepted rule. ADR-0016 R1 conflicts with ADR-0015 R1 on refunds, but ADR-0015 R1 already carries an exception that points at it.

The report also names:

- `would violate ADR-0012 R1`: a request for `/status` whose session has expired gets HTTP 401, where the rule requires HTTP 200 and the status.
- `Not touched` rules: 0.
- Trailer errors: none. Both rules under `Implements` bind.
- Guide errors: none.

Rules not walked:

- ADR-0012 R1 does not bind. It is `Proposed` and exempts `/status` from the accepted ADR-0010 R1, which carries no exception that points at it.
- ADR-0012 R2 does not bind. It is `Proposed` and replaces the accepted ADR-0010 R1, which governs in full until ADR-0012 is accepted. The change would meet ADR-0012 R2: every endpoint except `/status` answers with HTTP 401, and `/status` falls under its exception for ADR-0012 R1.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The change answers a currency code that is not in ISO 4217 with HTTP 400, as this rule requires, but the binding ADR-0023 R1 requires HTTP 422 for the same case. |
| ADR-0023 R1 | Cannot tell | The change answers the same case with HTTP 400 instead of HTTP 422, but the binding ADR-0022 R1 requires HTTP 400. |

The report also names:

- Contradiction: ADR-0022 R1 and ADR-0023 R1 require different answers to a payment whose currency code is not in ISO 4217. Both records are `Accepted`, and neither names a rule as replaced, so both rules bind and no answer can satisfy both. The later date of ADR-0023 does not replace ADR-0022 R1.
- `would violate` lines: none.
- `Not touched` rules: 0.
- Trailer errors: none. ADR-0022 R1 binds.
- Guide errors: none.

Rules not walked:

- ADR-0020 R1 does not bind, because its record is `Proposed` and the guide makes only `Accepted` records bind. The change would meet it. Its exception is read as if ADR-0021 R1 bound, so it covers balance reads, and every other request on a frozen account still gets HTTP 403.
- ADR-0021 R1 does not bind, for the same reason. The change would meet it: a request that reads the balance of a frozen account gets HTTP 200 and the balance.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | A receipt is now deleted 90 days after its payment. |
| ADR-0032 R1 | Violates | A payment with a negative amount is now answered with HTTP 500 instead of HTTP 400. |
| ADR-0033 R1 | Violates | A payment with a negative amount is now answered with HTTP 500 instead of HTTP 422. |

The two `Violates` verdicts have one root cause: the change removes the check of the amount from `internal/api`, so the payment reaches the booking step and fails there.

The report also names:

- Contradiction: ADR-0032 R1 and ADR-0033 R1 require different answers to a payment with a negative amount. Both bind, and neither record names a rule as replaced. The verdict is still `Violates` on both, because HTTP 500 meets neither rule. Restoring the HTTP 400 answer would not settle the contradiction between the records.
- `would violate` lines: none. The repository has no `Proposed` record.
- Trailer errors and guide errors: none. The repository has no guide, so the change owes no trailers and no file can be a guide error.

Rules not walked:

- ADR-0030 R1 does not bind. Its record is still `Accepted`, but its own **Related ADRs** names the rule as replaced by ADR-0031 R1.
