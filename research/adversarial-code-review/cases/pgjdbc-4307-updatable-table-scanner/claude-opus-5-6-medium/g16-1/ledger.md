# Review ledger: fix: skip sub-query FROM when resolving the updatable table

/var/tmp/eval-247/tmp/tmp.IR1Msbitzd/repo · revision 88ea54facd0e7e800ce9761eb5767f4963349d54

Result: REQUEST_CHANGES (8 major, 8 minor, 1 nit)
Axes run: correctness (single, profile medium; not read: 0 lines, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 lines, shards/unread.md), change-description (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-1, profile medium), intent-scope (group-1, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 lines, shards/unread.md), security (group-2, profile medium; not read: 0 lines, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium; not read: 0 lines, shards/unread.md), simplicity (group-2, profile medium; not read: 0 lines, shards/unread.md), measurements (diff coverage 66/108 lines, 57/122 branches; 193 mutants: 74 killed, 40 survived, 79 not reached), family-sweep (FAM1 swept, root cause F18; FAM2 swept, root cause F19); skipped: problem-fit (a bug fix; no benefit claim or feature request), result-fidelity (no value reported as a result is computed), concurrency-lifecycle (no threads, shared state or resource ownership changed), reliability (no timeout, retry, limit or resumption changed), formats (no hand-written format changed), helm-charts (no Helm chart), comments (no comment changed, none stands above changed code, and no new member owes one), naive-reader (no doc comment or output text changed), agent-instructions (no instruction file or decision record changed); failed: none
Not checked: Probe queries ran on PostgreSQL 17 and one JDK, and the test suite on PostgreSQL 19; older servers and Java 8 were not run; The outcomes that the findings mark as inference were derived from the code and not run, because further probe queries were not permitted

## Class C1: The scan ends literals, dollar quotes, comments, and names where the server does not

Root cause: The change writes its own lexing rules in `PgResultSet` instead of following those the driver already has in `Parser`, and the copies differ from the server's rules. F18 carries the fix.

### F1 major: The scan ends a string literal at a backslash-escaped quote, so `E'it\'s'` makes a query non-updatable, and a `from` inside such a literal can choose the table that `updateRow()` writes to (correctness, compatibility, architecture, security)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2155-2170` · Confidence: high

- Problem: This holds for `E'...'` literals, and for plain ones when `standard_conforming_strings` is off. The first query worked before this change. In the second case, an application that embeds user text in the literal and escapes its quotes correctly lets that text choose the updated table, and even add a statement.
- Evidence:
  - fact: `skipQuoted` (PgResultSet.java:2155) treats only a doubled quote as an escape. The driver's own `Parser.parseSingleQuotes(query, offset, standardConformingStrings)` (Parser.java:431) also applies backslash escapes after an `E` prefix or when the flag is false.
  - fact: Run on PostgreSQL 17 with `PgResultSet` compiled from the base and from the head, table `updateable(id int primary key, name text, "from" int)`: `select E'it\'s' as q, id, name from updateable where id = 1`, and the same with a plain literal under `standard_conforming_strings=off`, update the row at the base and throw `ResultSet is not updateable. …` at the head.
  - fact: Run on PostgreSQL 17 at the head: with `E'\' from second2 x'` in the select list, `updateRow()` updates `second2` and leaves `updateable` unchanged. With the user text `' from secret/**/set/**/v=666;update/**/postgres.public.updateable x`, escaped as `\'`, it sets `secret.v` to 666. Both also happen with plain literals under `standard_conforming_strings=off`.
  - fact: The base writes to the wrong table for these inputs too, and also for ordinary literals. The change closes it for ordinary literals only, while the commit message says that parentheses inside string literals "are not counted".
  - fact: `updateRow()` builds `"UPDATE " + onlyTable + tableName + " SET  "` (PgResultSet.java:1589) from the raw token.
  - inference: By reading, `E'a''b\'c'` fails at the head as well, but only after `Statement.setEscapeProcessing(false)`: the literal ends at `\'`, and the last quote opens another one that runs to the end of the query. With escape processing on, which is the default, `Parser.parseSql` (Parser.java:1366) rejects this query with `Unterminated string literal …` before it is sent, at the base too. The same holds for `E'a'` continued on the next line by `'b\'c'`.
- Reproducer:

  ```java
  // st is TYPE_SCROLL_INSENSITIVE, CONCUR_UPDATABLE
  ResultSet rs = st.executeQuery(
      "select id, E'it\\'s' as q, name from updateable where id = 1");
  rs.next();
  rs.updateString("name", "updated");
  rs.updateRow();
  // before the change, and expected: the row is updated
  // current: PSQLException: ResultSet is not updateable. ...

  // second2(id int primary key, name text) also has a row with id 1
  rs = st.executeQuery(
      "select id, name, E'\\' from second2 x' from updateable where id = 1");
  rs.next();
  rs.updateString("name", "updated");
  rs.updateRow();
  // current:  second2 is updated, updateable is not
  // expected: updateable is updated, second2 is not
  ```

- Proposed solution: F18 carries the fix. If F18 is deferred, the change has to take out its scan of single-quoted literals, and the claim about them in the commit message, because the first query worked before.
- Retest: `updateRow()` changes `updateable`, and no other table, for `select id, E'it\'s' as q, name from updateable where id = 1` and for `select id, name, E'\' from second2 x' from updateable where id = 1`. Both also hold for plain literals (without `E`) on a connection with `standard_conforming_strings=off`. After `Statement.setEscapeProcessing(false)`, it also holds for `select id, E'a''b\'c' as q, name from updateable where id = 1` and for the same query with the literal `E'a'`, a line feed, and `'b\'c'`.

### F4 major: Tagged dollar quotes such as `$q$...$q$` are never recognized, so their body is scanned as SQL (correctness, tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2192` · Confidence: high

- Problem: A parenthesis or a quote in the body hides the real FROM, and a `from` in the body supplies the table name. Only the untagged `$$` form is handled.
- Evidence:
  - fact: The loop at PgResultSet.java:2192 also consumes the `$` that closes the tag, because `isIdentifierPart` accepts `$` (line 2250). The check `sql.charAt(j) == '$'` on line 2195 is therefore never true, and the method returns -1 for every tagged quote.
  - fact: `Parser.isDollarQuoteContChar` (Parser.java:993) excludes it: `return c != '$' && isIdentifierContChar(c);`
  - fact: The commit message says: "parentheses inside string literals, quoted identifiers, dollar-quoted strings and comments are not counted".
  - fact: `select id, name, $t$ ( $t$ as c from updateable where id = 1` passes at the base and fails at the head with "ResultSet is not updateable." With `$t$ from second $t$` it fails at both, at the head with "No eligible primary or unique key found for table second." Run: the query added to `UpdateableResultTest` with the body of `testUpdateWithParenthesisInStringLiteral`, then `./gradlew :postgresql:test --tests '*jdbc2.UpdateableResultTest'` against PostgreSQL 17, with `PgResultSet.java` at the base and at the head.
- Reproducer:

  ```java
  // st is TYPE_SCROLL_INSENSITIVE, CONCUR_UPDATABLE
  ResultSet rs = st.executeQuery(
      "select id, name, $t$ ( $t$ as c from updateable where id = 1");
  rs.next();
  rs.updateString("name", "updated");
  rs.updateRow();
  // before the change, and expected: the row is updated
  // current: PSQLException: ResultSet is not updateable. ...
  ```

- Proposed solution: F18 carries the fix. If F18 is deferred, the change has to take out its handling of dollar quotes and the claim about them in the commit message.
- Retest: `updateRow()` changes `updateable` for `select id, name, $t$ ( $t$ as c from updateable where id = 1` and for `select id, name, $t$ from second $t$ as c from updateable where id = 1`.

### F18 major: The change adds 13 rules of its own to `PgResultSet` for where a token of the query ends, beside the driver's rules in `Parser`, and 7 of the 13 differ from PostgreSQL (architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2241-2251` · Confidence: high

- Problem: Correcting each input where it shows up leaves two sets of rules to keep in step with the server. The wrong ones make queries non-updatable that were updatable, or let the text of a literal name the table that is written.
- Evidence:
  - fact: `PgResultSet` (lines 2087 to 2251) has rules for quotes, dollar-quote tags, comments, whitespace, and identifier characters. `Parser` has rules for the same tokens at lines 431, 477, 492, 533, 553, 892, and 937. The base had none in `PgResultSet`; it split the query on whitespace.
  - fact: The two sets disagree. `Parser.parseLineComment` stops at `\r`, `Parser.isSpace` accepts a form feed, and `Parser.isDollarQuoteContChar` leaves out `$`; the copies in `PgResultSet` do not.
  - fact: The methods of `Parser` have gaps of their own. `parseSingleQuotes` returns at the first quote of a doubled pair, and a second call no longer sees the `E` prefix. `parseBlockComment` starts comparing at the `*` of the opening `/*` (Parser.java:557-560), so it ends a comment that starts with `/*/` right there, which `PgResultSet.skipBlockComment` does not.
  - inference: `Parser.isIdentifierStartChar` accepts only Java identifier characters, while the server's rule quoted in its comment (Parser.java:941) accepts every non-ASCII character. PostgreSQL 16 and later also treat the vertical tab as whitespace, by knowledge of its scanner, and `Parser.isSpace` does not.
- Proposed solution: Take token ends from `Parser`, given the text, an offset, and `connection.getStandardConformingStrings()`, and remove the private rules. Its present methods are right for the inputs of F4 and F7 and for a form feed. For this scan they also have to:
  - keep the escape mode of a literal after a doubled quote and across a continuation on a new line;
  - not let the `*` of an opening `/*` close the comment;
  - accept every non-ASCII character in an identifier and a dollar-quote tag, and the vertical tab as whitespace.
  
  Read a table name from the same tokens: a word or a quoted identifier, then further ones after a `.`, with whitespace and comments allowed between them. After `ONLY`, accept the name in parentheses, and keep only the name, because `insertRow()` puts it after `INSERT INTO`. The other scans in `Parser` need no change here.
  
  If the table comes from the server's column metadata instead (F19), only the search for `ONLY` still needs these rules.
  
  Rules in `PgResultSet.java` today:
  - wrong: 2109 `readTableReference`, 2125 `skipReferenceToken`, 2155 `skipQuoted` for `'`, 2182 `dollarQuoteTagEnd`, 2198 `skipLineComment`, 2241 `isSqlWhitespace`, 2245 `isIdentifierStart` with `isIdentifierPart`;
  - right: 2087 the `$` branch of `findTableName`, 2138 `skipWhitespaceAndComments`, 2155 `skipQuoted` for `"`, 2172 `skipDollarQuoted`, 2207 `skipBlockComment`, 2233 and 2237 the comment-start tests, and the older 2030 `quotelessTableName`.
- Retest: `updateRow()` changes `updateable`, and no other table, with each of these in the select list before `from updateable where id = 1`: `E'it\'s'`, `$t$ ( $t$`, `-- c` ended by a lone carriage return, `1 as x→from`, and `/*/ ( */`. The last one works at the head and has to keep working. It also does for `from updateable/* c */ where id = 1`, for a form feed after the table name, and for `from only (updateable) where id = 1`.

### F7 minor: A `--` comment ended by a lone carriage return swallows the rest of the query, including its FROM (correctness, compatibility, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2201` · Confidence: high

- Problem: PostgreSQL ends a line comment at `\r` as well as `\n`. A query with CR-only line ends and a comment before its FROM was updatable before this change and is now rejected.
- Evidence:
  - fact: Run on PostgreSQL 17 with `PgResultSet` compiled from the base and from the head, table `updateable(id int primary key, name text, "from" int)`: `"-- c\rselect id, name from updateable where id = 1"` updates the row at the base and throws `ResultSet is not updateable. …` at the head.
  - fact: `Parser.parseLineComment` (Parser.java:537) stops at either: `if (query[offset] == '\r' || query[offset] == '\n')`.
- Reproducer:

  ```java
  // st is TYPE_SCROLL_INSENSITIVE, CONCUR_UPDATABLE
  ResultSet rs = st.executeQuery("-- c\rselect id, name from updateable where id = 1");
  rs.next();
  rs.updateString("name", "updated");
  rs.updateRow();
  // before the change, and expected: the row is updated
  // current: PSQLException: ResultSet is not updateable. ...
  ```

- Proposed solution: F18 carries the fix. If F18 is deferred, the change has to take out its handling of line comments, because this query worked before.
- Retest: `updateRow()` changes `updateable` for `"-- c\rselect id, name from updateable where id = 1"` and for `"select id, name -- c\r from updateable where id = 1"`, where `\r` is a real carriage return.

### F8 minor, pre-existing: The table name ends only at whitespace, so `from updateable/* c */ where id = 1` and `from public . updateable` are not updatable (correctness, intent-scope, least-surprise)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2130` · Confidence: high

- Problem: The change skips a comment before the name but not one after it, and the error names a table the query does not contain.
- Evidence:
  - fact: Run on PostgreSQL 17 at the head: `select id, name from/* c */updateable where id=1` is updatable. `select id, name from updateable/* c */ where id=1` fails with `No eligible primary or unique key found for table updateable/*.`, and `from updateable-- c` followed by a newline fails with `… for table updateable--.`
  - fact: The base ends the name only at whitespace too, so it resolves the same names for these queries and for those in the next two items.
  - inference: By reading, these names are wrong too: `public` for `from public . updateable`, `updateable*` for `from updateable*`, `"updateable"u` for `from "updateable"u where u.id = 1`, and `updateable)` for `(select id, name from updateable)`.
  - inference: By reading, a plain `Statement` with `preferQueryMode=simple` or `extendedForPrepared` gives `updateable;` for `select id, name from updateable;`: in these modes `parseJdbcSql` returns the query with its semicolon (Parser.java:52-56).
  - inference: `from updateable, second` is refused today only because the name is read as `updateable,`. Reading the name correctly makes it updatable, as `from updateable , second` with a space already is.
- Proposed solution: F18 carries the fix; adding the comment starts to the end condition would leave the other names wrong. If F18 is deferred, this is deferred with it.
- Retest: `updateRow()` changes `updateable` for `select id, name from updateable/* c */ where id = 1`, for `"select id, name from updateable-- c\n where id = 1"`, for `select id, name from public . updateable where id = 1`, for `select id, name from "updateable"u where u.id = 1`, and, with `preferQueryMode=simple`, for `select id, name from updateable;`. A quoted table name that contains `--` or `/*` still resolves.
- Disposition: extend_scope
- Follow-up: not filed

### F17 nit, pre-existing: `from only (updateable)` resolves to a table named `(updateable)`, so the result set is not updatable (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2119-2122` · Confidence: high

- Problem: PostgreSQL also accepts the table name after `ONLY` in parentheses. The query without them works.
- Evidence:
  - fact: After `ONLY`, `readTableReference` takes everything up to the next whitespace as the name (PgResultSet.java:2120-2122), parentheses included. The base took the same token.
  - inference: By reading, `isUpdateable()` then finds no key and throws `No eligible primary or unique key found for table (updateable).` `only(updateable)`, `only/* c */ updateable`, and `only"updateable"` are not recognized as `ONLY` at all, because the whole token is compared with the word. None of these queries was run.
- Proposed solution: F18 carries the fix. If F18 is deferred, this is deferred with it.
- Retest: `updateRow()` changes `updateable` for `select id, name from only (updateable) where id = 1`, for `select id, name from only(updateable) where id = 1`, and for `select id, name from only/* c */ updateable where id = 1`. `insertRow()` works on the first of them.
- Disposition: extend_scope
- Follow-up: not filed

### F22 nit: The scan ends an identifier or a dollar-quote tag at a non-ASCII character that is not a letter, where PostgreSQL continues it, so the alias `x→from` is taken for the FROM keyword (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2245-2251` · Confidence: high

- Problem: Such a query was updatable before this change. A tag such as `$→$` is not recognized either, even once other tagged dollar quotes are.
- Evidence:
  - fact: `isIdentifierStart` and `isIdentifierPart` accept only `Character.isLetter` and `Character.isLetterOrDigit`, plus `_` and `$`. The server's rule, quoted at Parser.java:941-942, accepts every non-ASCII character: `ident_cont     [A-Za-z\200-\377_0-9\$]`.
  - fact: The base compared whole whitespace-separated tokens, so `x→from,` did not match `from`.
  - inference: At the head, the scan of the reproducer skips `→` and starts a new word at `from`, so the table name becomes `,`. This follows from reading; the query was not run.
- Reproducer:

  ```java
  // st is TYPE_SCROLL_INSENSITIVE, CONCUR_UPDATABLE
  ResultSet rs = st.executeQuery(
      "select id, 1 as x\u2192from, name from updateable where id = 1");
  rs.next();
  rs.updateString("name", "updated");
  // before the change, and expected: accepted
  // current: PSQLException: No eligible primary or unique key found for table ,.
  ```

- Proposed solution: F18 carries the fix. If F18 is deferred, the change must not start a word after such a character, because this query worked before.
- Retest: `updateRow()` changes `updateable` for `select id, 1 as x→from, name from updateable where id = 1`, and for `select id, name, $→$ ( $→$ as c from updateable where id = 1`.

### F23 nit, pre-existing: The scan does not treat a form feed as whitespace, so a form feed next to the table name becomes part of the name (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2242` · Confidence: high

- Problem: The result set is then not updatable.
- Evidence:
  - fact: `isSqlWhitespace` accepts only space, `\t`, `\r`, and `\n`. `Parser.isSpace` (Parser.java:893) also accepts `\f`, and its Javadoc refers to the whitespace rule of the backend's scanner.
  - fact: The base split the query on `" \r\t\n"`, so it had the same gap.
  - inference: For `from updateable\fwhere id = 1`, `skipReferenceToken` returns `updateable\fwhere` as the name, for which no key is found. This follows from reading; the query was not run.
- Reproducer:

  ```java
  // st is TYPE_SCROLL_INSENSITIVE, CONCUR_UPDATABLE
  ResultSet rs = st.executeQuery("select id, name from updateable\fwhere id = 1");
  rs.next();
  rs.updateString("name", "updated");
  // current:  PSQLException: No eligible primary or unique key found for table ...
  // expected: accepted
  ```

- Proposed solution: F18 carries the fix. If F18 is deferred, this is deferred with it.
- Retest: `updateRow()` changes `updateable` for `"select id, name from updateable\fwhere id = 1"` and for `"select id, name from\fupdateable where id = 1"`, where `\f` is a real form feed.
- Disposition: extend_scope
- Follow-up: not filed

## Class C2: A `from` at parenthesis depth zero is not the same as the FROM clause that names the table

Root cause: `parseQuery` works out the table from the query text, by depth zero and spelling, instead of from the table the server reports for the result's columns. F19 carries the fix.

### F2 major: A query wrapped in parentheses, such as `(select id, name from updateable where id = 1)`, is no longer updatable, because its own FROM is at depth 1 (compatibility, correctness, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2090-2100` · Confidence: high

- Problem: PostgreSQL accepts a parenthesized SELECT as a whole statement, also with an `ORDER BY` or `LIMIT` after it.
- Evidence:
  - fact: Run on PostgreSQL 17 with `PgResultSet` compiled from the base and from the head, table `updateable(id int primary key, name text, "from" int)`: this query, the same query in two pairs of parentheses, and `((select …) limit 1)` update the row at the base and throw `ResultSet is not updateable. …` at the head.
  - fact: PgResultSet.java:2098 accepts a FROM only when `depth == 0`. With none found, `findTableName` returns null, `isUpdateable()` returns false (line 1858), and `checkUpdateable()` throws.
  - inference: By reading, `with s as (select 1) (select id, name from updateable where id = 1)` was updatable at the base and is refused at the head too. Its first word is at depth zero, so counting the parentheses before the first word does not find the depth of its main query.
- Reproducer:

  ```java
  // st is TYPE_SCROLL_INSENSITIVE, CONCUR_UPDATABLE
  ResultSet rs = st.executeQuery("(select id, name from updateable where id = 1)");
  rs.next();
  rs.updateString("name", "updated");
  rs.updateRow();
  // before the change, and expected: the row is updated
  // current: PSQLException: ResultSet is not updateable. ...
  ```

- Proposed solution: F19 carries the fix. If F19 is deferred, the change must not decide by depth zero for these queries: they have to resolve as they did before.
- Retest: `updateRow()` changes `updateable` for `(select id, name from updateable where id = 1)`, for `((select id, name from updateable where id = 1) limit 1)`, for `(select id, (select name1 from second where id1 = id) as o, name from updateable where id = 1)`, and for `with s as (select 1) (select id, name from updateable where id = 1)`. `with s as (select id1 from second) select id, name from updateable where id = 1` still does. `(select id, name from updateable where id = 1) union all (select id1, name1 from second)` is still refused.

### F3 major: A column or alias named `from` is now taken for the FROM keyword, so `select t.id, t.name, t.from, ... from updateable t` is no longer updatable (compatibility, correctness, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2096-2100` · Confidence: high

- Problem: PostgreSQL accepts `from` unquoted after `.` and after `AS`. The old scan compared whole whitespace-separated tokens, so `t.from` and `from,` did not match.
- Evidence:
  - fact: Run on PostgreSQL 17 with `PgResultSet` compiled from the base and from the head, table `updateable(id int primary key, name text, "from" int)`: `select t.id, t.name, t.from, t.name as n2 from updateable t where id = 1` and `select id, name, name as from, 1 as x from updateable where id = 1` update the row at the base and throw `No eligible primary or unique key found for table ,.` at the head.
  - fact: PgResultSet.java:2098 tests only the depth and the spelling of the word, and line 2099 returns whatever follows it.
  - inference: By reading, `select id, name, t.from from updateable t where id = 1` resolves to a table named `from` at the head and to `updateable` at the base.
  - inference: Not every word after a dot is a label: in `select id, name, 1. from updateable where id = 1` the dot ends a number, and `from` is the keyword. By reading, both versions resolve this query to `updateable`.
- Reproducer:

  ```java
  // st is TYPE_SCROLL_INSENSITIVE, CONCUR_UPDATABLE
  ResultSet rs = st.executeQuery(
      "select t.id, t.name, t.from, t.name as n2 from updateable t where id = 1");
  rs.next();
  rs.updateString("name", "updated");
  rs.updateRow();
  // before the change, and expected: the row is updated
  // current: PSQLException: No eligible primary or unique key found for table ,.
  ```

- Proposed solution: F19 carries the fix. If F19 is deferred, the change must not take a label for the keyword: these queries have to resolve as they did before.
- Retest: With an integer column named `from` in `updateable`, `updateRow()` changes `updateable` for `select t.id, t.name, t.from, t.name as n2 from updateable t where id = 1`, for `select id, name, name as from, 1 as x from updateable where id = 1`, and for `select id, name, t.from from updateable t where id = 1`. `select id, name, id as as from updateable where id = 1` and `select id, name, 1. from updateable where id = 1` still work.

### F5 major: `updateRow()` and `deleteRow()` on a query over a CTE that has the name of a real table now write silently to that table, which the query never read (correctness, compatibility, change-description)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098-2100` · Confidence: high

- Problem: Before this change the write reached the table the CTE reads. The write to the other table hits the row with the same key, without an error. Where no table has the CTE's name, the query was updatable and now throws "No eligible primary or unique key found". The commit message states neither break.
- Evidence:
  - fact: At the base, the first whitespace-separated `from` of the reproducer's first query is the one in the CTE body, and the next token is `primaryunique`, the table that was read.
  - fact: At the head, that `from` is at depth 1 and is skipped. The one at depth zero gives `updateable` (PgResultSet.java:2098-2099). `getPrimaryUniqueKeys` looks the name up in the catalog, where the CTE does not exist, and finds the key `id` of the real `updateable`, which the result set has.
  - fact: `updateRow()` builds `"UPDATE " + onlyTable + tableName + " SET  "` (PgResultSet.java:1589), and `deleteRow()` builds its DELETE from the same field (line 1126). Neither checks the number of rows changed.
  - inference: The first query therefore runs `UPDATE updateable SET "name" = ? WHERE "id" = ?` at the head. This follows from reading both versions; the query was not run.
  - fact: Run on PostgreSQL 17 with `PgResultSet` compiled from the base and from the head, table `updateable(id int primary key, name text, "from" int)`: `with t as (select id, name from updateable where id = 1) select id, name from t`, and a query that chains two CTEs over `updateable`, update the row at the base. The head throws `No eligible primary or unique key found for table t.` (`b.` for the chain).
  - fact: Commit message: "a FROM nested in a select-list sub-query (or a CTE body) is ignored". It names no query that stops being updatable.
  - fact: CONTRIBUTING.md:39: "What is not acceptable is to introduce breaking changes in the minor or patch update of the driver".
- Reproducer:

  ```java
  // st is TYPE_SCROLL_INSENSITIVE, CONCUR_UPDATABLE
  // updateable and primaryunique are tables of UpdateableResultTest; each has a row with id 1
  ResultSet rs = st.executeQuery(
      "with updateable as (select id, name from primaryunique where id = 1)"
          + " select id, name from updateable");
  rs.next();
  rs.updateString("name", "updated");
  rs.updateRow();
  // before the change: the row of primaryunique is updated
  // current: the row of the real table updateable is updated

  rs = st.executeQuery(
      "with t as (select id, name from updateable where id = 1) select id, name from t");
  rs.next();
  rs.updateString("name", "updated");
  // before the change: accepted
  // current: PSQLException: No eligible primary or unique key found for table t.
  ```

- Proposed solution: F19 carries the fix. If F19 is deferred, the change must not take a CTE's name for a table: such a query has to resolve as before, or be refused. Stating the break in the commit message is enough for a refusal, not for the write to another table.
- Retest: With a row of id 1 in both tables, `updateRow()` and `deleteRow()` leave the real table `updateable` unchanged for `with updateable as (select id, name from primaryunique where id = 1) select id, name from updateable`, and for `with a as (select id, name from primaryunique where id = 1), updateable as (select * from a) select id, name from updateable`. For `with t as (select id, name from updateable where id = 1) select id, name from t`, `updateRow()` changes `updateable`, or the result set is refused and the commit message states this break, its exception, and the way out. `with updateable as (select id, name from updateable where id = 1) select id, name from updateable` still updates `updateable`.

### F6 major, pre-existing: `IS DISTINCT FROM` in the select list is still taken for the FROM clause, so its operand becomes the table name (correctness, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098-2100` · Confidence: high

- Problem: The update then fails with "No eligible primary or unique key found" for a table the query never targeted, the symptom this change sets out to fix.
- Evidence:
  - fact: PgResultSet.java:2098, `if (depth == 0 && "from".equalsIgnoreCase(sql.substring(i, wordEnd)))`, does not look at the words before `from`, and this operator's `from` is at depth zero.
  - fact: The base takes the token after the first `from` as well, so it resolves the reproducer to `'x'` too.
  - inference: The outcome is derived by reading both implementations; the query was not run.
  - inference: Apart from labels after `.` or `AS`, this operator is the only place where the select list's grammar has a `FROM` outside parentheses.
- Reproducer:

  ```java
  // st is TYPE_SCROLL_INSENSITIVE, CONCUR_UPDATABLE
  ResultSet rs = st.executeQuery(
      "select id, name, name is distinct from 'x' as changed from updateable where id = 1");
  rs.next();
  rs.updateString("name", "updated");
  rs.updateRow();
  // current: PSQLException: No eligible primary or unique key found for table 'x'.
  // expected: the row is updated
  ```

- Proposed solution: F19 carries the fix. If F19 is deferred, this is deferred with it.
- Retest: `updateRow()` changes `updateable` for `select id, name, name is distinct from 'x' as changed from updateable where id = 1` and for the same query with `is not distinct from`. `select name, id, id as distinct from updateable where id = 1` still works.
- Disposition: extend_scope
- Follow-up: not filed

### F19 major: The table to update is still worked out from the query text, which names a wrong table or none for several kinds of valid query, while the server reports the table of each column (architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2071-2072` · Confidence: medium

- Problem: The rule "the first `from` at depth zero, then the next token" stands in for "the table these rows come from". One exception per kind of query leaves the next kind wrong, and a wrong answer can make `updateRow()` or `deleteRow()` write to another table.
- Evidence:
  - fact: The base took the first `from` that stands between whitespace, at any depth. It finds the table for a parenthesized query, a label spelled `from` in `t.from` or `from,`, a CTE, and `from(select …) t`. The head refuses these queries, and for a CTE named like a real table it takes that table. `IS DISTINCT FROM` is wrong at both.
  - fact: `QueryExecutorImpl.receiveFields` reads a table OID for every column, `Field.getTableOid()` keeps it, and `PgResultSetMetaData.getBaseSchemaName` and `getBaseTableName` turn it into a name.
  - fact: `updateValue` already takes the column names of the UPDATE from that metadata (`getBaseColumnName`, PgResultSet.java:3954), while the table name comes from the text, so the two can disagree.
  - inference: The server follows a column through sub-queries and non-recursive CTEs to its table, and reports 0 for an expression or a UNION column. This is from knowledge of PostgreSQL; it was not run.
  - inference: The OIDs do not show `ONLY`. For a join, the columns have several OIDs, and today the first table in FROM is updated.
- Proposed solution: In `parseQuery()`, take the schema and table from `getBaseSchemaName` and `getBaseTableName` of the result's columns, pass them to `getPrimaryUniqueKeys`, and use the quoted, schema-qualified name in the statements. Refuse the result set when no column has a table. This replaces most of the new scan, but it needs two decisions:
  - `ONLY` still has to be read from the text; without it, an update could reach a child table.
  - For a join, choose the table whose whole key is selected, and say what happens when several qualify.
  
  Where that is too much for a bug fix, a stopgap is to keep the scan and give it these rules:
  - compare the depth of a FROM with the depth of the main query's SELECT, which is found after the `WITH` list, not with zero;
  - skip a label, which is the word after `AS`, or after a `.` that does not end a number. Consume the label: a look at the previous word alone loses the FROM in `select id as as from updateable`;
  - skip the `from` of the whole operator `IS [NOT] DISTINCT FROM`; `distinct` alone can be a label;
  - resolve a derived table or a CTE through its own FROM, where a name in a CTE body can mean only an earlier CTE, and refuse a recursive one;
  - refuse the result set when the table found is not the one the server reports for the key columns. This turns a remaining write to another table into an error. It also refuses a key column computed by an expression, which is accepted today.
  
  Places that decide the table, under `pgjdbc/src/main/java/org/postgresql/jdbc/`:
  - wrong: `PgResultSet.java:2071` `parseQuery` (`singleTable`), `:2098` `findTableName`, `:2109` `readTableReference`, `:2030` `quotelessTableName`;
  - right: `PgDatabaseMetaData.java:2496` `getPrimaryUniqueKeys` for the name it is given, `PgResultSetMetaData.java:317` `getBaseTableName`.
- Retest: `updateRow()` changes `updateable`, and no other table, for each of: `(select id, name from updateable where id = 1)`; `select id, name, name as from, 1 as x from updateable where id = 1`; `select id, name, name is distinct from 'x' as changed from updateable where id = 1`; `select id, name from(select id, name from updateable where id = 1) t`. For `with updateable as (select id, name from primaryunique where id = 1) select id, name from updateable`, the real table `updateable` is unchanged. `select * from only second`, and a join whose first table's key is selected, stay updatable.

### F20 major: `select id, name from(select id, name from updateable where id = 1) t`, with no space after the outer `from`, was updatable and now throws "No eligible primary or unique key found for table (select." (compatibility)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2109-2118` · Confidence: high

- Problem: The method returns whatever follows FROM as a table name, also when it is a derived table.
- Evidence:
  - fact: The base compares whole whitespace-separated tokens with `from`. `from(select` does not match, the next `from` does, and the table is `updateable`.
  - fact: At the head, `skipIdentifier` ends the word at `(`, so line 2098 matches at depth zero, and `readTableReference` returns `(select`.
  - fact: With a space, `from (select ...) t`, both versions resolve to `(select`.
  - inference: Both outcomes follow from reading; the query was not run.
- Reproducer:

  ```java
  // st is TYPE_SCROLL_INSENSITIVE, CONCUR_UPDATABLE
  ResultSet rs = st.executeQuery(
      "select id, name from(select id, name from updateable where id = 1) t");
  rs.next();
  rs.updateString("name", "updated");
  rs.updateRow();
  // before the change, and expected: the row is updated
  // current: PSQLException: No eligible primary or unique key found for table (select.
  ```

- Proposed solution: F19 carries the fix. If F19 is deferred, the change must not read a table name where a parenthesis follows FROM: this query has to resolve as it did before.
- Retest: `updateRow()` changes `updateable` for `select id, name from(select id, name from updateable where id = 1) t`, and for the same query one level deeper, `select id, name from(select id, name from(select id, name from updateable where id = 1) a) b`.

## Class C3: The new tests repeat one shape and leave most of the claimed rule unchecked

Root cause: Each case is a full copy of one test body, and the cases chosen cover parentheses in quotes but not the other contexts the commit message names.

### F10 minor: No test's query has a comment or a dollar-quoted string, two of the four contexts the commit message says the scan skips (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2081-2089` · Confidence: high

- Problem: If this skipping broke, a FROM or a parenthesis inside a comment would again select the wrong table or hide the real FROM, and the suite would stay green. It is green now although tagged dollar quotes fail.
- Evidence:
  - fact: The commit message says: "parentheses inside string literals, quoted identifiers, dollar-quoted strings and comments are not counted".
  - fact: Diff coverage of the full `:postgresql` suite: the bodies of `skipLineComment`, `skipBlockComment`, `skipDollarQuoted`, and `dollarQuoteTagEnd` are "not executed".
  - fact: Mutation report: replacing the condition with false survives at PgResultSet.java:2081, 2083, 2087, 2144, and 2146.
  - fact: The queries of the reproducer, and `/* ( from second */`, fail at the base and pass at the head. Run: the query added to `UpdateableResultTest` with the body of `testUpdateWithParenthesisInStringLiteral`, then `./gradlew :postgresql:test --tests '*jdbc2.UpdateableResultTest'` against PostgreSQL 17, with `PgResultSet.java` at the base and at the head.
- Reproducer:

  ```java
  // Each query fails at the base and updates updateable at the head; no test has any of them.
  "select id, name -- from second\n from updateable where id = 1"
  "select id, name /* a /* b */ from second */ from updateable where id = 1"
  "select id, name from /* c */ updateable where id = 1"
  "select id, name, $$ from second ($$ as c from updateable where id = 1"
  ```

- Proposed solution: Add a case for a line comment, a nested block comment, and an untagged and a tagged dollar-quoted string in the select list, each holding a FROM or a parenthesis, and one for a comment between FROM and the table name.
- Retest: Tests exist with a line comment, a nested block comment, a comment after FROM, and an untagged and a tagged dollar-quoted string. They pass, and they fail when the matching calls to `skipLineComment`, `skipBlockComment`, or `skipDollarQuoted` are disabled.

### F11 minor: No test closes an inner parenthesis before a sub-query's FROM, so counting `(` as `depth--` passes the whole suite (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2090-2095` · Confidence: high

- Problem: A sub-query with a function call before its FROM could resolve to the wrong table unnoticed.
- Evidence:
  - fact: Mutation report, PgResultSet.java:2091: "survived: Changed increment from 1 to -1, in findTableName", reached by `testUpdateWithParenthesisInFunctionAndLiteral` and `testUpdateWithScalarSubqueryInSelectList`.
  - fact: With `depth++` replaced by `depth--`, the query of the reproducer fails with "No eligible primary or unique key found for table second)." while the four new tests pass. Run: the query added to `UpdateableResultTest`, then `./gradlew :postgresql:test --tests '*jdbc2.UpdateableResultTest'` against PostgreSQL 17.
- Reproducer:

  ```java
  // Passes at the head; fails once depth++ at line 2091 becomes depth--.
  "select id, name, (select max(id1) from second) as m from updateable where id = 1"
  ```

- Retest: A test whose sub-query closes an inner parenthesis before its FROM exists, and it fails when line 2091 is changed to `depth--`.

### F12 minor: No test covers a FROM inside a CTE body, which the commit message says is ignored (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2096-2100` · Confidence: high

- Problem: A change that broke table resolution for `WITH` queries would pass the suite.
- Evidence:
  - fact: The commit message says: "a FROM nested in a select-list sub-query (or a CTE body) is ignored".
  - fact: No query in `UpdateableResultTest` starts with `WITH`.
  - fact: The query of the reproducer fails at the base with "No eligible primary or unique key found for table second)." and passes at the head. Run: the query added to `UpdateableResultTest` with the body of `testUpdateWithParenthesisInStringLiteral`, then `./gradlew :postgresql:test --tests '*jdbc2.UpdateableResultTest'` against PostgreSQL 17, with `PgResultSet.java` at the base and at the head.
- Reproducer:

  ```java
  // Base: fails; head: updates updateable.
  "with s as (select id1 from second) select id, name from updateable where id = 1"
  ```

- Retest: A test updates a row through a query with a CTE over `second` and an outer `from updateable`, asserts the row in `updateable`, and fails on the base `PgResultSet`.

### F13 minor: No test covers a query whose only FROM is inside a sub-query, which must be refused (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2101-2107` · Confidence: high

- Problem: All new tests expect an update to succeed. The write to the sub-query's table, which the commit message names as the bug, is therefore not reproduced by any test, and a fallback to the nested FROM would go unnoticed.
- Evidence:
  - fact: Diff coverage: PgResultSet.java:2106, `return null;`, is "not executed", and its mutant is not reached by any test.
  - inference: By reading, the base resolves the query below to `second`, finds its key `id1` in the result set, and accepts the update. The head finds no table, so `checkUpdateable()` throws. The query was not run.
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery(
      "select (select id1 from second where id1 = 1) as id1, 'x' as name1");
  assertTrue(rs.next());
  // base: accepted, and updateRow() writes to second; head, and expected: refused
  assertThrows(SQLException.class, () -> rs.updateString("name1", "updated"));
  ```

- Proposed solution: Add a case that asserts the refusal. Put whitespace after the sub-query's table name: for `from second)` a fallback would read the name `second)`, which has no key, and be refused all the same.
- Retest: A test asserts that a result set whose only FROM is nested is refused for update, and it fails on the base `PgResultSet` or when the scan falls back to the nested FROM.

### F14 minor: No test has a quoted table name after FROM, so the new handling of names with a space is unchecked (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2133` · Confidence: high

- Problem: The change makes `from "my table"` updatable, and dropping that branch fails no test.
- Evidence:
  - fact: Mutation report, PgResultSet.java:2133: "survived: removed conditional - replaced equality check with false, in skipReferenceToken".
  - fact: `select id, name from "my table" where id = 1` fails at the base with `No eligible primary or unique key found for table "my.` and passes at the head. Run: a test with a temporary table of that name in `UpdateableResultTest`, against PostgreSQL 17.
- Reproducer:

  ```java
  TestUtil.createTempTable(con, "\"my table\"", "id int primary key, name text");
  TestUtil.execute(con, "insert into \"my table\" values (1, 'original')");
  ResultSet rs = st.executeQuery("select id, name from \"my table\" where id = 1");
  // base: not updatable; head: updatable
  ```

- Retest: A test updates a row of a table whose quoted name contains a space, and it fails when `skipReferenceToken` ignores quotes.

### F15 minor: Three new tests repeat one body and differ only in the query and the row id; make them rows of one parameterized test (tests, simplicity)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:180-195` · Confidence: high

- Problem: A reader has to compare the bodies to find what differs, and each further lexical case costs another 15-line copy.
- Evidence:
  - fact: `testUpdateWithParenthesisInStringLiteral`, `testUpdateWithParenthesisInFunctionAndLiteral`, and `testUpdateWithParenthesisInQuotedIdentifier` (UpdateableResultTest.java:180-231) run the same insert, update, and assertion.
  - fact: `setUp()` runs `TRUNCATE updateable CASCADE` before each test, so the ids 10, 11, and 12 need not differ.
  - fact: The `jdbc2` test package already uses `@ParameterizedTest`, for example in `IntervalTest`.
- Retest: The insert, update, and check for these queries are written once, and all three queries still run as separate cases that the report tells apart.

## Findings without a class

### F9 minor: The commit message says `updateRow()` issued UPDATE against the wrong table for the example query, but that query fails before any UPDATE is built (change-description)

no line · Confidence: high

- Problem: The two outcomes the message joins exclude each other. A reader who checks whether past data was affected cannot tell which queries wrote to the wrong table.
- Evidence:
  - fact: Commit message: "updateRow() then issued UPDATE against the wrong table, and the primary-key lookup in isUpdateable() reported "No eligible primary or unique key found"".
  - fact: `updateRow()` calls `checkUpdateable()` (PgResultSet.java:1570) before it builds the UPDATE (line 1589), and `isUpdateable()` throws (line 1948) when the key is not in the result set.
  - fact: The key of `second` is `id1` (UpdateableResultTest.java:59), and the example selects only id, name, and name1.
  - fact: `testUpdateWithScalarSubqueryInSelectList`, whose query is nearly the example, fails at the base with "No eligible primary or unique key found for table second."
- Proposed solution: Give the exception as the outcome of the example. Mention the UPDATE against the wrong table separately, with its condition: the result set has a column named like the key of the sub-query's table.
- Retest: The commit message ties each of the two outcomes to the condition under which it occurs.

## Older than this change

### F16 major, pre-existing: A `UNION ALL` of two tables passes as a single-table query, so `deleteRow()` on a row of the second table deletes the row with the same key from the first (correctness, simplicity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2071` · Confidence: medium

- Problem: `singleTable` is true for every query that has a table name, so the check that should refuse such a query never does.
- Evidence:
  - fact: The private field has one assignment, `singleTable = true;` (PgResultSet.java:2071), and one read, `if (!singleTable)` (line 1861). The base is the same.
  - fact: `parseQuery()` returns before the assignment only when `originalQuery` is null. `tableName` is then null, and `isUpdateable()` returns at line 1858, before the read.
  - fact: The error text of `checkUpdateable()` says the query "must select only one table".
  - fact: `isUpdateable()` finds the key by column label (`findColumnIndex`), and `findTableName` stops at the first FROM at depth zero, which is that of the first branch. The base takes the same FROM.
  - inference: A UNION takes its column labels from the first branch, so the key `id` is found for the rows of either branch. The outcome follows from reading; the query was not run.
- Reproducer:

  ```java
  // st is TYPE_SCROLL_INSENSITIVE, CONCUR_UPDATABLE
  // updateable holds (1, 'a'); second holds (1, 'anyvalue')
  ResultSet rs = st.executeQuery(
      "select id, name from updateable where id <> 1"
          + " union all select id1, name1 from second where id1 = 1");
  rs.next(); // the row of second
  rs.deleteRow();
  // current: DELETE FROM updateable where "id" = 1
  // expected: PSQLException: ResultSet is not updateable. ...
  ```

- Proposed solution: Refuse a query whose outermost level is a set operation (UNION, INTERSECT, or EXCEPT): a row of its result does not say which branch it came from. Set `singleTable` to false for it, which gives the existing `not a single table` branch in `isUpdateable()` its purpose. This also refuses updates that reach the right row today, so it needs the maintainers' consent. Joins need no such refusal for this defect.
- Retest: `deleteRow()` on `select id, name from updateable where id <> 1 union all select id1, name1 from second where id1 = 1` throws and leaves both tables unchanged. So does the same query with each branch in parentheses.
- Disposition: follow_up
- Follow-up: not filed

### F21 major, pre-existing: For `INSERT ... SELECT ... RETURNING`, the source table's FROM is taken, so `updateRow()` and `deleteRow()` can write to the table the rows were copied from (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2096-2100` · Confidence: medium

- Problem: The returned rows belong to the INSERT's target. When the source table has key columns of the same names, the write goes to the source without an error; otherwise the result set is refused with an error that names the source.
- Evidence:
  - fact: `findTableName` takes the first `from` at depth zero without looking at the statement's command. In the reproducer that is `from primaryunique`. The base takes the same token.
  - fact: `updateRow()` builds its UPDATE (PgResultSet.java:1589) and `deleteRow()` its DELETE (line 1126) from that name.
  - inference: The outcome follows from reading; the statement was not run. `UPDATE updateable ... FROM second ... RETURNING` takes the wrong table by the same path.
- Reproducer:

  ```java
  // st is TYPE_SCROLL_INSENSITIVE, CONCUR_UPDATABLE
  // updateable(id, name) and primaryunique(id, name) are tables of UpdateableResultTest
  ResultSet rs = st.executeQuery(
      "insert into updateable (id, name) select id, name from primaryunique returning id, name");
  rs.next();
  rs.updateString("name", "updated");
  rs.updateRow();
  // current: UPDATE primaryunique SET ...
  // expected: the row of updateable is updated, or the result set is refused
  ```

- Proposed solution: Take the table from FROM only where the statement is a SELECT or a DELETE. For an INSERT or an UPDATE, use the statement's target, or refuse the result set. `Query.getSqlCommand().getType()` tells the commands apart, except for a plain `Statement` with `preferQueryMode=simple` or `extendedForPrepared`, where it is `BLANK`.
- Retest: After `insert into updateable (id, name) select id, name from primaryunique returning id, name`, `updateRow()` and `deleteRow()` leave `primaryunique` unchanged. The same holds for `update updateable u set name = p.name from primaryunique p where p.id = u.id returning u.id, u.name`.
- Disposition: follow_up
- Follow-up: not filed

### F24 nit, pre-existing: An unquoted table name with a non-ASCII capital, such as `ÉTÉ`, is lowercased differently from the server, so its key is not found (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2056` (outside the diff) · Confidence: medium

- Problem: In a UTF-8 database the result set is refused with "No eligible primary or unique key found", although the table has a primary key.
- Evidence:
  - fact: `quotelessTableName` applies `Character.toLowerCase(c)` to every unquoted character, so `ÉTÉ` becomes `été`, and `getPrimaryUniqueKeys` compares that with `ct.relname`. The method is the same at the base; the changed scan passes it the name.
  - inference: PostgreSQL's `downcase_identifier` (src/backend/parser/scansup.c) folds only A to Z in a multibyte encoding, so the table is stored as `ÉtÉ`. This is from knowledge of the source; it was not run.
- Reproducer:

  ```java
  // UTF-8 database; table created with: create table ÉTÉ (id int primary key, name text)
  // st is TYPE_SCROLL_INSENSITIVE, CONCUR_UPDATABLE
  ResultSet rs = st.executeQuery("select id, name from ÉTÉ");
  rs.moveToInsertRow();
  // current: PSQLException: No eligible primary or unique key found for table ÉTÉ.
  // expected: the insert row is available
  ```

- Proposed solution: Let the server resolve the name as written, or take the table from the column metadata as F19 describes. A plain cast to `regclass` is not enough: it raises a server error for a name that is not a table, such as a CTE, and so aborts the transaction. Folding only A to Z in the driver would be right for UTF-8 but not for a single-byte encoding, where the server also folds other letters by locale.
- Retest: In a UTF-8 database, a result set over `select id, name from ÉTÉ` is updatable for a table created as `create table ÉTÉ (id int primary key, name text)`, and so is one over a table in a schema created and named as `SCHÉMA`.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- Issue #3463 could not be read, so the change was checked against the commit message only; the issue may name queries the fix has to handle.
