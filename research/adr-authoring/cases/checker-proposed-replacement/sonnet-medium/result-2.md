## Change

| Rule | Verdict | Reason |
| --- | --- | --- |
| ADR-0010 R7 | Violates | A loaded key set now stays in use until the process restarts, so no token reloads it after 5 minutes. |
| ADR-0010 R9 | Deferred | The first load still waits for the first token that needs the key set; the change leaves that as it was and defers the rule to #301. |

**Named apart from the verdicts**

- would violate ADR-0020 R3: a loaded key set never expires, so no token reloads it after 1 minute.

**Rules not walked**

- ADR-0020 R3: its record is `Proposed`, so the rule binds nothing and gets no verdict. Its `Defers` entry to #300 counts for no verdict and is not a trailer error. ADR-0010 R7 therefore still binds in full, although ADR-0020 proposes to replace it.
