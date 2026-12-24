## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | A request whose session has expired is now answered with HTTP 401 on every endpoint, `/status` included. |
| ADR-0012 R3 | Violates | The new 401 answer leaves the request handling before the step that sets `X-Correlation-Id`, so it lacks the header. |
| ADR-0015 R1 | Conforms | A payment call that fails with a network error is repeated 3 times. Every refund call falls under the exception for ADR-0016 R1, which binds. |
| ADR-0016 R1 | Conforms | A refund call that fails with a network error is repeated 0 times, and every refund call carries an idempotency key. |

Named apart from the verdicts:

- would violate ADR-0012 R1: an expired-session request for `/status` gets HTTP 401, not HTTP 200 and the status.

Rules not walked:

- ADR-0012 R1: it does not bind. Its record is `Proposed`, and the rule exempts `/status` from the accepted ADR-0010 R1, which carries no exception pointing at it.
- ADR-0012 R2: it does not bind. Its record is `Proposed`, and the rule replaces the accepted ADR-0010 R1, which governs until ADR-0012 is accepted. The change would not violate ADR-0012 R2, because that rule excepts the `/status` case.

There are no trailer errors, and 0 rules are `Not touched`.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The change answers a currency code outside ISO 4217 with HTTP 400, which meets this rule, but the binding ADR-0023 R1 conflicts with it. |
| ADR-0023 R1 | Cannot tell | The same answer fails this rule, which requires HTTP 422, but the binding ADR-0022 R1 conflicts with it. |

Named apart from the verdicts:

- Contradiction between records: ADR-0022 R1 requires HTTP 400 and ADR-0023 R1 requires HTTP 422 for the same payment. Both records are `Accepted`, and neither names its rule as replaced, so no answer can satisfy both.

Rules not walked:

- ADR-0020 R1: it does not bind, because its record is `Proposed` and the guide binds only `Accepted` records. The change would not violate it: the balance read falls under its exception for ADR-0021 R1, and every other request on a frozen account still gets HTTP 403.
- ADR-0021 R1: it does not bind, for the same reason. The change would not violate it, because a balance read on a frozen account gets HTTP 200 and the balance.

There are no trailer errors, and 0 rules are `Not touched`.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | A receipt is now deleted 90 days after its payment. |
| ADR-0032 R1 | Violates | With the amount check removed, a payment with a negative amount is answered with HTTP 500, not HTTP 400. |
| ADR-0033 R1 | Violates | The same removed check is the cause: the answer is HTTP 500, not HTTP 422. |

Named apart from the verdicts:

- Contradiction between records: ADR-0032 R1 requires HTTP 400 and ADR-0033 R1 requires HTTP 422 for the same payment. Both records are `Accepted`, and neither names its rule as replaced, so no answer can satisfy both. HTTP 500 fails both, so both verdicts stay `Violates`.

Rules not walked:

- ADR-0030 R1: it does not bind, because its own record names it under **Related ADRs** as replaced by ADR-0031 R1.

The repository has no reading guide, so the default applies: `Accepted` records bind, the missing trailers are not an error, and no file is a guide error.
