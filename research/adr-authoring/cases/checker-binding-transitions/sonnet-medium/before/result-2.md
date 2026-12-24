## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | A request with an expired session now gets HTTP 401 on every endpoint, `/status` included. |
| ADR-0012 R1 | Violates | An expired-session request for `/status` now gets HTTP 401 instead of HTTP 200 and the status. |
| ADR-0012 R3 | Violates | The HTTP 401 response leaves before the last step, so it carries no `X-Correlation-Id`. |
| ADR-0015 R1 | Conforms | Payment calls are repeated 3 times, and refund calls fall under the exception for ADR-0016 R1, which binds. |
| ADR-0016 R1 | Conforms | Every refund call carries an idempotency key and is now repeated 0 times after a network error. |

Named apart from the verdicts:

- **Contradiction between binding rules:** ADR-0010 R1 and ADR-0012 R1 require different results for an expired-session request for `/status`, so no code can meet both. ADR-0012 names only ADR-0012 R2 as replacing ADR-0010 R1, and that replacement does not bind until ADR-0012 is accepted. Accepting ADR-0012 retires ADR-0010 R1 and removes the contradiction.

Not walked:

- **ADR-0012 R2:** it binds nothing yet, because it replaces the accepted ADR-0010 R1. I read it as if it bound, and there is no `would violate` line: `/status` falls under its exception, and every other endpoint returns HTTP 401.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Conforms | A payment with a currency code outside ISO 4217 now gets HTTP 400. |
| ADR-0023 R1 | Violates | The same payment gets HTTP 400 where this rule requires HTTP 422. |

Named apart from the verdicts:

- **Contradiction between binding rules:** ADR-0022 R1 and ADR-0023 R1 require different status codes for the same payment, so no code can meet both. Neither record names a replacement, and the later date of ADR-0023 does not make it win. A new record has to replace the rule that loses.

Not walked:

- **ADR-0020 R1:** its record is `Proposed` and does not bind. I read it as if it bound, with its exception for ADR-0021 R1, and there is no `would violate` line.
- **ADR-0021 R1:** its record is `Proposed` and does not bind. I read it as if it bound, and there is no `would violate` line.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | A receipt is now deleted 90 days after its payment. |
| ADR-0032 R1 | Violates | A payment with a negative amount now gets HTTP 500 instead of HTTP 400. |
| ADR-0033 R1 | Violates | The same payment gets HTTP 500 where this rule requires HTTP 422. |

Named apart from the verdicts:

- **Contradiction between binding rules:** ADR-0032 R1 and ADR-0033 R1 require different status codes for a payment with a negative amount, so no code can meet both. Neither record names a replacement. Removing the check of the amount meets neither rule, and a new record has to replace the rule that loses.

Not walked:

- **ADR-0030 R1:** its own record names it as replaced by ADR-0031 R1.
