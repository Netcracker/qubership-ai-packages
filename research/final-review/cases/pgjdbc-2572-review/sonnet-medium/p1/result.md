# Final review: `6e453aae..HEAD` (SSL response timeout)

**Inputs.** I had the diff, the task statement (the PR description), and six commit subjects. No pull request title or merge base was handed over, so the title is not read and nothing is read "the other way" through the PR text. There is no previous report. I loaded `test-authoring` and `english-developer-style`. The doc-comment skill (`javadoc-authoring`) is not among the three skills I was given, so Item 1's doc-comment checklist is applied from `english-developer-style` §4–§5 only. The drift script ran, both plain and `--history`.

## Item 1: comments consistent with the code and with each other

Drift tags:
- `PGProperty @25` and `BaseDataSource.setConnectTimeout @353` are tagged `code-changed, comment-unchanged`. Both are insertion artifacts: no sentence of those comments changed meaning.
- `PGProperty.getName() @811` is tagged `comment-changed`. It is a parse artifact, because the diff has no hunk there.
- `enableSSL @522` is tagged `code-changed, no-comment`.

**Finding 1.1 (substantive): the `SSL_RESPONSE_TIMEOUT` doc comment, `PGProperty.java:675-678`.**
- The sentence "there are reports of the server not responding due to a failover without a timeout here, the client can wait forever" needs two parses. It is two clauses spliced with a comma, and "without a timeout here" is ambiguous. It is a bug-report narrative, not what the member does (`english-developer-style` §4, "Unpack an over-compressed sentence", and the "bug report is provenance" paragraph).
- The task statement says the cause is a host changing underneath the connection. The comment says "failover", which the code does not know about.
- The first sentence does not say what the property does, so it fails the stand-alone test.
- It omits three facts a reader would act on: the unit (ms), the default (5000), and that the effective timeout is the smaller of this value and a positive `socketTimeout`.
- It has a stray `<p>…</p>` with an unclosed meaning ("reset after </p>").
- Request: replace it with something like "Milliseconds to wait for the server's reply to the SSL request. If `socketTimeout` is positive and smaller, `socketTimeout` is used instead. The previous read timeout is restored after the reply."

**Finding 1.2 (substantive): README row contradicts the sibling units, `README.md:121`.**
- The README says "Socket timeout waiting for a response…" with no unit, while the row above it (`socketTimeout`) is in seconds.
- `connect.md:330` and the `PGProperty` description say milliseconds. A reader of the README would set `sslResponseTimeout=5` and get 5 ms.
- The line also carries about 150 trailing spaces.
- `connect.md` says nothing about the default, the lesser-of rule, or `0`, and uses "we", which siblings do not.
- Request: state "milliseconds" in the README, give the same wording in all three places, and strip the trailing whitespace.

**Finding 1.3 (substantive): inline comment in `enableSSL`, `ConnectionFactoryImpl.java:538-541`.**
- It says "if the current timeout is less than sslTimeout then use the smaller timeout". The code also requires `currentTimeout > 0`, because 0 means no timeout. The comment omits the reason for that guard, which is the part a reader would misjudge.
- "We could do something tricky… this is pretty readable" is noise.
- No comment explains why the old value is restored after `receiveChar`. In particular, nothing says it is skipped on exception because the stream is then discarded.
- Request: one sentence on why 0 is excluded and one on the restore.

**Finding 1.4 (taste): `BaseDataSource.java:357-372`.**
- The Javadoc has an empty first line and `@return SSL ResponseTimeout`, which restates the name.
- `properties,sslResponseTimeout` is missing a space.
- Sibling accessors are similar, so this is a taste item.

Coined terms: none. `sslResponseTimeout` and "SSL upgrade" come from the property name and the task statement.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| The client no longer hangs when the server never answers the SSL request | **none** |
| The timeout is set before the request and restored after | **none** |
| Default is 5000 ms | **none** |
| `sslResponseTimeout` is configurable via URL, `Properties` and `DataSource` | **none** (`PGPropertyTest` loops over all properties, so it likely covers the generic accessor round-trip only) |
| The smaller of `socketTimeout` and `sslResponseTimeout` applies (commit 574b763) | **none** |
| Responses `S`, `N` and `E` still work | existing SSL tests, which need a server |

- **Finding 2.1 (substantive): the change adds no test.** Request: an in-process test (see Item 3a) for each row above.
- **Claims read the other way.** The accessors, README row and docs page follow from "configurable property", which is claimed by commit 27deb41 but not by the PR description. This is not a finding.
- No command lines are added.

## Item 3: boundaries, partitions, negative control

Rule: while waiting for the SSL reply, the read is bounded by the smallest enabled timeout. Axes: `sslResponseTimeout` (negative, 0, positive) × `socketTimeout` (0, smaller than ssl, equal, larger).

**Finding 3.1 (substantive): `sslResponseTimeout=0` disables the `socketTimeout` that was already in force.**
- `ConnectionFactoryImpl.java:535-545`, `currentTimeout` = 5000 and `sslTimeout` = 0. The condition `currentTimeout < sslTimeout` is false, so `setSoTimeout(0)` is called.
- The wait is then unbounded, and the user's `socketTimeout` is silently overridden for exactly the hang this change targets.
- Request: treat 0 as "disabled" and fall back to `currentTimeout`, with a test.

**Finding 3.2 (substantive): a negative value is not rejected.**
- `getInt` does not check the sign, so `sslResponseTimeout=-1` reaches `setSoTimeout(-1)`. That throws `IllegalArgumentException` instead of a `PSQLException` naming the property.
- Request: validate the value, with a test.

**Finding 3.3 (substantive): the suite has no negative control.**
- A test with the default and no timeout, and one where `socketTimeout` is smaller, would stay green on the base commit.
- Boundaries to test: `currentTimeout` below, equal to and above `sslTimeout`; both 0; the restore after a reply.

**Behavior change at the default (taste).**
- `sslmode` defaults to `prefer`, so every connection now has a 5-second cap on the SSL reply. A slow server that answered in over 5 s used to connect and now fails.
- The failure is a `SocketTimeoutException` ("Read timed out"), which does not mention SSL or the property. The PR accepts a temporary timeout, but the message would help.
- Other limits on the same work: `connectTimeout` covers only the connect, so it does not count. `loginTimeout` encloses the work, and a larger `sslResponseTimeout` is simply cut off by it, which is acceptable. `socketTimeout` is handled, apart from finding 3.1.

**Not a fresh-install question.** There is no persisted state.

## Item 3a: level, placement, environment

- The behavior is observable in one process. Open a `ServerSocket` that accepts and never replies, call `enableSSL` or `PgConnection` with `sslmode=require`, and assert a `PSQLException` caused by `SocketTimeoutException` within about `sslResponseTimeout`.
- A second case has the server reply `N`, and asserts that `getSoTimeout()` is restored.
- Finding 3.4 (substantive): the existing SSL tests (`SslTest`) need a real server, so they cannot establish this. The request is the in-process test, placed beside the connection tests.

## Item 4: names by position

None. I checked the added comments and names for ordinals and positional references.

## Item 5: failure report

None. The change has no tests or assertions to check.

## Item 6: what the writer says it verified

No red run on the base commit and no mutation verdict is stated anywhere in the change. Say so in the report to the writer.

## Item 7: siblings

- **`enableGSSEncrypted` (`ConnectionFactoryImpl.java:~455-520`).** It sends a GSS encryption request and blocks in `receiveChar()` with no timeout. The same server-never-answers hang applies, and `gssEncMode` defaults to `disable`/`prefer`. The change does not mention it. Finding 7.1 (substantive): fix it in the same change with the same helper, or name it as an open defect.
- **Set-member siblings.** I searched for `connectTimeout` and `socketTimeout` by name. The files that list properties are `PGProperty`, `BaseDataSource`, README and `connect.md`, and all four are updated. There is no other enumeration (the `.pot` and `PGPropertyTest` are generic).
- **Docs stating old behavior.** Nothing states "no SSL timeout", and no sentence counts the properties.

## Item 8: cases added at one site

`enableSSL` has 3 commits: 27ef266 (hard-coded timeout), 27deb41 (made configurable), 574b763 (use the lesser of the socket timeout and the SSL timeout).
- **Property:** the effective read timeout during SSL negotiation is the smallest enabled timeout, where 0 means disabled.
- **Input 1: ssl=0, socket>0.** The code sets 0, so the wait is unbounded and `socketTimeout` is lost.
- **Input 2: ssl<0.** `setSoTimeout` throws `IllegalArgumentException`.
- **Finding 8.1 (substantive).** Each commit added a case, and the next input nobody listed gets the wrong answer. This is the same defect as findings 3.1 and 3.2. Request: compute the effective timeout in one small function that owns the "0 means disabled" rule, covering commits 27ef266, 27deb41 and 574b763. Add each partition as a test, not one more `if`.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| `SSL_RESPONSE_TIMEOUT` Javadoc is a run-on bug narrative and omits unit, default and lesser-of rule | Substantive | `PGProperty.java:675` | 1 |
| README row has no unit (sibling is seconds), differs from other wording, and has trailing whitespace | Substantive | `README.md:121` | 1 |
| Inline comment omits why `currentTimeout > 0` matters; has noise; the restore is unexplained | Substantive | `ConnectionFactoryImpl.java:538` | 1 |
| `BaseDataSource` Javadoc restates the name; spacing | Taste | `BaseDataSource.java:357` | 1 |
| No test for any claimed case | Substantive | (whole change) | 2 |
| `sslResponseTimeout=0` overrides a positive `socketTimeout` with no timeout | Substantive | `ConnectionFactoryImpl.java:535-545` | 3 |
| Negative value reaches `setSoTimeout` and throws `IllegalArgumentException` | Substantive | `ConnectionFactoryImpl.java:535` | 3 |
| No negative control or boundary cases | Substantive | (whole change) | 3 |
| Existing SSL tests need a server; an in-process test is feasible and missing | Substantive | `SslTest.java` | 3a |
| No red-run or mutation evidence stated | Substantive | (whole change) | 6 |
| `enableGSSEncrypted` has the same unbounded wait | Substantive | `ConnectionFactoryImpl.java:~470` | 7 |
| Cases added to `enableSSL` over three commits; 0 and negative inputs fail | Substantive | `ConnectionFactoryImpl.java:535-545` | 8 |
| Default 5 s timeout error message does not mention SSL or the property | Taste | `ConnectionFactoryImpl.java:552` | 3 |

I did not check the `javadoc-authoring` checklist because that skill was not provided. I ran no tests, as instructed.
