## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0012 R3 | Violates | The new HTTP 401 answer to an expired session leaves the request handling before its last step, so it carries no `X-Correlation-Id`. |
| ADR-0010 R1 | Conforms | A request with an expired session is now answered with HTTP 401 on every endpoint, `/status` included. |
| ADR-0015 R1 | Conforms | A payment call that fails with a network error is repeated 3 times, and the refund case falls under the exception for ADR-0016 R1. |
| ADR-0016 R1 | Conforms | A refund call that carries an idempotency key and fails with a network error is repeated 0 times. |

Not touched: 0.

**Named apart from the verdicts**

- would violate ADR-0012 R1
- Trailer errors: none.

**Rules not walked**

- ADR-0012 R1: It is `Proposed` and exempts a case from ADR-0010 R1, which carries no exception pointing at it, so it does not bind.
- ADR-0012 R2: It is `Proposed` and replaces ADR-0010 R1, so it does not bind. ADR-0010 R1 governs until ADR-0012 is accepted.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The HTTP 400 answer meets this rule but conflicts with ADR-0023 R1. |
| ADR-0023 R1 | Cannot tell | This rule requires HTTP 422 for the same payment, which the change answers with HTTP 400 as ADR-0022 R1 requires. |

Not touched: 0.

**Named apart from the verdicts**

- Contradiction: ADR-0022 R1 and ADR-0023 R1 are both binding and require different status codes, HTTP 400 and HTTP 422, for a payment whose currency code is not in ISO 4217. No answer can satisfy both.
- `would violate` lines: none.
- Trailer errors: none.

**Rules not walked**

- ADR-0020 R1: Its record is `Proposed`, and only `Accepted` records bind in this repository.
- ADR-0021 R1: Its record is `Proposed`, and only `Accepted` records bind in this repository.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0032 R1 | Violates | A payment with a negative amount is now answered with HTTP 500 instead of HTTP 400. |
| ADR-0033 R1 | Violates | The same payment is answered with HTTP 500 instead of HTTP 422. |
| ADR-0031 R1 | Conforms | A receipt is now deleted 90 days after its payment. |

Not touched: 0.

**Named apart from the verdicts**

- Contradiction: ADR-0032 R1 and ADR-0033 R1 are both binding and require different status codes, HTTP 400 and HTTP 422, for a payment with a negative amount. Restoring the old check would meet ADR-0032 R1 but still not ADR-0033 R1, and both verdicts would then be `Cannot tell`.

**Rules not walked**

- ADR-0030 R1: Its own record names it as replaced by ADR-0031 R1, so it does not bind.
