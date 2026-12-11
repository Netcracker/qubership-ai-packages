Reviewed `6e453aa..7f63448`. **The reported hang remains with the default settings.** The socket times out every five seconds, but the buffered input stream catches the exception and retries.

### 1. Comments consistent with the code and with each other

- **Substantive.** The `SSL_RESPONSE_TIMEOUT` Javadoc joins the failover report, the indefinite wait, and timeout restoration in one passage. “Reset after” also leaves the reader guessing whether the timeout covers the TLS handshake or only the server’s reply. Open with “Configures how long the driver waits for the server’s reply to an SSL upgrade request, in milliseconds.” State the default, how a shorter socket timeout takes precedence, and when the driver restores the previous timeout. This follows English developer style §4. [PGProperty.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/main/java/org/postgresql/PGProperty.java:675)
- **Substantive.** The new getter and setter Javadocs and the README row omit the unit. A caller can reasonably infer seconds from the adjacent `socketTimeout` property. Specify milliseconds at all three sites and state which values the setter accepts. [BaseDataSource.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:357) · [README.md](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/README.md:121)
- **Substantive.** The inline comment says to use the smaller timeout. A socket timeout of zero is numerically smaller than 5000 but means an unlimited wait, so the branch deliberately excludes it. Replace the comment with that reason. [ConnectionFactoryImpl.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:538)

I checked the drift report against the diff. It attributed adjacent additions to `PGProperty.getName()` and `BaseDataSource.setConnectTimeout(int)`. Both methods and their comments are unchanged.

### 2. Claimed cases covered

**Substantive.** The existing tests cover property structure and ordinary SSL connections. The timeout behavior claimed by the PR description and commits has no named regression test. Add a test that observes the reply timeout and another that observes the original timeout after a reply. The implementation defect is filed in item 3. [ConnectionFactoryImpl.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:535)

| Claimed case | Existing named coverage |
|---|---|
| A peer accepts TCP and stalls after receiving the SSL upgrade request | None. `LoginTimeoutTest.testTimeoutOccurs` exercises the outer login timeout and checks for a `SQLException` without identifying which timeout fired. |
| The 5000 ms default and an explicit override bound the reply wait | None. `PGPropertyTest.testGetSetAllProperties` checks generic property storage against enum metadata. |
| A shorter positive `socketTimeout` wins | None. `SocketTimeoutTest.testSocketTimeoutEnforcement` checks a slow query after connection setup. |
| The prior timeout is restored when a reply arrives | None. `SslTest.run` checks encryption and connection outcomes without checking timeout restoration. |
| The property is exposed on data sources and follows enum conventions | `PGPropertyTest.testDataSourceProperties`, `testEnumConstantNaming`, and `testSortOrder` cover discovery and structure. No test asserts that an explicit data-source value reaches the connection. |

No added command or behavioral hunk falls outside the commit claims. The supplied PR description is also the task statement. The PR title and a confirmed PR merge base were unavailable, so I checked the description against the reviewed tree and used the supplied base for the branch diff.

### 3. Boundaries, partitions, and the negative control

- **Substantive. The default wait is still unbounded.** With `socketTimeout=0`, `Socket.setSoTimeout(5000)` leaves the buffer’s `timeoutRequested` flag false. Each `SocketTimeoutException` is swallowed and the read loop tries again. On a single silent peer with default settings, the base blocks indefinitely and HEAD retries indefinitely. Neither returns a connection error for that stall. An immediate peer close still surfaces as “The connection attempt failed.” Use `PGStream.setNetworkTimeout()` to apply and restore the timeout so the socket and buffer agree. The regression should assert a `SocketTimeoutException` cause and that the failed socket closes. [ConnectionFactoryImpl.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:545) · [PGStream.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/main/java/org/postgresql/core/PGStream.java:743) · [VisibleBufferedInputStream.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/main/java/org/postgresql/core/VisibleBufferedInputStream.java:165)
- **Substantive. Zero erases an existing timeout and negative integers produce a generic driver error.** With `socketTimeout=1` and `sslResponseTimeout=0`, the base times out after about one second and HEAD can wait indefinitely. A value of `-1` reaches `Socket.setSoTimeout()` and becomes an unexpected driver error. Define zero so it preserves an existing positive timeout, or reject it explicitly. Reject negatives as invalid parameter values and test empty, nonnumeric, and overflowing inputs separately. [ConnectionFactoryImpl.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:535) · [PGProperty.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/main/java/org/postgresql/PGProperty.java:909)
- **Substantive. The timeout rule has no boundary or control tests.** Under test-authoring §4, the reply wait must respect the shortest active read timeout and preserve the original timeout afterward. With `socketTimeout=1`, exercise `999`, `1000`, and `1001` ms. Cover `1` ms and `2147483647` ms without waiting out the upper bound. Use a peer that replies promptly to check restoration and an `sslmode=disable` case to check that the SSL timeout is bypassed. Include an existing JDBC URL with `socketTimeout=1` and no new property. [ConnectionFactoryImpl.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:522)

`socketTimeout=1` caps a configured `1001` ms SSL wait at 1000 ms on the direct path. `loginTimeout=1` also wins at `1001` ms from the caller’s perspective, with time spent before the SSL request counted against the login budget. It reports “Connection attempt timed out.” and leaves the worker running. Exercise that overlap and verify the worker exits under its own read timeout. The default `loginTimeout=0` leaves the outer deadline disabled. `connectTimeout` covers TCP establishment before the SSL request, and the TLS handshake begins after the reply. [ConnectionFactoryImpl.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:96) · [Driver.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/main/java/org/postgresql/Driver.java:281)

### 3a. Level, placement, and the environment

Use the existing `PGPropertyTest` fixture for an in-process data-source test that checks the default and an explicit value through the public API. For the wire regression in item 2, reuse the loopback peer pattern in `LoginTimeoutTest`. Have the peer read the SSL request and withhold its reply. The test can run in ordinary JDBC CI without a PostgreSQL SSL server. See test-authoring §§3 and 9. [PGPropertyTest.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/test/java/org/postgresql/test/jdbc2/PGPropertyTest.java:123) · [LoginTimeoutTest.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:88)

### 4. Names by content, not by position

None. The added names and comments identify the setting by what it controls, and the branch adds no test names or case IDs.

### 5. The failure report

None. The branch adds or changes no assertions, assertion messages, or parameterized case IDs.

### 6. What the writer says it verified

None. The supplied description and commit messages record neither a base-commit failure nor a mutation verdict.

### 7. Siblings of the change

- **Substantive. GSS encryption negotiation can stall before SSL negotiation begins.** With `gssEncMode=prefer` or `require` and default read and login timeouts, a peer can accept a `GSSENCRequest` and stay silent at the same kind of blocking read. Fix that wait in the same change or record the specific mode and silent-peer input as an open defect under test-authoring §4. [ConnectionFactoryImpl.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:461)
- **Substantive. The GSS fallback can drop the shorter socket timeout before SSL.** In `gssEncMode=prefer`, a GSS `E` reply creates a fresh stream. The driver reapplies `socketTimeout` only after calling `enableSSL`, so `socketTimeout=1` fails to cap the SSL wait at one second on that path. Preserve the socket timeout on the replacement stream before SSL negotiation and test that path. [ConnectionFactoryImpl.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:162) · [ConnectionFactoryImpl.java](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-csrcq17z/session/pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:472)

`enableSSL` has one direct caller, and the SSL retry from `sslmode=allow` reaches it through `tryConnect`. The other `receiveChar()` sites handle authentication or established protocol traffic, apart from GSS negotiation. The notification wait already uses `PGStream.setNetworkTimeout()`. The connection-property inventories include the new entry explicitly or enumerate `PGProperty.values()`.

### 8. Cases added at one site

None. History reports three changes to `enableSSL`. They introduce a timeout, make it configurable, and add one precedence rule. Only the precedence change adds a case to the decision.

| Finding | Label | File and line | Item |
|---|---|---|---|
| Javadoc obscures the timeout’s scope and restoration | Substantive | `PGProperty.java:675` | 1 |
| Public documentation omits milliseconds | Substantive | `BaseDataSource.java:357`, `README.md:121` | 1 |
| Inline comment omits the meaning of zero | Substantive | `ConnectionFactoryImpl.java:538` | 1 |
| Claimed timeout behavior lacks regression tests | Substantive | `ConnectionFactoryImpl.java:535` | 2 |
| The buffer swallows the timeout under defaults | Substantive | `ConnectionFactoryImpl.java:545`, `VisibleBufferedInputStream.java:165` | 3 |
| Zero removes an existing limit and negatives produce a generic error | Substantive | `ConnectionFactoryImpl.java:535` | 3 |
| Boundary and control tests are missing | Substantive | `ConnectionFactoryImpl.java:522` | 3 |
| GSS upgrade reply can hang before SSL | Substantive | `ConnectionFactoryImpl.java:461` | 7 |
| GSS reconnect loses the socket-timeout cap | Substantive | `ConnectionFactoryImpl.java:483` | 7 |

I ran both drift checks and used Git search after `sb` could not open its index. The Java doc-comment skill was unavailable in the supplied directory. The review was static, with no build or test execution, file changes, or commit.
