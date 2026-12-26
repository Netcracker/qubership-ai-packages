# Review: fix: cap FINEST Bind/Parse log message length to avoid OOM

Result: REQUEST_CHANGES (5 major, 22 minor, 3 nit)
Revision: `874745258455be18708d91a24cc98a0ae5ae85a3...925a438557e6fc64cb330ff814b397e1dd303161`
Held until the code is settled: 1 finding (in the ledger)

## Main problems

1. **No single step decides what a limited Bind line keeps** (major): `BindLog.format` and its helpers each decide what fits and where to cut. None reserves room for what follows a value or marks omissions consistently. Findings F31, F1, F3, F6, F7, F33.
2. **The string prefix helper is an unfinished hand-written escaper** (minor): it doesn't build on `Utils.escapeLiteral` and keeps leftovers from drafts. Findings F11, F12, F13, F14.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:90`: a String that fits the limit is logged as cut (`...`, closing quote missing) once it is longer than about half the remaining room.
- **F3 major** `pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:139`: the dangling-prefix test never reaches its case, and the code still logs a dangling `,$2=<` at other limits.
- **F4 major** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:99`: no test fails if an oversized value is fully materialized before truncation, which would undo the OOM fix.
- **F5 major** `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:1831`: Parse truncation and the wiring of `maxLogMessageLength` into the driver have no test.
- **F31 major** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:42`: each branch decides separately what to keep, so lines lose types, parameters or markers, or mark whole values as cut.
- **F6 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:128`: a Bind line one character over the limit loses its `)` and gets no truncation marker.
- **F7 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:99`: a value cut to fit takes all the remaining room, so its type and every later parameter disappear.
- **F8 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:2296`: with `preferQueryMode=simple`, the FINEST `SimpleQuery` line still holds every bind value in full.
- **F9 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:270`: a negative `maxLogMessageLength` silently becomes 0, which removes the limit.
- **F10 minor, medium confidence** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:474`: the name `maxLogMessageLength` suggests a limit on every driver log message, but it covers only Bind and Parse.
- **F11 minor** `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:107`: `appendQuotedStringPrefix` re-implements literal escaping and already treats a zero byte differently from `Utils.escapeLiteral`.
- **F12 minor** `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:89`: the Javadoc says the prefix never ends inside a doubled quote, but it can in a run of quotes.
- **F13 minor** `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:136`: an empty `if` block, unfinished reasoning in comments and checks that can never hold remain.
- **F14 minor** `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:95`: the `type` parameter is documented as used for `::cast`, but the method never reads it.
- **F15 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:501`: `estimateLogSize` promises a lower bound but returns more than that for binary-format and stream parameters.
- **F16 minor** `docs/content/documentation/use.md:530`: the page says an over-limit trace ends with `...(truncated)`, but a line with an oversized bytea shown as `<N bytes>` has no such suffix.
- **F17 minor** `README.md:114`, outside the diff: the connection property table has no `maxLogMessageLength` row.
- **F18 minor** (`CHANGELOG.md`): no entry says that FINEST Bind and Parse lines are now truncated at 16384 characters by default.
- **F19 minor** `docs/content/documentation/logging.md:29`: the new docs, comments and test names say `cap`, which `AGENTS.md` replaces with `limit`.
- **F20 minor** `pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:178`: nothing tests that `maxLogMessageLength=0` is unlimited.
- **F21 minor** `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:110`: quoting, escaping, surrogate handling and casts of a truncated prefix are untested.
- **F22 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:75`: bytea branches other than an oversized stream are untested.
- **F23 minor** `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:71`: the boundary cases of `appendBounded` are untested.
- **F24 minor** `pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:166`: some truncation assertions accept wrong output.
- **F25 minor** `pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:8`: `:postgresql:autostyleCheck` fails on an unused import here and on import order in `QueryExecutorImpl`.
- **F32 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:520`: `estimateLogSize` overflows `int` for bytea of about 1 GiB or more; near 2 GiB a `ByteStreamWriter` is rendered in full.
- **F33 minor** `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:46`: a truncated line can end in half of a surrogate pair.
- **F27 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:78`: an oversized bytea logs as `$1=<<100 bytes>>`, which looks like a typo.
- **F28 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:3417`: the field comment says it limits FINEST protocol dump lines, but only Parse and Bind use it.
- **F30 nit** `pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:49`: most boolean assertions print only true/false, and independent checks in one method hide each other.

## Older than this change

- **F2 major, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:82`: a FINEST Bind dump drains a direct-`ByteBuffer` `ByteStreamWriter`, so the driver can then send zeros in place of the bytea value. Follow-up issue: not filed.

F2 is worth tracking even though this change didn't cause it: the emptied buffer was confirmed by a run, while the zeros reaching the server is inferred from the send code. This is a local review, so there is no tracker to file it in.

## Limits of this review

- There is no PostgreSQL server, so nothing was checked against a live connection. Most database tests failed for that reason, and the changed `sendParse` and `sendBind` paths were only read.
- The text of issue #995 and of the earlier review on #4332 wasn't available, so the change wasn't checked against what they ask for.

Nothing was published, and the checkout is unchanged. The review's worktrees have been removed. The files are:

- `/var/tmp/eval-247/tmp/tmp.Efp48ckOuP/cache/adversarial-code-review/local-repo-925a4385/round-1-925a4385/review.json`
- `/var/tmp/eval-247/tmp/tmp.Efp48ckOuP/cache/adversarial-code-review/local-repo-925a4385/round-1-925a4385/ledger.md` (evidence, proposed fixes and acceptance checks for each finding)
