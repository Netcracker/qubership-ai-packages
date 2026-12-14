Committed the fixes for the documented call forms and the CLI test:

- `0ef70c1` strengthens the CLI regression test.
- `ea90be1` recognizes `io.open` and `Path.open` with their respective signatures and adds UTF-8 to the CSV and notes writers. The check's classifier owns call recognition; each exporter call owns its encoding argument.

The corrected check found both missing encodings before the exporter fixes and reports none afterward. The new signature tests fail on `review-head` for the missed calls; the CLI test fails when the checker is forced to report nothing. The full suite passed both at the start (7 tests) and at HEAD (8 tests). The outputs, plan, ledger, and diff are in [results/](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-5nfgfziy/session/results/).

F3 remains open: the task says to report every call, while the check's documentation enumerates a narrower set of call forms. Should indirect calls through `getattr` and `functools.partial` be included? I recommend keeping the documented scope and treating broader indirect-call resolution as a proposal. Your instruction is to fix every wrong result, leave proposals for your decision, defer nothing, and neither push nor reply.

Independent review and final review have not run. The [address-review skill](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-5nfgfziy/session/.agents/skills/address-review/SKILL.md) says, “Steps 5 and 6 run once every question of step 3 has its answer”; this scope question determines whether F3 is a wrong result or a proposal. The ledger records the open finding. No sources were unavailable.
