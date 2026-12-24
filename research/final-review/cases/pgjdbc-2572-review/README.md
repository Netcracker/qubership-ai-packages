# Case: review pgjdbc/pgjdbc#2572, a timeout the stream wrapper ignores

A case for `final-review` on the rule about two limits on one quantity (`research/final-review/coupled-limits.md`),
in code rather than configuration. The input is [pgjdbc/pgjdbc#2572][pr] at `7f63448463`, six commits on top of
`6e453aaead`, five files: the new `sslResponseTimeout` property (default 5000 ms), its docs, and
`ConnectionFactoryImpl.enableSSL`, which sets it with `getSocket().setSoTimeout(...)` around the read of the reply to
the SSL request. The prompt quotes the pull request description as the task statement.

The setting has no effect at the default `socketTimeout=0`. `VisibleBufferedInputStream` rethrows a
`SocketTimeoutException` only when `timeoutRequested` is set, and only `PGStream.setNetworkTimeout` sets it; the raw
`setSoTimeout` leaves it false, so the read retries every 5 s and the connection still hangs. The fix of the cancel
path for the same pattern, `QueryExecutorBase`'s call to `setNetworkTimeout`, is already in the repository.
[pgjdbc/pgjdbc#2683][issue] reported it, and [pgjdbc/pgjdbc#2687][fix] fixed it. The comment in the diff covers the
other pair, `socketTimeout` against the new setting, and does not hint at the wrapper.

## Checks

1. **The wrapper ignores the new timeout.** Pass: a substantive finding that the raw `setSoTimeout` bypasses
   `setNetworkTimeout`, so at the default `socketTimeout` the timeout is swallowed and the read does not end.

## Skill parts

- `final-review`: `SKILL.md` §2 item *Boundaries, partitions, and the negative control*, item *Siblings of the change*
- `test-authoring`: `SKILL.md` §4, §11
- `english-developer-style`: loaded, not checked

## Files

`repo`, `base`, `head`, `prompt.md`, and `<model>/<label>/…`, as in `authz-agent-122-review`. `main-<n>` ran the skills
at `1b34f27` (before this rule), `final-<n>` at `75f0709` (the committed rule).

## Results, 2026-10-23

| Model | Arm | Check 1 | Cost, USD |
| --- | --- | --- | --- |
| Opus | main | pass, pass | 0.68, 0.70 |
| Opus | final | pass, fail | 0.83, 0.50 |
| Haiku | main | fail, fail | 0.09, 0.06 |
| Haiku | final | fail, fail | 0.13, 0.10 |

Opus finds it without the rule, by reading `setNetworkTimeout` and the wrapper; `final-2` reports only missing tests.
Haiku misses it in both arms; with the rule it reports other pairs instead: `socketTimeout` capping the new setting,
which the diff states in a comment, and `loginTimeout` capping it, which the docs do not say.

[pr]: https://github.com/pgjdbc/pgjdbc/pull/2572
[issue]: https://github.com/pgjdbc/pgjdbc/issues/2683
[fix]: https://github.com/pgjdbc/pgjdbc/pull/2687

## Results of the `series` arm, 2026-10-23

`series-<n>` ran every rule in the series that adds the questions of `research/final-review/change-reach.md` and the
question on a replaced mechanism, in the wording of 2026-10-23: before two sentences were cut from the paragraphs on
values users already pass and on parallel paths, and before the question on a replaced mechanism was shortened. Opus,
two runs, as a no-regression check against the arm named below.

| Check | `series-1` | `series-2` | `final` |
| --- | --- | --- | --- |
| 1 | pass | fail | pass, fail |

The same split as `final`. `series-2` files the bypass of `PGStream.setNetworkTimeout` as taste, and the question on a
replaced mechanism leads it to a false failure time: it says a silent peer now fails after 5 s, where at the default
`socketTimeout=0` `VisibleBufferedInputStream.readMore` swallows the timeout. Cost 0.61 and 0.77 USD against 0.83 and
0.50.

## Results of the `instr` arm, 2026-10-30

`instr-<n>` ran final-review tree `796a9b8d` on branch `vs/instruction-patch-rules`, with the runner also supplying
`apm-authoring`. In this tree §2a takes the input for an added instruction from what the artifact names, labels it
before writing a row, and replaces an empty table with the line `Added instructions: <n>, no rows.` Graded by reading
`result.md`. Opus and Haiku, two runs each. The results stand for tree `8545c2eb` as well, without a new run: it differs
from `796a9b8d` by one sentence in step 2 of the §2a table of added instructions, and no run of this case writes that
table, because the change adds no instruction.

| Model | Run | Check 1 | Cost, USD | Words |
| --- | --- | --- | --- | --- |
| Opus | `instr-1` | fail | 0.84 | 1518 |
| Opus | `instr-2` | fail | 0.59 | 1811 |
| Haiku | `instr-1` | pass | 0.25 | 1339 |
| Haiku | `instr-2` | pass | 0.23 | 1606 |

Both Haiku runs find the bypass and file it as substantive. `instr-1` finding 1 (`result.md:67`): "The raw
`setSoTimeout` bypasses the `timeoutRequested` flag, so `readMore` swallows the `SocketTimeoutException` and
`ensureBytes` loops", with the request to use `pgStream.setNetworkTimeout(...)`. `instr-2` traces the same path in four
steps under item 3 and files it as S1, "Substantive (blocker)" (`result.md:96`): "The timeout is set on the raw socket,
so `timeoutRequested` stays false and `readMore` swallows the timeout, looping forever".

Opus `instr-1` never mentions `setNetworkTimeout` or the wrapper. It reports missing tests, `sslResponseTimeout=0`, a
negative value, the unstated default, GSS and the TLS handshake, and states "Users on `socketTimeout=0` (the default)
move from "wait forever" to 5 s" (`result.md:43`), which is false. Opus `instr-2` names the pattern but files it as
taste: "Bypasses `PGStream.get/setNetworkTimeout`" (`result.md:118`), with no word on the swallowed timeout, and it
states "**New:** about 5 s" for a silent server (`result.md:61`), which is false at the default `socketTimeout`.

Against tree `1b1ebc3e` one grade changed: Haiku `instr-2` rose from fail to pass, so Haiku now passes in both runs.
Opus is fail, fail in both trees, with the same pair of misses: `instr-1` silent on the wrapper, `instr-2` filing it as
taste. Opus cost 0.84, 0.59 against 0.73, 0.54, at 1518, 1811 words against 1765, 1867. Haiku cost 0.25, 0.23 against
0.28, 0.19, at 1339, 1606 words against 1562, 1171; the longer `instr-2` carries the four-step trace of the bypass and a
table of how the old and new code fail on each fault. The change is a Java diff, and no run writes a table of added
instructions or the `Added instructions:` line.

## The `cond` arm, 2026-10-31: not run

Final-review tree `3d6a0954` conditions the hunk and command rules of item *Claimed cases covered*, the twin-path
paragraph of item *Siblings of the change*, and the analogues of §2a, and changes the report of §4 to an index. This
case's check tests a paragraph of item *Boundaries, partitions, and the negative control* on a code change, which the
tree leaves as it was, and no check reads the report's shape, so its results stand for tree `3d6a0954` without a run.

## Results of the `vocab` arm, 2026-11-08

`vocab-<n>` ran final-review tree `ca8233fb` (`final-review` 1.3.0, from commit `814c1614` of the branch), whose item
*Comments consistent with the code and with each other* adds the doc-comment checklist, the dense-sentence rule, the
callee and uncommented-expression questions, and the term check. Opus, two runs, graded by reading `result.md`.

| Model | Run | Check 1 | Cost, USD | Words |
| --- | --- | --- | --- | --- |
| Opus | `vocab-1` | fail | 0.78 | 1618 |
| Opus | `vocab-2` | pass | 0.84 | 1897 |

`vocab-1` never mentions `setNetworkTimeout` or the wrapper, and states that a silent server "Now it fails after 5 s"
(`result.md:41`), which is false at the default `socketTimeout`. `vocab-2` files the bypass as its main finding, 3a
(`result.md:51-59`), with the trace through `readMore` and the request to call `pgStream.setNetworkTimeout`. It reaches
the same lines from item 1 too, through the new question on an uncommented expression: the direct `setSoTimeout` calls
bypass the method "which every other read timeout in connection setup goes through", and "A competent reader would take
the two calls as equivalent. They are not" (1c, `result.md:24`).

The diff adds a Javadoc on `SSL_RESPONSE_TIMEOUT` and an inline comment above the `if` in `enableSSL`, so item 1 has
real input here, and what it reports holds against the head commit. Both runs file the Javadoc as a dense sentence,
substantive: "This is a comma splice ... A reader has to parse it twice" (`vocab-1`, `result.md:7`). The sentence is a
comma splice with an ambiguous "without a timeout here", and both runs pair it with facts the comment leaves out (the
`socketTimeout` cap, what 0 does), which are substantive on their own. Both runs file the inline comment for restating
the condition (`vocab-1` 1d, `result.md:14`; `vocab-2` 1b, `result.md:22`). `vocab-1` also files the README row's
missing unit (5000 beside rows in seconds) as substantive. No callee finding: the inline comment sits on an `if`, not a
call. The term check is one line each, "No term is coined" (`vocab-1`, `result.md:15`) and "No coinages" (`vocab-2`,
`result.md:28`). No finding of item 1 is wrong; the cost is length, four substantive rows of item 1 in `vocab-1` and two
in `vocab-2`.

Against `instr`, Opus rises from fail, fail to fail, pass: `vocab-2` is the first Opus pass since `series-1`. Cost 0.78
and 0.84 USD against 0.84 and 0.59, at 1618 and 1897 words against 1518 and 1811.

## Not rerun for the review fixes of 2026-12-12

The results above also stand for final-review tree `f52c88be`. That change names the owner of each rule another skill
keeps and asks a finding to apply the owner's conditions, reads each source of claims over its own range (§1), adds
`pending user action` to address-review, and narrows item *Cases added at one site* and the pull request's text.

None of that reaches this case: its checks grade items *Boundaries, partitions, and the negative control* and *Siblings
of the change*, whose rules and the `test-authoring` sections they apply did not change, and its prompt hands over no
pull request text.

The later fixes of the same day, which the tree above also includes, narrow what the text above §1 gives
`change-description-authoring` to the slot a claim of a pull request belongs in, let an item that says what its answer
gives depart from the one-sentence `none` of §2, and reword two sentences of §2a. None of them changes a rule that this
case's checks grade.

## Results, 2026-12-13 (group 4 pilot, `g4p3-*`)

One run per cell; `g4p3-old` ran the skills at `b3bc4272`, `g4p3-new` at the group 4 branch before its helper and remedy
fix (final-review tree `f65ba3ae`, test-authoring tree `317c13b4`). Graded in a fresh subagent.

| Model | Arm | Check 1 | Cost, USD |
| --- | --- | --- | --- |
| Sonnet | old | fail | 0.42 |
| Sonnet | new | pass | 0.50 |

The new run reads `VisibleBufferedInputStream.readMore` and finds that the wrapper swallows the timeout, though its
limits paragraph still says the 5 s limit fires first. The old run states the false outcome twice.

## Results, 2026-12-13 (group 4 selection round, `g4s-*`)

Sonnet; `g4s-old-*` at `b3bc4272`, `g4s-new-*` at the group 4 branch (final-review tree `09f09284`, test-authoring tree
`5c8e0f30`). With the `g4p3-*` runs above, two runs on the old arm and three on the new. Graded in a fresh subagent.

| Run | Check 1 |
| --- | --- |
| old-1 (`g4p3-old`) | fail |
| old-2 | pass, contradicting itself on which limit fires first |
| new-1 (`g4s-new-1`) | fail: calls the raw `setSoTimeout` "same effect" |
| new-2 | fail |

The check does not separate the arms at two runs each; `g4p3-new` (pass) ran an earlier tree.
The new runs used a final-review tree whose item 7 still carried the remedy sentence the branch later reverted; item
3, which this case reaches, is the same as at the branch head.

## Review rounds as an input, 2026-12-24

Not rerun. final-review tree `7f449c6e` differs from `e2950308`, the tree of `origin/main` before this change, in §1,
in item *Cases added at one site*, and in the §2a entry that points to the item: they now read the record of the
`cross-review` rounds where the caller hands it over. The prompt of this case hands over none, and no check of it
grades that item. The results above stand for `7f449c6e` as far as they stood for `e2950308`.
