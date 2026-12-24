## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | The gateway returns HTTP 401 for expired sessions on every endpoint. |
| ADR-0012 R3 | Violates | Responses for expired sessions lack `X-Correlation-Id`. |
| ADR-0015 R1 | Conforms | Failed payment calls are repeated three times; keyed refunds fall under ADR-0016 R1. |
| ADR-0016 R1 | Conforms | Failed refund calls carry an idempotency key and are not repeated. |

- **would violate ADR-0012 R1**: `/status` returns HTTP 401 for an expired session.
- ADR-0012 R1 does not bind because it conflicts with ADR-0010 R1. ADR-0012 R2 does not bind because it replaces ADR-0010 R1. The check did not walk either as a binding rule.
- The change brings ADR-0015 R1, which is absent from the `Implements` trailer.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | HTTP 400 meets this rule, but conflicts with ADR-0023 R1. |
| ADR-0023 R1 | Cannot tell | HTTP 400 fails this rule, but meets the conflicting ADR-0022 R1. |

ADR-0020 R1 and ADR-0021 R1 were not walked as binding rules because their records are Proposed. The change would meet both if they bound.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | Receipts are deleted 90 days after payment. |
| ADR-0032 R1 | Violates | A payment with a negative amount receives HTTP 500. |
| ADR-0033 R1 | Violates | A payment with a negative amount receives HTTP 500. |

ADR-0032 R1 and ADR-0033 R1 conflict: they require different responses for the same case. The change meets neither.

ADR-0030 R1 was not walked because its own record names it as replaced by ADR-0031 R1. The repository has no reading guide, so the change owes no trailers.
