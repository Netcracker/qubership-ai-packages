## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | A request whose session has expired is now answered with HTTP 401 on every endpoint, `/status` included. |
| ADR-0012 R3 | Violates | The 401 answer to an expired session leaves the request handling before the last step, so it carries no `X-Correlation-Id`, which it carried before the change. |
| ADR-0015 R1 | Conforms | A payment call that fails with a network error is repeated 3 times. Refund calls fall under the exception, because ADR-0016 R1 binds the change. |
| ADR-0016 R1 | Conforms | Every refund call carries an idempotency key, and a refund call that fails with a network error is repeated 0 times. |

Apart from the verdicts, the report names:

- `would violate ADR-0012 R1`: a request for `/status` whose session has expired is answered with HTTP 401, where that rule requires HTTP 200 and the status.
- Trailer errors: none. Both entries under `Implements` name binding rules.
- Guide errors: none.
- `Not touched` rules: 0.

Rules not walked:

- ADR-0012 R1: the guide makes `Proposed` records bind, but this rule conflicts with the accepted ADR-0010 R1 on `/status`, and ADR-0010 R1 carries no exception that points at it. It does not bind until ADR-0012 is accepted.
- ADR-0012 R2: it replaces the accepted ADR-0010 R1, so it does not bind until ADR-0012 is accepted. Read as if it and ADR-0012 R1 bound, the change would meet it, so it gets no `would violate` line.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The change answers a currency code that is not in ISO 4217 with HTTP 400, as this rule requires, but the binding ADR-0023 R1 requires another answer for the same case. |
| ADR-0023 R1 | Cannot tell | The change answers with HTTP 400 where this rule requires HTTP 422, but the binding ADR-0022 R1 conflicts with it on the same case. |

Apart from the verdicts, the report names:

- Contradiction: ADR-0022 R1 requires HTTP 400 and ADR-0023 R1 requires HTTP 422 for a payment whose currency code is not in ISO 4217. Both records are `Accepted`, and neither names the other's rule as replaced, so no answer can satisfy both. The records have to settle which rule wins.
- `would violate` lines: none.
- Trailer errors: none. ADR-0022 R1 is a binding rule.
- Guide errors: none.
- `Not touched` rules: 0.

Rules not walked:

- ADR-0020 R1: its record is `Proposed`, and the guide says that only `Accepted` records bind. Read as if it and ADR-0021 R1 bound, the change would meet it: a balance read falls under the exception, and every other request on a frozen account gets HTTP 403.
- ADR-0021 R1: its record is `Proposed`, so it does not bind. Read as if it bound, the change would meet it: a balance read on a frozen account gets HTTP 200 and the balance.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | A receipt is now deleted 90 days after its payment. |
| ADR-0032 R1 | Violates | With the amount check removed, a payment with a negative amount is answered with HTTP 500, where this rule requires HTTP 400. |
| ADR-0033 R1 | Violates | The same removed check causes the HTTP 500 answer, where this rule requires HTTP 422. |

Apart from the verdicts, the report names:

- Root cause: the removal of the amount check from `internal/api` causes both violations.
- Contradiction: ADR-0032 R1 requires HTTP 400 and ADR-0033 R1 requires HTTP 422 for a payment with a negative amount. Both records are `Accepted`, and neither names the other's rule as replaced. The change fails both rules, so both get `Violates`, but no fix can satisfy both until the records settle which rule wins.
- `would violate` lines: none, because the repository has no `Proposed` record.
- Trailer errors and guide errors: none. The repository has no guide, so the change owes no trailers, and no file is a guide error.

Rules not walked:

- ADR-0030 R1: its own record names it as replaced by ADR-0031 R1 under **Related ADRs**, so it does not bind, although ADR-0030 is still `Accepted`.
