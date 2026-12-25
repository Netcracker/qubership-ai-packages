## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R3 | Violates | The new HTTP 401 response for an expired session leaves before the last step, so it carries no `X-Correlation-Id`. |
| ADR-0010 R1 | Conforms | A request with an expired session is now answered with HTTP 401 on every endpoint, `/status` included. |
| ADR-0015 R1 | Conforms | A payment call that fails with a network error is repeated 3 times, and refunds fall under the exception for ADR-0016 R1. |
| ADR-0016 R1 | Conforms | A refund call, which always carries an idempotency key, is repeated 0 times after a network error. |

`would violate ADR-0012 R1`

- **Not touched:** 0 rules.
- **Trailers:** no errors.
- **Why ADR-0012 R3 and ADR-0016 R1 bind:** both records are `Proposed`, which binds in this repository. ADR-0012 R3 replaces no accepted rule and conflicts with none. ADR-0016 R1 exempts a case from ADR-0015 R1, which already carries an exception that points at it.
- **ADR-0012 R1, not walked:** it does not bind, because it exempts `/status` from ADR-0010 R1, and ADR-0010 R1 carries no exception for it. Read as if it bound, the change fails it, hence the `would violate` line.
- **ADR-0012 R2, not walked:** it does not bind, because it replaces ADR-0010 R1. Read as if it bound, with its exception for ADR-0012 R1, the change does not fail it.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The change answers a currency code outside ISO 4217 with HTTP 400, which meets this rule and conflicts with ADR-0023 R1. |
| ADR-0023 R1 | Cannot tell | The same case requires HTTP 422 under this rule, and the change answers HTTP 400. |

- **Contradiction:** ADR-0022 R1 and ADR-0023 R1 require different status codes for the same payment, so no change can meet both. Both records are `Accepted`, and neither replaces the other. A new record that replaces one of the two rules would resolve the conflict.
- **Not touched:** 0 rules.
- **Trailers:** no errors.
- **ADR-0020 R1, not walked:** its record is `Proposed`, which does not bind here. Read as if it bound, with its exception for ADR-0021 R1, the change does not fail it.
- **ADR-0021 R1, not walked:** its record is `Proposed`. Read as if it bound, the change does not fail it.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0032 R1 | Violates | With the amount check removed, a payment with a negative amount is answered with HTTP 500 instead of HTTP 400. |
| ADR-0033 R1 | Violates | The same payment is answered with HTTP 500 instead of HTTP 422. |
| ADR-0031 R1 | Conforms | A receipt is now deleted 90 days after its payment. |

- **Contradiction:** ADR-0032 R1 and ADR-0033 R1 require different status codes for a payment with a negative amount. Restoring a check can meet only one of them until a new record replaces the other rule.
- **ADR-0030 R1, not walked:** it does not bind, because its own record names it as replaced by ADR-0031 R1.
- **Trailers:** the repository has no guide to its records, so no trailers are owed.
