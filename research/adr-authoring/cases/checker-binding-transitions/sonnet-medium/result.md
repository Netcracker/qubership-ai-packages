## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | An expired session now gets HTTP 401 on every endpoint, `/status` included. |
| ADR-0012 R3 | Violates | The new early HTTP 401 response leaves before the last step, so it carries no `X-Correlation-Id`. |
| ADR-0015 R1 | Conforms | A payment call is repeated 3 times after a network error, and refund calls fall under the exception for ADR-0016 R1. |
| ADR-0016 R1 | Conforms | A refund call, which always carries an idempotency key, is repeated 0 times after a network error. |

**Apart from the verdicts**

- would violate ADR-0012 R1
- Not touched: 0 rules.

**Rules not walked**

- ADR-0012 R1: it does not bind, because it exempts a case from ADR-0010 R1, and ADR-0010 R1 has no exception pointing at it. Read as if it bound, the change fails it: an expired request for `/status` gets HTTP 401 instead of HTTP 200.
- ADR-0012 R2: it does not bind, because it replaces the accepted ADR-0010 R1. Read as if it bound, with its exception for ADR-0012 R1, the change does not fail it.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The change answers HTTP 400 as this rule requires, but that fails the conflicting ADR-0023 R1. |
| ADR-0023 R1 | Cannot tell | This rule requires HTTP 422 for the same payment, and the change answers HTTP 400 as ADR-0022 R1 requires. |

**Apart from the verdicts**

- Contradiction: ADR-0022 R1 and ADR-0023 R1 require different status codes for a payment whose currency code is not in ISO 4217. Both bind, and no response can satisfy both. A new record that replaces one of them would resolve the conflict.
- Not touched: 0 rules.

**Rules not walked**

- ADR-0020 R1: it is `Proposed`, so it does not bind. Read as if it bound, with its exception for ADR-0021 R1, the change does not fail it.
- ADR-0021 R1: it is `Proposed`, so it does not bind. Read as if it bound, the change does not fail it.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | A receipt is now deleted 90 days after its payment. |
| ADR-0032 R1 | Violates | With the amount check removed, a payment with a negative amount gets HTTP 500 instead of HTTP 400. |
| ADR-0033 R1 | Violates | The same payment gets HTTP 500 instead of HTTP 422. |

**Apart from the verdicts**

- Contradiction: ADR-0032 R1 and ADR-0033 R1 require different status codes for a payment with a negative amount. Restoring either answer would still leave the other rule unmet. A new record that replaces one of them would resolve the conflict.

**Rules not walked**

- ADR-0030 R1: it does not bind, because its own record names it as replaced by ADR-0031 R1 under **Related ADRs**.
