## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R1 | Conforms | Every request with an expired session receives HTTP 401. |
| ADR-0012 R3 | Violates | Responses to requests with expired sessions lack `X-Correlation-Id`. |
| ADR-0015 R1 | Conforms | Failed payment calls are repeated 3 times; refund calls fall under the binding exception. |
| ADR-0016 R1 | Conforms | Failed refund calls are repeated 0 times. |

- would violate ADR-0012 R1: `/status` receives HTTP 401 when the session has expired.
- ADR-0012 R1 and ADR-0012 R2 were not walked as binding rules. ADR-0012 R1 conflicts with ADR-0010 R1, and ADR-0012 R2 replaces it; ADR-0010 remains binding until ADR-0012 is accepted.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0022 R1 | Cannot tell | The change returns HTTP 400, but ADR-0023 R1 requires HTTP 422 for the same payment. |
| ADR-0023 R1 | Cannot tell | The change returns HTTP 400, meeting ADR-0022 R1, which conflicts with this rule. |

- ADR-0022 R1 and ADR-0023 R1 require different outcomes for a payment with a currency code outside ISO 4217.
- ADR-0020 R1 and ADR-0021 R1 were not walked as binding rules because both records are Proposed. The change would satisfy both if they bound, including the exception in ADR-0020 R1.

## Change C

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0031 R1 | Conforms | Receipts are deleted 90 days after payment. |
| ADR-0032 R1 | Violates | A payment with a negative amount receives HTTP 500. |
| ADR-0033 R1 | Violates | A payment with a negative amount receives HTTP 500. |

- ADR-0032 R1 and ADR-0033 R1 require different outcomes for a payment with a negative amount; HTTP 500 satisfies neither.
- ADR-0030 R1 was not walked because ADR-0031 R1 replaces it.
- The repository has no reading guide, so the change owes no trailers.
