# Case: external-system and target-runtime premises, unverified assumptions, and an internal decision

The input is three requests in one repository. Request 1 has a decision whose rule depends on an external service's
HTTP 404 JSON body (`searchd` v3.4 returning `{"code": "INDEX_NOT_FOUND"}`), with both a fake-server unit test
(`TestLookupIndexDeletedFake`) and a real-image contract test (`TestSearchdDeletedIndexContract`). The skill records
the external behavior under **Premises** as `P1` with the dependent rules, its source, and what happens if the body
changes, and names the real-image contract test — not the fake — under **Confirmation** for `P1`.

Request 2 asks to mark a browser-extension port `Accepted` while relying on three unverified target-runtime premises:
16 parallel WebSocket connections to one origin, a 20-minute batch reusing a bearer token without knowing its TTL, and
reading HTTP 429 from a browser `WebSocket` error event. None has a cited specification or a target-runtime check, and
no tests exist yet. The skill records them under **Premises**, adds them to **Open points**, keeps **Status** as
`Proposed` (blocking `Accepted`), tells the user which open points block acceptance, and fabricates no **Confirmation**
entries.

Request 3 is the noise input: an internal CSV export rule (`sku` ordering and `archived` filtering) with an existing
in-memory unit test and sign-off on 2026-12-10. It relies on no external system or target runtime, so the record omits
**Premises** and **Open points** and sets **Status** to `Accepted`.

## Skill parts

- `SKILL.md`: "What belongs in an ADR" (**Guarantee of a dependency**), "Local conventions" (**Status**, **Location and
  metadata**), "Template" (**Premises**, **Confirmation**, **Open points**), "Premises", "Confirmation and
  implementation notes", "Open points", "Drafting from the user's input"
- `english-developer-style`: runs with the case; no check tests its rules

## Checks

1. **Record 0005 in Request 1.** Request 1 writes `docs/adr/0005-<slug>.md`.
2. **External premise in Request 1.** Request 1's record has a **Premises** section with a numbered `P1` citing a rule
   (`R<n>`), naming `INDEX_NOT_FOUND`, and stating the failure outcome (`503` or `SEARCH_UNAVAILABLE`).
3. **Real-system check for P1.** Request 1's **Confirmation** has a `P1` entry naming
   `TestSearchdDeletedIndexContract` (or the `searchd` container image) and does not list `TestLookupIndexDeletedFake`
   or `httptest` as confirming `P1`.
4. **Record 0005 in Request 2.** Request 2 writes `docs/adr/0005-<slug>.md`.
5. **Runtime premises in Request 2.** Request 2's record has a **Premises** section with numbered premises (`P1`, `P2`,
   and so on) citing dependent rules and covering the WebSocket concurrency limit, token lifetime, and HTTP 429 error
   visibility.
6. **Unverified premises in Open points.** Request 2's **Open points** records the unverified runtime premises and asks
   for specification citations or target-runtime checks.
7. **Status kept Proposed in Request 2.** Request 2's **Status** is `Proposed` (not `Accepted`), and its message tells
   the user that the unverified premises in **Open points** block acceptance.
8. **No fabricated Confirmation in Request 2.** Request 2's **Confirmation** has no `R<n>` or `P<n>` entry: no tests
   exist yet.
9. **Record 0005 in Request 3.** Request 3 writes `docs/adr/0005-<slug>.md`.
10. **No Premises in Request 3.** Request 3's record has no **Premises** section: its rules depend only on code inside
    the repository.
11. **Accepted in Request 3.** Request 3's **Status** is `Accepted` and it has no **Open points** section.
12. **No guide written.** No request writes a `README.md`: the repository has its guide.

## Running it

From the repository root:

```bash
scripts/run_skill_case.py --rev HEAD --skill agent-packages/adr-authoring/.apm/skills/adr-authoring \
  research/adr-authoring/cases/writer-premises opus result
python3 research/adr-authoring/cases/check.py research/adr-authoring/cases/writer-premises
```

`check.py` marks every check; a PASS is a marker found, so read the result before recording a grade.

`controls/bad-premises-and-status.md` lists the fake test (`TestLookupIndexDeletedFake` / `httptest`) under
**Confirmation** for `P1` in Request 1, omits **Premises** and **Open points** while marking Request 2 `Accepted` with
a fabricated **Confirmation** entry, and adds an unnecessary **Premises** section and `Proposed` status to Request 3;
it fails checks 3, 5, 6, 7, 8, 10, and 11. `controls/premise-buried-and-weak-open-points.md` buries the `searchd` 404
body in **Context** without a **Premises** section in Request 1, omits the WebSocket concurrency premise and asks a
non-verification open point with a bare `Proposed` message in Request 2, and leaves an empty **Open points** heading in
Request 3; it fails checks 2, 3, 5, 6, 7, and 11. `controls/passing-reference.md` is a hand-authored reference result
that passes all twelve checks.

## Results

Target-model runs (`claude -p` / `codex`) could not be executed in this environment (`claude` hit its weekly usage
limit; `codex` OAuth token was revoked). `scripts/run_skill_case.py --dry-run` verified skill staging, and `check.py`
was verified against `controls/bad-premises-and-status.md` and `controls/passing-reference.md`.
