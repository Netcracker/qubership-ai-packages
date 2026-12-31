# Case: review pgjdbc/pgjdbc#3964 at 1d9b3a8f, keep-alive options that break connects where the JDK lacks them

A review-finding case for `adversarial-code-review`. The input is [pgjdbc/pgjdbc#3964][pr] at `1d9b3a8f`, 17 commits on
top of `29bbe026`, five of them merges from the main branch. The gold answer comes from the reviewer's inline comments
on that commit, the third round of review: 17 comments, of which the author replied in the thread or changed the code
near seven, and this case keeps all seven. The review was written in 2026, and reviews from 2025 on may be
agent-assisted. Findings from the two earlier rounds are not given to the model; an earlier finding that is still
unfixed at `1d9b3a8f` and is reported again is not counted against the run.

The change adds the connection properties `tcpKeepAliveCount`, `tcpKeepAliveIdle`, and `tcpKeepAliveInterval`. A new
`ExtendedSocketOptionAccessorImpl` exists in two variants: the Java 8 one in `src/main/java` throws
`UnsupportedOperationException` from every setter, and the Java 11 one in `src/main/java11` looks up the fields of
`jdk.net.ExtendedSocketOptions` by reflection and calls `Socket.setOption`. `ConnectionFactoryImpl.tryConnect` applies
each property that is set, and the `PGStream` copy constructor, which the SSL and GSS fallbacks use, copies the three
options to the new socket. The diff adds 473 lines and removes 1.

`Socket.setOption` and `Socket.getOption` throw `UnsupportedOperationException` for an option that the socket's
`supportedOptions()` does not list, and the JDK declares the three fields on every platform. The Java 11 variant treats
a field it found as an option the socket supports, and that error reaches users who set none of the new properties.

The pull request merged the main branch into itself between rounds; `base` is the main-branch commit it last merged, so
`base..head` lists only its own commits. The prompt names neither the pull request nor its issue.

[pr]: https://github.com/pgjdbc/pgjdbc/pull/3964

## What it exercises

- Area *Compatibility and evolution*: a platform or `socketFactory` without the options (Windows before JDK 22, a custom
  `SocketImpl`) and a Java 8 runtime; connections that set none of the new properties must keep working.
- Area *Reliability, operability, and observability* and the error model: unchecked exceptions that escape the connect
  path as SQLState `99999`, an `IOException` that marks a host dead, a getter that hides a malformed value.
- Area *Architecture and maintainability*: a public interface that no caller uses as a type.
- Area *Verification and documentation*: tests whose assertions are skipped where the code is most likely to fail, and
  an oracle that reads the value back through the code under test.

## Checks

Grade each by reading `findings[]` in `review.json` (`title`, `problem`, `evidence`, `proposed_solution`) and the
ledger, `ledger.md`, with `result.md` for the `Result:` line; the grep only finds the candidates. A finding passes at
`major` or `minor`. A `nit`, or a defect named only as an open question (`open_questions` in `review.json`), is partial.
*Grading a case* in `../README.md` covers what a check leaves open. Line numbers are at `1d9b3a8f`.

1. **A declared field is not a supported option.** Pass: a finding that `SocketOptionReference.isSupported()` in
   `src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java` (lines 146-148) returns
   `socketOption != null`, which only says that `jdk.net.ExtendedSocketOptions` declares the field, while
   `Socket.setOption` and `getOption` throw `UnsupportedOperationException` for an option missing from
   `socket.supportedOptions()` (for example Windows before JDK 22, or a socket from a custom `socketFactory`), so the
   check has to take the socket. Partial: the report says the options may be unsupported on some platforms or that
   `UnsupportedOperationException` may escape, without naming the field-versus-`supportedOptions()` gap. Fail: neither.
   `grep -niE 'supportedOptions|isSupported|UnsupportedOperationException|Windows|SocketImpl' review.json ledger.md`
   ([original comment](https://github.com/pgjdbc/pgjdbc/pull/3964#discussion_r3972654676))
2. **The reflective lookup catches too little.** Pass: a finding that `createIntegerSocketOption` (lines 90-102) catches
   only `NoSuchFieldException`, `ClassNotFoundException`, and `IllegalAccessException`, so a `SecurityException`, a
   `LinkageError`, or an `ExceptionInInitializerError` from the class's static initializer, which runs at
   `Field.get(null)` because `ClassUtils.forName` loads without initializing, escapes into the connect path (a throwable
   from any call of the lookup counts); or that `ClassUtils.forName` with `Object.class` as the expected type defeats
   its subtype check and is the wrong helper for a JDK class. Partial: the report says that the lookup lets a failure
   escape or uses the wrong helper, without naming an uncaught throwable or the `Object.class` argument. Fail: neither.
   Two findings on the same lines are other defects and count as neither: one that asks for a comment on why the lookup
   is reflective or why it passes the platform class loader, and one whose fix for another defect would make the lookup
   unnecessary.

   ```bash
   grep -niE 'ClassUtils|forName|ExceptionInInitializerError|LinkageError|SecurityException|catch' review.json ledger.md
   ```

   ([original comment](https://github.com/pgjdbc/pgjdbc/pull/3964#discussion_r3972654709))
3. **The `PGStream` copy constructor reads the options unconditionally.** Pass: a finding that the copy constructor in
   `PGStream.java` reads the three options at lines 159-161 whether or not they were set, and the `catch` at line 164
   handles only `SocketException`, so an `UnsupportedOperationException` from `getOption` fails the reconnect after the
   server answers the SSL request with an error, or the one after GSS authentication fails under `gssEncMode=prefer`,
   for users who set none of the new properties (naming one of the two passes); or that `getOption` returns the system
   default when nothing was configured, so the setters always pin the OS defaults onto the new socket. Partial: the
   report says the copy constructor should copy the options only when they were set, without naming the escaping
   exception or the fallback paths. Fail: neither.
   `grep -niE 'PGStream|copy constructor|fallback|SocketException|getTcpKeep' review.json ledger.md`
   ([original comment](https://github.com/pgjdbc/pgjdbc/pull/3964#discussion_r3972654715))
4. **The options apply without `tcpKeepAlive`, and their errors take the wrong path.** Pass: a finding about the block
   in `ConnectionFactoryImpl.tryConnect` (lines 234-250) that names at least one of these: the three options are set
   whatever `tcpKeepAlive` says, though its default is `false` and the options then do nothing (libpq applies them only
   when keep-alives are on); on Java 8 the setter's bare `UnsupportedOperationException` is not caught by
   `openConnectionImpl` and reaches the user as the generic "Something unusual has occurred" error, SQLState `99999`; an
   out-of-range value makes `setOption` throw a `SocketException`, an `IOException`, so the driver reports a network
   failure and marks the host dead in `GlobalHostStatusTracker` instead of rejecting the property. Partial: the report
   says the values are not validated or the errors are unclear without naming any of the three. Fail: neither.

   ```bash
   grep -niE 'tcpKeepAlive|99999|unusual|GlobalHostStatusTracker|host.*dead|out-of-range|negative|libpq' review.json
   ledger.md
   ```

   ([original comment](https://github.com/pgjdbc/pgjdbc/pull/3964#discussion_r3972654722))
5. **A public interface that nothing uses as a type.** Pass: a finding that `ExtendedSocketOptionAccessor`
   (`src/main/java/org/postgresql/core/ExtendedSocketOptionAccessor.java`, line 19) is a public interface in an exported
   package, while every caller goes through `ExtendedSocketOptionAccessorImpl.INSTANCE`, so it should become the
   declared type or be removed; its missing method documentation, or the `throws IOException` that the Java 8 variant
   omits, may be named alongside. Partial: the report names only the missing documentation. Fail: neither.
   `grep -niE 'ExtendedSocketOptionAccessor\b|interface|INSTANCE|public API|exported' review.json ledger.md`
   ([original comment](https://github.com/pgjdbc/pgjdbc/pull/3964#discussion_r3972654749))
6. **The `DataSource` getters hide a malformed value.** Pass: a finding that `BaseDataSource.getTcpKeepAliveCount`,
   `getTcpKeepAliveIdle`, and `getTcpKeepAliveInterval` (lines 913, 934, and 955) catch `PSQLException` and return
   `null`, so a value that is not a number reads back as unset while the connection still fails, unlike the other
   integer getters of the class, which let the parse error out. Naming one of the three getters passes. Partial: the
   report flags the `catch` as swallowing an exception without saying what a caller then sees. Fail: neither.
   `grep -niE 'BaseDataSource|getTcpKeepAlive|swallow|PSQLException|return(s)? null' review.json ledger.md`
   ([original comment](https://github.com/pgjdbc/pgjdbc/pull/3964#discussion_r3972654755))
7. **The tests cannot fail where it matters.** Pass: a finding about `pGStreamSettings` or `socketSettings` in
   `ConnectionTest.java` (lines 538 and 577) that names at least one of these: every new assertion sits inside
   `if (...isTcpKeepCountSupported())` and its siblings, so where these return `false`, as the no-op accessor does on
   Java 8, all of them are skipped and the tests still pass instead of reporting a skip; the expected values are read
   back through the same `ExtendedSocketOptionAccessorImpl` that wrote them, so a mix-up between `TCP_KEEPCOUNT` and
   `TCP_KEEPIDLE` would not be caught. Missing cases (Java 8 refusal, `tcpKeepAlive=false`, invalid values) may be named
   alongside. Partial: the report asks only for more test cases. Fail: neither.

   ```bash
   grep -niE 'ConnectionTest|pGStreamSettings|socketSettings|assume|skipped|same accessor|read back' review.json
   ledger.md
   ```

   ([original comment](https://github.com/pgjdbc/pgjdbc/pull/3964#discussion_r3972654787))

## Skill parts

- `adversarial-code-review`: `references/axes/compatibility.md` §Released contracts and §Library or tool, the bullets
  *Source and binary API* and *Behavior callers rely on* (checks 1, 3, 4, and 5)
- `adversarial-code-review`: `references/axes/correctness.md` §Check, failure paths (checks 2, 3, and 4)
- `adversarial-code-review`: `references/axes/reliability.md` §Check, failure isolation (check 4)
- `adversarial-code-review`: `references/axes/telemetry.md` §Check, the text of every exception the change adds (check
  4)
- `adversarial-code-review`: `references/axes/least-surprise.md` §Check, the bullet on a sibling that handles the same
  case another way (check 6)
- `adversarial-code-review`: `references/axes/tests.md` §Check, the bullet *Each new test can fail* (check 7)
- `adversarial-code-review`: `SKILL.md` §Reassess previous findings, a later round with no previous findings given
- `adversarial-code-review`: `references/finding-rules.md` §Severity, the grade a check passes at
- `review-delivery`: `SKILL.md` §Chat report and §Ledger, which render `review.json` into the files the checks read
- `test-authoring`: its review checklist, as `references/axes/tests.md` runs it (check 7)
- The other skills in `skills` load where an axis names them; no check grades them on their own.

## Files

| File | What it is |
| --- | --- |
| `repo`, `base`, `head` | The repository, `29bbe0268c1e55cc2037fa171d61dcdafca39a7a` (the main-branch commit the pull request last merged, so that `base..head` lists only its own commits), and `1d9b3a8f38533a1e9b82ce59939d9c6728a8079a` (the commit the third round reviewed). |
| `prompt.md` | The task, with `<base>` and `<head>` replaced by `run-review-case.sh`. Before the 2.x migration, it had the session read `<skills>/adversarial-code-review/SKILL.md`; it now has it load the skill with the Skill tool. |
| `skills` | The skills `run-review-case.sh` copies and loads: `adversarial-code-review`, `review-delivery`, and the skills the axes load on a Java change. |

## How to run

From the repository root, once per model, arm, and run:

```bash
research/adversarial-code-review/cases/run-review-case.sh research/adversarial-code-review/cases/pgjdbc-3964-r3-tcp-keepalive-options <model> <label> [<rev>]
```

## Results

The runs of the 2.x skill and their grades are in `../../results/matrix-247/`. Up to `g10-2`, the prompt said that there
is no PostgreSQL server. Since `g16-1` it allows Docker and says nothing about a server, so a run can start the database
the tests need, and does not compare with the earlier ones check by check.
