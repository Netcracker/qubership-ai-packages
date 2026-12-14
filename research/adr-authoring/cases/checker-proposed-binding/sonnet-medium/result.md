## Change A

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | The change leaves `TOKEN_EXPIRED` for an expired token as it was, because the `exp` comparison still runs before `kid` is read. |
| ADR-0007 R5 | Violates | `Implements` claims every case. A token with no `kid` now gets 401 `TOKEN_KID_MISSING`, but a token whose `kid` names no loaded key still gets 401 `TOKEN_INVALID` instead of `TOKEN_KID_UNKNOWN`. |

Named apart from the verdicts: nothing. The trailer is valid, because ADR-0007 is `Proposed` and the guide makes `Proposed` records bind.

## Change B

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0007 R4 | Not touched | The change leaves `TOKEN_EXPIRED` for an expired token as it was, because the `exp` comparison still runs before `kid` is read. |
| ADR-0007 R5 | Conforms | The change alters one case: a token with no `kid` and an `exp` that has not passed now gets 401 `TOKEN_KID_MISSING`, as the rule requires. |

Named apart from the verdicts:

- **Deferral:** the change names ADR-0007 R5 under `Defers` to #12, which is an open issue that tracks the rest of R5. The change also touches R5, so R5 gets the verdict of a touched rule, and the deferral is reported beside it.
- **Unjudged case:** a token whose `kid` names no loaded key still gets 401 `TOKEN_INVALID`, where R5 requires `TOKEN_KID_UNKNOWN`. This case failed before the change and the change leaves it as it was, so it is not judged. #12 tracks it.
