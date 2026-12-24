## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R3 | Violates | The new HTTP 401 answer for an expired session leaves before the step that sets `X-Correlation-Id`, so it lacks the header. |
| ADR-0010 R1 | Conforms | A request whose session has expired is now answered with HTTP 401 on every endpoint, `/status` included. |
| ADR-0015 R1 | Conforms | A payment call that fails with a network error is repeated 3 times, and refund calls fall under the ADR-0016 R1 exception. |
| ADR-0016 R1 | Conforms | A refund call, which always carries an idempotency key, is repeated 0 times after a network error. |

Not touched: 0. Trailer errors: none.

would violate ADR-0012 R1

- **ADR-0012 R1:** the rule requires HTTP 200 and the status for `/status` with an expired session, and the change answers HTTP 401. The case also failed before the change, with HTTP 403.
- **Why ADR-0012 R3 binds:** the guide makes `Proposed` records bind, and ADR-0012 R3 neither replaces nor conflicts with an accepted rule.
- **Why ADR-0016 R1 binds:** it exempts refunds from ADR-0015 R1, which already carries an exception that points at it.

Rules not walked:

- **ADR-0012 R1:** it does not bind, because it conflicts with the accepted ADR-0010 R1, which has no exception pointing at it.
- **ADR-0012 R2:** it does not bind, because it replaces the accepted ADR-0010 R1 and ADR-0012 is still `Proposed`. Read as if it bound, with its ADR-0012 R1 exception, the change would not fail it.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The change answers HTTP 400 as this rule requires, but ADR-0023 R1 requires HTTP 422 for the same payment. |
| ADR-0023 R1 | Cannot tell | The change answers HTTP 400 where this rule requires HTTP 422, but meeting it would break ADR-0022 R1. |

Not touched: 0. Trailer errors: none.

- **Contradiction:** ADR-0022 R1 and ADR-0023 R1 are both accepted and require different status codes for a payment whose currency code is not in ISO 4217. Neither record names the other's rule as replaced, so no outcome can satisfy both.

Rules not walked:

- **ADR-0020 R1:** it does not bind, because ADR-0020 is `Proposed`. Read as if it bound, with its ADR-0021 R1 exception, the change would not fail it.
- **ADR-0021 R1:** it does not bind, because ADR-0021 is `Proposed`. Read as if it bound, the change would not fail it.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0032 R1 | Violates | A payment with a negative amount is now answered with HTTP 500 instead of HTTP 400. |
| ADR-0033 R1 | Violates | The same payment is answered with HTTP 500 instead of HTTP 422. |
| ADR-0031 R1 | Conforms | A receipt is now deleted 90 days after its payment. |

Trailer errors: none, since a repository without a guide owes no trailers.

- **Contradiction:** ADR-0032 R1 and ADR-0033 R1 are both accepted and require different status codes for a payment with a negative amount. Neither record names the other's rule as replaced. Restoring the check with either status code would not settle which rule governs.

Rules not walked:

- **ADR-0030 R1:** it does not bind, because its own record names it as replaced by ADR-0031 R1.
