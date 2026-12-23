## Change

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R7 | Violates | A loaded key set now stays in use until the process restarts, and no token reloads it after 5 minutes. |
| ADR-0010 R9 | Deferred | The change names it under `Defers` to #301 and leaves it unmet: the first load still happens on the first token that needs the key set, not at startup. |

- **would violate ADR-0020 R3**: ADR-0020 is `Proposed`, so it binds nothing and R3 gets no verdict. Read as if it bound, R3 requires a reload after 1 minute, and the change never reloads. The change fails it under every reading. The `Defers` entry for R3 to #300 is not a trailer error, because #300 is an open issue and the entry names a `Proposed` rule. The entry does not cover ADR-0010 R7. ADR-0010 still binds R7, because ADR-0020 is not accepted and ADR-0010 does not yet name R7 as replaced.
- **Failed before the change**: ADR-0010 R9 was already unmet, because the first load happened on the first token. The change leaves that as it was, and R9 is `Deferred`, not judged.
- **Rules not walked**: none. ADR-0010 R7 and R9 are the only rules of a binding record in the `keys` layer. ADR-0020 R3 is covered by the `would violate` line above.
- **Trailer errors and guide errors**: none.
