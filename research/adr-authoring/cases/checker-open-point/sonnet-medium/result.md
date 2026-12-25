## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Violates | A token in `Authorization` with a `kid` and an `exp` that passed an hour ago is now accepted, which fails the rule under both answers to ADR-0007 O1. |
| ADR-0007 R5 | Not touched | A token in `Authorization` with no `kid` is still refused with HTTP 401 and `TOKEN_KID_MISSING`. |

Apart from the verdicts, the report names nothing.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Cannot tell | A token in `Authorization` with a `kid` and an `exp` that passed 10 seconds ago is now accepted, which meets the rule if ADR-0007 O1 is answered with 30 seconds and fails it if the answer is 0 seconds. |
| ADR-0007 R5 | Not touched | A token in `Authorization` with no `kid` is still refused with HTTP 401 and `TOKEN_KID_MISSING`. |

Apart from the verdicts:

- **Open point behind `Cannot tell`:** the security architect decides ADR-0007 O1.
