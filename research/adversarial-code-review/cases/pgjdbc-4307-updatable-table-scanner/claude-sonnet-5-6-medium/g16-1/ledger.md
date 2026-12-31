# Review ledger: fix: skip sub-query FROM when resolving the updatable table

 · revision 88ea54facd0e7e800ce9761eb5767f4963349d54

Result: REQUEST_CHANGES (6 major, 9 minor, 1 nit)
Axes run: correctness (single, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 of 265 lines (0%), scanned only: 0, shards/unread.md; the reviewer's own runs were denied, so it used the measurement reports), change-description (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), architecture (group-1, profile medium), docs-pages (single, profile medium (run again alone after the group did not load its skill)), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), result-fidelity (group-2, profile medium), measurements (cribro diff coverage and mutation testing, measure/README.md), family-sweep (D1 (updatable table) and D2 (SQL token boundaries) swept; root-cause findings F1, F23); skipped: problem-fit (bug fix that claims no speed, memory, capacity, or usability benefit), concurrency-lifecycle (no threads, locks, shared state, or resource ownership changed), formats (no hand-written format changed), helm-charts (no Helm chart changed), comments (no comment changed, none stands above changed code, and no new member owes one), naive-reader (no doc comment or output text added or changed), agent-instructions (no instruction file or decision record changed); failed: none
Not checked: The added tests were not run against the code before this change, because the permission system denied that run; whether each of them fails without the fix is judged from the code alone

## Class C1: The updated table is guessed from a `from` word in the query text

Root cause: The table is inferred from a `from` word in the query text instead of taken from the origin of the result columns (F1).

### F1 major: The table an updatable ResultSet writes to is guessed from the query text, so a query over a CTE that shadows a table name now makes `updateRow()` write, without an error, to a table the row was not read from. (architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2096-2101` · Confidence: high

- Problem: `with u as (select * from s) select id, name from u` resolves to the real table `u`: the caller reads the row of `s`, and `updateRow()` overwrites the row of `u` with the same key. At the base this exact text failed with an error, and with a space before `)` it updated `s`. The guess is also wrong, as it was before this change, for joins, `UNION` (`deleteRow()` deletes a row of the first table for a row read from the second), `RETURNING`, multi-statement text, and several spellings of a table name.
- Evidence:
  - fact: `PgResultSet.java:2098-2099` returns the token after the first depth-zero `from`, whatever names a `WITH` clause declares.
  - fact: Run on PostgreSQL 17 at the head: the driver read `in-s`, `updateRow()` succeeded, and afterwards `u.name` was `NEW` and `s.name` was still `in-s`. At the base the same call threw and changed nothing.
  - inference: With `(select * from s )` the base takes the token `s` after the first `from`, so it updates the row that was read.
  - fact: At the head, `PGResultSetMetaData.getBaseTableName` returned `s` for the columns of the CTE query.
  - fact: `parseQuery` (`PgResultSet.java:2070`) picks the text, `findTableName` (2075) the FROM, `readTableReference` (2109) and `skipReferenceToken` (2125) the reference, `quotelessTableName` (2030) the catalog name.
  - fact: Run on PostgreSQL 17: `getBaseTableName` reports `second` through a CTE and a recursive CTE over `second`, `updateable` for a join, for `UPDATE ... FROM ... RETURNING` and `INSERT ... SELECT ... RETURNING` into it, and for `public . updateable`, `Ünit` for `from Ünit`, and nothing for the columns of a `UNION`.
  - fact: `Field.getTableOid()` (`core/Field.java:139`) and `PgResultSetMetaData.getBaseSchemaName`/`getBaseTableName` (`PgResultSetMetaData.java:292`, `317`) already expose the origin.
  - fact: Run on PostgreSQL 17, same result at base and head: `select id,name from updateable where id=2 union all select id,name from second where id=1 order by id` reads the row of `second`, and `deleteRow()` deletes row 1 of `updateable`.
  - fact: Same runs: `select u.id,u.name from second s join updateable u on u.id=s.id+1 where u.id=2`, its comma form, and `update updateable set name=updateable.name from second s where ... returning updateable.id, updateable.name` make `updateRow()` write to `second`.
  - fact: `insert into updateable(id,name) select ... from second ...` with `RETURN_GENERATED_KEYS` on an updatable statement runs the later `updateRow()` against `second`, matches no row, and reports success.
- Reproducer:

  ```java
  // u(id int primary key, name text, s text): (1,'in-u','z'); s(id int primary key, name text): (1,'in-s')
  ResultSet rs = updatableStmt.executeQuery("with u as (select * from s) select id, name from u");
  rs.next();                       // reads 'in-s'
  rs.updateString("name", "NEW");
  rs.updateRow();
  // head: u.name = 'NEW', s.name = 'in-s'  (wrong row written, no error)
  // expected: s is updated, or the call throws; u is untouched
  ```

- Proposed solution: Compute the table once, in `PgResultSet.isUpdateable`, from the row description of this result: take the one non-zero table OID among the columns, resolve it to schema and name from the catalog, and reject the result set when there is none or more than one. Use that quoted, schema-qualified name for the key lookup and for all four statements. `ONLY` is not in the row description and would still be read from the text, a self-join is not told apart by OID, and a `UNION` is rejected. Skipping names that a `WITH` clause declares is only a stopgap. The code that decides the table from the text: `PgResultSet.java:2065` (`parseQuery`), `:2075` (`findTableName`), `:2109` (`readTableReference`), `:2125` (`skipReferenceToken`), and `:2030` (`quotelessTableName`). `getPrimaryUniqueKeys` (`PgDatabaseMetaData.java:2496`), `deleteRow`, `insertRow`, `refreshRow`, `updateRow` (`PgResultSet.java:1126`, `1170`, `1515`, `1589`) and `PgResultSetMetaData.getBaseTableName` (`:317`) are right given the right table.
- Retest: `updateRow()` on the reproducer's query, on `with recursive u as (select * from s ) select id, name from u`, and on `select u.id, u.name from second s join updateable u on u.id = s.id + 1` writes the row that was read or throws without changing any table. `deleteRow()` on `select id, name from updateable where id = 2 union all select id, name from second where id = 1 order by id` throws and changes nothing.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F3 major: A SELECT wrapped in parentheses, such as `(select id, name from updateable where id = 1)`, is no longer updatable. (correctness, compatibility, intent-scope)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098-2099` · Confidence: high

- Problem: Every FROM in it is at depth one, so `updateRow()` throws "ResultSet is not updateable". The base driver updated the row when whitespace followed the table name, also with `order by` after the closing parenthesis.
- Evidence:
  - fact: `PgResultSet.java:2098` accepts `from` only when `depth == 0`.
  - fact: Run against PostgreSQL 17 to 19: `(select id, name from updateable where id = 1)`, `((select id, name from updateable where id = 1))`, and `(select id, name from updateable ) order by id` update the row with the base driver and fail at the head with `ResultSet is not updateable.`
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery("(select id, name from updateable where id = 1)");
  rs.next();
  rs.updateString("name", "x");
  rs.updateRow(); // base: updates the row; head: "ResultSet is not updateable"
  ```

- Proposed solution: Resolve the FROM of the outermost SELECT: parentheses that wrap that SELECT must not count as sub-query depth, including when `order by` follows them. Taking the table from the result columns (F1) also covers this.
- Retest: `updateRow()` updates `updateable` for `(select id, name from updateable where id = 1)` and for `((select id, name from updateable ) order by id)`.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F4 major: A query that selects from a CTE, such as `with t as (select id, name from updateable where id = 1) select * from t`, is no longer updatable, and the commit message does not say so. (compatibility, change-description)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098-2099` · Confidence: high

- Problem: The call that updated `updateable` before now throws. The commit message says a FROM in a CTE body is ignored, but not that such queries worked before or what to write instead.
- Evidence:
  - fact: Run against PostgreSQL 18: the query in the title updates the row at the base and fails at the head with `No eligible primary or unique key found for table t.`
  - fact: The commit message says: "a FROM nested in a select-list sub-query (or a CTE body) is ignored". It names no query that stops working.
- Proposed solution: Keeping these queries updatable needs the table taken from the result columns (F1). If F1 is deferred, state the break in the commit message, with the exception the caller gets and the workaround of selecting from the table directly.
- Retest: Either `updateRow()` on the query in the title updates `updateable`, or the commit message says that such queries are no longer updatable and what to write instead.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F5 major, pre-existing: The FROM of `IS DISTINCT FROM` in the select list is still taken as the FROM clause, so `updateRow()` can silently write to another table. (correctness, intent-scope, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098-2099` · Confidence: high

- Problem: Where the right operand is also the name of a table whose key column is in the result, that table is updated and the call succeeds; otherwise it fails with "No eligible primary or unique key found".
- Evidence:
  - fact: `PgResultSet.java:2098-2099` returns on the first depth-zero `from`, whatever precedes it.
  - fact: Run against PostgreSQL 17 at the head: the reproducer returns without an error, `updateable` is unchanged, and `second.name` is updated. The base driver does the same.
- Reproducer:

  ```java
  // updateable(id int primary key, name text, ...); second(id int primary key, name text), both with a row id = 1
  ResultSet rs = st.executeQuery(
      "select id, name, name is distinct from second as d from updateable where id = 1");
  rs.next();
  rs.updateString("name", "updated");
  rs.updateRow();
  // expected: updateable updated, second unchanged
  // base and head: second updated, updateable unchanged
  ```

- Proposed solution: Taking the table from the result columns (F1) covers this. In the text scan, a `from` that follows `distinct` is never the clause keyword.
- Retest: The reproducer updates `updateable` and leaves `second` unchanged; so does the same query with `is not distinct /* c */ from second`.
- Disposition: extend_scope
- Follow-up: not filed

### F6 minor: A column label `from`, as in `select id, name as from, name from updateable`, is now taken as the FROM clause, so `updateRow()` fails. (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098-2099` · Confidence: high

- Problem: `from` is a legal label after `AS` or a qualifier's dot. The base compared whole whitespace-separated tokens, so `from,` did not match; the word scan matches it and reads `,` as the table name.
- Evidence:
  - fact: Run against PostgreSQL 19: `select id, name as from, name from updateable` updates the row at the base and throws `No eligible primary or unique key found for table ,.` at the head.
- Reproducer:

  ```java
  rs = st.executeQuery("select id, name as from, name from updateable");
  rs.next();
  rs.updateString("name", "x");
  rs.updateRow(); // base: ok; head: No eligible primary or unique key found for table ,.
  ```

- Proposed solution: Taking the table from the result columns (F1) covers this. In the text scan, `from` is reserved, so as a name it can only follow `as` or `.`.
- Retest: `updateRow()` updates `updateable` for `select id, name as from, name from updateable` and for `select id, name as/* c */from, name from updateable`.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

## Class C2: The new scanner's lexical rules differ from the server's

Root cause: `PgResultSet` has its own lexer for literals, comments, identifiers, and table references instead of one tokenizer in `Parser` that follows the server's rules (F23).

### F2 major: The new scanner ignores backslash escapes in string literals, so an updatable ResultSet over a query with `E'it\'s'` before FROM now fails with "ResultSet is not updateable". (correctness, compatibility, tests, intent-scope, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2085-2086` · Confidence: high

- Problem: In `E'...'` literals, and in plain literals with `standard_conforming_strings=off`, `\'` does not end the string. `skipQuoted` ends or extends the literal at the wrong quote and loses the real FROM. These queries were updatable at the base.
- Evidence:
  - fact: `PgResultSet.java:2155-2170`: `skipQuoted` checks only for the quote character and a doubled quote.
  - fact: `core/Parser.java:437-442` switches to backslash processing for `E''` literals.
  - fact: Run against PostgreSQL 17 to 19: `select id, E'it\'s', name from updateable`, `select id, E'\'', name from updateable`, and `select id, name, E'a\'(' as x from updateable` update the row with the base driver and fail at the head with `ResultSet is not updateable.` The same holds for `'a\'('` after `set standard_conforming_strings=off` on a server that allows it.
  - fact: A literal such as `E'x\' from second --'` before the real FROM makes `updateRow()` update `second`, at the head and at the base.
  - fact: Run on PostgreSQL 17 at the head and at the base: `select id, name, E'a'<newline>'\' from second --' as z from updateable` then `updateRow()` writes to `second`. The continuation keeps the `E` rules, which `Parser.parseSingleQuotes` applies to the first part only (`Parser.java:434-439`).
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery("select id, E'it\\'s', name from updateable");
  rs.next();
  rs.updateString("name", "x");
  rs.updateRow(); // base: updates the row; head: "ResultSet is not updateable"
  ```

- Proposed solution: End each literal where the server ends it, through the shared tokenizer of F23; calling `Parser.parseSingleQuotes` as it is misses continued `E''` literals. No added test has such a literal. If F23 is deferred, this regression remains unless the change drops its character scan.
- Retest: A test updates `updateable` through `select id, E'it\'s', name from updateable` and through `select id, coalesce(E'\'(', ''), name from updateable`; with `standard_conforming_strings=off` on a server that allows it, `select id, 'it\'s', name from updateable` updates it too. `updateRow()` through `select id, name, E'a'<newline>'\' from second --' as z from updateable` updates `updateable` and leaves `second` unchanged.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F8 major, pre-existing: The table name is read from the text up to the first whitespace, so `from public . updateable` makes `updateRow()` write to a table named `public`, and `only (t)`, `t*`, or `t/* c */` fail. (least-surprise, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2109-2135` · Confidence: high

- Problem: The reference does not end where the server's table name grammar ends it. With a table `public`, that table is overwritten without an error; in the other spellings, all accepted by the server, the update fails.
- Evidence:
  - fact: `skipReferenceToken` stops only at whitespace (`PgResultSet.java:2130`).
  - fact: Run against PostgreSQL 17: `from updateable/* c */` and `from updateable-- c` fail at the base and at the head, with `No eligible primary or unique key found for table updateable/*.` for the first.
  - fact: `PgResultSet.java:2110-2125` takes one `skipReferenceToken` chunk, which ends at whitespace, and does not read a following `.`, or the parentheses of `ONLY (...)`.
  - fact: Run on PostgreSQL 17, same at base and head: for `from public . updateable` and `from public<newline>/* c */. updateable`, `updateRow()` succeeds, row 1 of `"public"` changes and `updateable` does not.
  - fact: Same runs: `from only (updateable)`, `from only(updateable)`, `from updateable*`, and `from public/**/.updateable` fail with `No eligible primary or unique key found`.
  - inference: Stopping the reference at a comment as well would turn `public/**/.updateable` into the table `public`.
- Reproducer:

  ```java
  // tables: updateable(id int primary key, name text), "public"(id int primary key, name text), both with id = 1
  ResultSet rs = st.executeQuery("select id, name from public . updateable where id = 1");
  rs.next();
  rs.updateString("name", "NEW");
  rs.updateRow();
  // base and head: "public".name = 'NEW', updateable unchanged
  // expected: updateable updated
  ```

- Proposed solution: Read the reference as `[ONLY] [(] name [. name] [)] [*]` from the tokens of the shared tokenizer of F23, skipping whitespace and comments between the parts. If F23 is deferred, this is deferred with it. Taking the table from the result columns (F1) also removes the need to read the name, though not `ONLY`.
- Retest: `updateRow()` updates `updateable` and leaves `"public"` unchanged for `from public . updateable` and `from public<newline>/* c */. updateable`; it also updates `updateable` for `from only (updateable)`, `from updateable/* c */`, `from updateable-- c` followed by a newline, and `from only updateable/* c */`.
- Disposition: extend_scope
- Follow-up: not filed

### F16 major: The new scanner does not count non-letter, non-ASCII characters as identifier characters, so `x€from` is seen as a FROM keyword and a `$°$` quote is not recognized. (compatibility)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2245-2247` · Confidence: high

- Problem: PostgreSQL allows any high-bit character in an identifier and in a dollar-quote tag. Queries that were updatable now fail, and a FROM inside a `$°$` literal is taken as the clause, so `updateRow()` writes to the table named there.
- Evidence:
  - fact: `PgResultSet.java:2245-2251` accept only letters and digits, plus `_` and `$`.
  - fact: Run against PostgreSQL 18: `select id, name, 1 as x€from, 2 from updateable` updates the row at the base and fails at the head with `No eligible primary or unique key found for table ,.`
  - fact: `dollarQuoteTagEnd` (`PgResultSet.java:2182-2195`) uses the same two predicates.
  - fact: Run on PostgreSQL 17: `select id, name, $°$ ( $°$ as z from updateable where id = 1` updates the row at the base and fails at the head with `ResultSet is not updateable`.
  - fact: Same runs: `select id, name, $°$ from second $°$ as z from updateable where id = 1` makes `updateRow()` write to `second`, at the base and at the head. The commit message claims that dollar-quoted strings are skipped.
- Proposed solution: Count characters of 128 and above as identifier characters in both `isIdentifierStart` and `isIdentifierPart`, as the server's lexer does.
- Retest: `updateRow()` updates `updateable`, and leaves `second` unchanged, for `select id, name, 1 as x€from, 2 from updateable`, the same with the label `x°from`, `select id, name, $°$ from second $°$ as z from updateable`, and `select id, name, $°$ ( $°$ as z from updateable`.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F23 major: The change adds a second SQL lexer in `PgResultSet` whose rules differ from the server's, so it ends literals, comments, identifiers, and table references in the wrong places. (correctness, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2079-2095` · Confidence: high

- Problem: `updateRow()` then fails, or writes to another table. `Parser` keeps its own subset of the same rules, also incomplete, so fixing one place leaves the others wrong.
- Evidence:
  - fact: `PgResultSet.java:2075-2251` reimplements quote, comment, dollar-quote, whitespace, and identifier scanning that `core/Parser.java` already has, without its `E''`, `standard_conforming_strings`, `\r`, and `\f` handling.
  - fact: `core/Parser.java:1164-1196` and `:1428-1481` scan SQL with their own partial rules.
  - fact: `Parser`'s helpers are wrong too: `/*/` (`:557`), `E''` continuation (`:434`), and characters of 128 and above (`:945`), so calling them as they are does not fix every input.
  - inference: `PgResultSet.skipBlockComment` handles `/*/` correctly, so calling `Parser.parseBlockComment` as it is would lose that.
- Proposed solution: Make `org.postgresql.core.Parser` the one tokenizer: a method that, given an offset and `standardConformingStrings`, returns the kind and end of the token there, with the server's rules. A literal token includes its `E` prefix and its continuations; identifiers and dollar-quote tags accept every character from 128 up; whitespace is `[ \t\n\r\f\v]`; a table reference is read as several tokens, with whitespace and comments allowed between them. This change owes that `PgResultSet` takes its boundaries from it; the JDBC escape parsers are older code and can follow separately. The places that compute a boundary today: `pgjdbc/src/main/java/org/postgresql/core/Parser.java:47` (parseJdbcSql), `pgjdbc/src/main/java/org/postgresql/core/Parser.java:333` (parseWithCommandType), `pgjdbc/src/main/java/org/postgresql/core/Parser.java:431` (parseSingleQuotes), `pgjdbc/src/main/java/org/postgresql/core/Parser.java:477` (parseDoubleQuotes), `pgjdbc/src/main/java/org/postgresql/core/Parser.java:492` (parseDollarQuotes), `pgjdbc/src/main/java/org/postgresql/core/Parser.java:533` (parseLineComment), `pgjdbc/src/main/java/org/postgresql/core/Parser.java:553` (parseBlockComment), `pgjdbc/src/main/java/org/postgresql/core/Parser.java:892` (isSpace), `pgjdbc/src/main/java/org/postgresql/core/Parser.java:937` (isIdentifierStartChar/isIdentifierContChar), `pgjdbc/src/main/java/org/postgresql/core/Parser.java:1035` (skipWhitespaceAndComments), `pgjdbc/src/main/java/org/postgresql/core/Parser.java:1064` (modifyJdbcCall), `pgjdbc/src/main/java/org/postgresql/core/Parser.java:1340` (parseSql (SQL code)), `pgjdbc/src/main/java/org/postgresql/core/Parser.java:1428` (parseSql (escape states)), `pgjdbc/src/main/java/org/postgresql/core/Parser.java:1444` (findOpenParenthesis/escapeFunction), `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2030` (quotelessTableName), `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2125` (skipReferenceToken), `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2138` (skipWhitespaceAndComments/isSqlWhitespace), `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2155` (skipQuoted), `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2172` (skipDollarQuoted/dollarQuoteTagEnd), `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2198` (skipLineComment), `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2207` (skipBlockComment), `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2224` (skipIdentifier/isIdentifierStart/isIdentifierPart).
- Retest: In an updatable ResultSet's table lookup, the server's boundaries hold for `E'\''`, `E'a'<newline>'\''`, `$°$ from second $°$`, a `--` comment ended by `\r`, `\f` as a separator, `public . updateable`, and a `/*/ ... */` comment: `updateRow()` changes only the table the row was read from.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F7 minor: A `--` comment ended by a lone carriage return swallows the rest of the query, so the FROM after it is not found and the ResultSet is reported as not updatable. (correctness, compatibility, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2201` · Confidence: high

- Problem: PostgreSQL ends a line comment at `\r` as well as `\n`; this worked at the base, which split tokens on `\r`.
- Evidence:
  - fact: `core/Parser.java`, `parseLineComment`, stops at `\r` or `\n`.
  - fact: Run against PostgreSQL 17 to 19: `select id, name -- c\rfrom updateable` updates the row at the base and fails at the head with `ResultSet is not updateable.`
- Reproducer:

  ```java
  rs = st.executeQuery("select id, name -- c\rfrom updateable");
  // head: updateRow() throws "ResultSet is not updateable"
  ```

- Suggestion:

  ```java
      while (i < length && sql.charAt(i) != '\n' && sql.charAt(i) != '\r') {
  ```

- Retest: `updateRow()` updates `updateable` for `select id, name -- c\rfrom updateable` and for `select id, name from -- c\rupdateable`.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F25 minor, pre-existing: `isSqlWhitespace` omits form feed and vertical tab, so a table name next to one of them is read with it and `updateRow()` fails. (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2242` · Confidence: high

- Problem: PostgreSQL treats `\f` (and `\v` since version 16) as whitespace.
- Evidence:
  - fact: `PgResultSet.java:2242` lists only space, tab, `\r`, and `\n`; `Parser.isSpace` (`core/Parser.java:892-894`) includes `\f`.
  - fact: Run on PostgreSQL 17: `select id, name from<FF>updateable`, `from<VT>updateable`, and `from updateable<FF>where id=1` execute, and `updateRow()` fails with `No eligible primary or unique key found for table` followed by a name containing the control character.
- Reproducer:

  ```java
  rs = st.executeQuery("select id, name from\fupdateable");
  // expected: updateRow() updates updateable
  // actual: No eligible primary or unique key found for table \fupdateable.
  ```

- Suggestion:

  ```java
      return c == ' ' || c == '\t' || c == '\r' || c == '\n' || c == '\f' || c == 0x0B;
  ```

- Retest: `updateRow()` updates `updateable` for `from\fupdateable`, `from updateable\fwhere id=1`, and, on PostgreSQL 16 or later, `from\u000bupdateable`.
- Disposition: extend_scope
- Follow-up: not filed

## Class C3: The added tests reach only a small part of the scanner

Root cause: The four added tests use one level of parentheses and no comments, dollar quotes, or CTEs.

### F9 minor: No test has a parenthesis inside a sub-query before its FROM, so breaking the depth count leaves every test green (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2090-2092` · Confidence: high

- Problem: A select-list sub-query with a function call, such as `(select max(name1) from second)`, needs a depth above one, and no test goes there.
- Evidence:
  - fact: Mutation report: PgResultSet.java:2091 `depth++;` survived `Changed increment from 1 to -1`; reached by testUpdateWithParenthesisInFunctionAndLiteral and testUpdateWithScalarSubqueryInSelectList.
  - inference: With that mutant, `(select max(name1) from second)` reaches the inner FROM at depth 0 (`)` clamps the negative depth to 0 through Math.max), so the table resolves to `second`.
- Reproducer:

  ```java
  // select id, name, (select max(name1) from second) as other from updateable where id = 1
  // updateRow() must update updateable and leave second unchanged
  ```

- Retest: A test with a function call inside the select-list sub-query, before its FROM, passes at the fix and fails when `depth++` is changed to `depth--`.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F10 minor: No test covers the claimed case of a FROM inside a CTE body (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2097-2099` · Confidence: high

- Problem: The commit message says a FROM in a CTE body is ignored; no test would fail if a WITH query resolved to the CTE's table again.
- Evidence:
  - fact: Commit message: "a FROM nested in a select-list sub-query (or a CTE body) is ignored".
  - fact: None of the four added tests (UpdateableResultTest.java:151-231) runs a query that starts with WITH.
- Reproducer:

  ```java
  // with c as (select name1 from second) select id, name from updateable where id = 1
  // updateRow() must update updateable
  ```

- Retest: A test updates a row through a query with a CTE whose body has its own FROM, and the target table changes.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F11 minor: No test executes the comment skipping, in either the FROM search or the table-name read (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2081-2084` · Confidence: high

- Problem: The commit message claims that parentheses in comments are not counted. Both comment skippers and their call sites can be broken with the suite green.
- Evidence:
  - fact: Coverage: PgResultSet.java:2082, 2084, 2145, 2147, 2199-2204 and 2208-2221 are not executed.
  - fact: Mutation report: the comment branches at 2081, 2083, 2144 and 2146 survived `replaced equality check with false`; every mutant in skipLineComment and skipBlockComment is `no test reaches it`.
  - fact: Mutation report: isLineCommentStart (2234) and isBlockCommentStart (2238) have surviving mutants, so no test distinguishes a comment opener from a lone `-` or `/`.
- Reproducer:

  ```java
  // select id, /* /* ( */ from second */ name from updateable
  // select id, name -- from second (
  // from updateable
  // select id, name from /* c */ updateable
  // each: updateRow() must update updateable
  ```

- Retest: Tests with a parenthesis or FROM inside a line comment and inside a nested block comment, and with a comment between FROM and the table, pass at the fix and fail when the comment skipping is removed.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F12 minor: No test executes the dollar-quoted string handling (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2087-2089` · Confidence: high

- Problem: The commit message claims that parentheses in dollar-quoted strings are not counted; skipDollarQuoted and dollarQuoteTagEnd never run in any test.
- Evidence:
  - fact: Coverage: PgResultSet.java:2088-2089, 2173-2179 and 2183-2195 are not executed.
  - fact: Mutation report: 2087 `replaced equality check with false` survived; all mutants at 2089 and 2174-2195 are `no test reaches it`.
- Reproducer:

  ```java
  // select id, $$($$, name from updateable where id = 1
  // select id, $t$ $$ from second $t$, name from updateable where id = 1
  // each: updateRow() must update updateable
  ```

- Retest: Tests with `$$...$$` and `$tag$...$tag$` literals containing `(` or `from` before the real FROM pass at the fix and fail when the dollar-quote branch is removed.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F13 minor: No test covers a quoted table name that contains a space, which the new reference reader now keeps whole (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2133` · Confidence: high

- Problem: `from "my table"` depends on skipReferenceToken() stepping over the quoted identifier; the base code cut the name at the space, and nothing guards the new behavior.
- Evidence:
  - fact: Mutation report: PgResultSet.java:2133 `replaced equality check with false` survived.
- Reproducer:

  ```java
  // select id, name from "my table"  (also public."my table")
  // updateRow() must update that table
  ```

- Retest: A test updates a row of a table whose quoted name contains a space, also schema-qualified, and fails when 2133 always advances by one character.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F14 minor: No test covers a query whose only FROM is inside a sub-query (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2106` · Confidence: high

- Problem: This is the negative side of the new rule: with no top-level FROM the ResultSet must be refused as not updatable, not bound to the sub-query's table.
- Evidence:
  - fact: Coverage: PgResultSet.java:2106 `return null;` is not executed; mutation report: `no test reaches it`.
  - inference: The base scan would have taken `second` for `select (select name1 from second) as x`.
- Reproducer:

  ```java
  // select (select name1 from second where id1 = 1) as name1
  // with CONCUR_UPDATABLE, rs.updateString(...) must throw SQLException
  ```

- Retest: A test asserts that updating such a ResultSet throws and leaves `second` unchanged.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F15 minor: No test has an identifier that contains "from" joined by `_` or `$`, or a newline or tab around FROM (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2249-2251` · Confidence: high

- Problem: The new word and whitespace rules decide which text counts as FROM. A column such as date_from or from_date in the select list, or a multi-line query, is common, and the predicates can be broken with the suite green.
- Evidence:
  - fact: Mutation report: survivors at PgResultSet.java:2250 (the `$` and `_` checks of isIdentifierPart), 2246 (`_` in isIdentifierStart) and 2242 (three checks in isSqlWhitespace).
- Reproducer:

  ```java
  // select id, name, name as from_date, name as date_from
  // from\n\tupdateable where id = 1
  // updateRow() must update updateable
  ```

- Retest: A test with `from_date`, `date_from` and `_from` aliases and newline/tab around FROM updates the right table and fails when `_` is dropped from isIdentifierPart.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

## Findings without a class

### F18 nit: testUpdateWithScalarSubqueryInSelectList repeats inline the check that this change adds as assertUpdateableName; call the helper (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:167-171` · Confidence: high

- Evidence:
  - fact: UpdateableResultTest.java:167-171 runs `select name from updateable where id = 1`, asserts next() and the value, and closes, which is what assertUpdateableName (lines 233-239) does.
- Suggestion:

  ```java
      assertUpdateableName(1, "updated");
  ```

- Retest: The first test verifies the updated row through assertUpdateableName(1, "updated").
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

## Older than this change

### F19 major, pre-existing: In `preferQueryMode=simple` or `extendedForPrepared`, the second ResultSet of a multi-statement `Statement` query takes its table from the first statement, so `updateRow()` writes to the wrong table without an error. (architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2070-2072` · Confidence: high

- Problem: A plain `Statement` in these two modes does not split the SQL, so every result carries the whole text and the first FROM in it wins. The same unsplit text keeps a trailing `;`, so `select id, name from updateable;` is reported as not updatable.
- Evidence:
  - fact: `PgStatement.java:339-342` creates the query key with `shouldUseParameterized = false`, and `CachedQueryCreateAction.java:56` then sets `splitStatements` only when `preferQueryMode >= EXTENDED`. `PgResultSet.java:2070` parses `originalQuery.toString(null)`.
  - fact: Run on PostgreSQL 17 at the head, both modes: after `getMoreResults()` the row read is from `second`, `updateRow()` succeeds, `updateable.name` becomes `NEW` and `second` is unchanged. In `extended` mode `second` is updated. The base driver behaves the same. A trailing `;` in `simple` mode gives `No eligible primary or unique key found for table updateable;.`
  - fact: `PgStatement.java:815-830` already re-parses the SQL with `splitStatements=true` for the same reason in `addBatch`.
- Reproducer:

  ```java
  // ?preferQueryMode=simple ; updateable and second both hold a row id = 1
  st.execute("select id, name from updateable where id = 1; select id, name from second where id = 1");
  st.getMoreResults();
  ResultSet rs = st.getResultSet();
  rs.next();                       // row of second
  rs.updateString("name", "NEW");
  rs.updateRow();
  // head: updateable.name = 'NEW', second unchanged
  // expected: second updated, or an exception; updateable unchanged
  ```

- Proposed solution: Resolve the table of each result from that result's own columns, not from the SQL text of the whole call. If the text scan stays, reject the result set as not updatable when the text holds more than one statement.
- Retest: In `simple` and `extendedForPrepared` modes, `updateRow()` on the second result of the reproducer updates `second` or throws, and leaves `updateable` unchanged. The same holds for `deleteRow()` and for three statements, taking the third result.
- Disposition: follow_up
- Follow-up: not filed

### F20 major, pre-existing: An unquoted table name with a non-ASCII capital, such as `Ünit`, is lower-cased to `ünit` for the key lookup, so keys can come from another table and `updateRow()` changes several rows. (architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2056` (outside the diff) · Confidence: high

- Problem: In a UTF8 database the server folds only ASCII letters in an unquoted name. If only `Ünit` exists, its result set is reported as not updatable. If `ünit` exists too, its primary key is used in the `WHERE` of an `UPDATE` or `DELETE` on `Ünit`, where that column need not be unique.
- Evidence:
  - fact: `quotelessTableName` applies `Character.toLowerCase` to every unquoted character.
  - fact: Run on PostgreSQL 17 (UTF8) at the head: `"Ünit"(id int, k int primary key, name text)` with rows (1,10,'a'), (1,11,'b') and `"ünit"(id int primary key, ...)`. After `select id, name from Ünit where k=10` and one `updateRow()`, both rows hold `NEW`. The base driver does the same.
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery("select id, name from Ünit where k = 10");
  rs.next();
  rs.updateString("name", "NEW");
  rs.updateRow();
  // head: rows k=10 and k=11 both become 'NEW'
  // expected: only k=10 changes, or an exception
  ```

- Proposed solution: Identify the table by the OID in the result's row description, which needs no case folding. If the name is still read from the text, fold it as the server does for the database encoding.
- Retest: With the two tables of the evidence, `updateRow()` on the reproducer changes at most the row k=10, and `deleteRow()` deletes at most that row. With only `"Ünit"(id int primary key, name text)`, `select id, name from Ünit` is updatable.
- Disposition: follow_up
- Follow-up: not filed

### F21 major, pre-existing: `Parser.parseBlockComment` closes a comment at `/*/`, so SQL after such an opening is lexed as code and valid statements are rejected or get extra parameters. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:557` (outside the diff) · Confidence: high

- Problem: The `*` of the opening `/*` is reused as the start of `*/`. A `?` or a quote in a comment such as `/*/api/{id}'s */` is then taken as SQL, and a JDBC call escape preceded by such a comment is rejected or not recognized.
- Evidence:
  - fact: `core/Parser.java:557` starts the loop at `offset + 2` and tests `query[offset - 1]` (the opening `*`) together with `query[offset]`.
  - fact: Run on PostgreSQL 17: `prepareStatement("select /*/ ? */ ?::int")` with one `setInt` fails with `No value specified for parameter 2.`; `select /*/ ' */ ?::int` fails with `Unterminated string literal started at position 11`; `prepareCall("/*/ x */ {? = call f('x')}")` fails with `This statement does not declare an OUT parameter.`
  - fact: The server does not close a comment at `/*/`: for `select /*/ x */ 1 */ 2` it reports `operator does not exist: integer */ integer`, so it read `/*/ x */` as the comment.
- Reproducer:

  ```java
  PreparedStatement ps = con.prepareStatement("select /*/ ? */ ?::int");
  ps.setInt(1, 7);
  ps.executeQuery(); // expected: one row, 7
  // actual: No value specified for parameter 2.
  ```

- Proposed solution: Look for the closing `*/` only after both characters of the opening `/*`, keeping the returned offset within the query for an unterminated comment.
- Retest: `select /*/ ? */ ?::int` and `select /* a /*/ ? */ */ ?::int` each take exactly one parameter, and `select /*/ ' */ ?::int` executes.
- Disposition: follow_up
- Follow-up: not filed

### F22 major, pre-existing: `modifyJdbcCall` does not skip comments, dollar quotes, or `E''` strings when it looks for the end of a `{call}` escape, so valid calls fail with "Malformed function or procedure escape syntax". (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:1164-1196` (outside the diff) · Confidence: high

- Problem: A `}`, `'`, or `;` inside any of them is taken as SQL. Comments between `{`, `?`, `=`, and `call` are rejected too.
- Evidence:
  - fact: `core/Parser.java:1164-1196` (state 7) tracks only `'`, a backslash when `standard_conforming_strings` is off, braces, and `;`. States 2 to 5 (`:1103-1151`) skip whitespace only.
  - fact: Run on PostgreSQL 17, each fails with `Malformed function or procedure escape syntax`: `{? = call f(E'\'')}`, `{? = call f($$}$$)}`, `{? = call f($$'$$)}`, `{? = call f(/* } */ 'x')}`, `{? = call f(/* ' */ 'x')}`, `{? = call f('x') /* ; */}`, `{? = call f('x' -- it's<newline>)}`, `{? = call f((select 'x' as "a}b"))}`, `{ /* c */ ? = call f('x')}`. `{? = call f('x')}` returns `x`.
  - fact: `{? = call f /* ( */ ('x')}` fails with `The column index is out of range: 1`, because `s.indexOf('(')` (`:1253`) finds the parenthesis in the comment.
- Reproducer:

  ```java
  con.prepareCall("{? = call f(/* it's */ 'x')}");
  // expected: executes and returns x
  // actual: Malformed function or procedure escape syntax at offset ...
  ```

- Proposed solution: Step over string literals, quoted identifiers, dollar quotes, and comments with the same token skipping the statement parser uses, in the body, in the prefix, and when locating the first `(`.
- Retest: Each call listed in the evidence executes and returns its value; `{? = call f($a$}$a$)}` does too.
- Disposition: follow_up
- Follow-up: not filed

### F24 minor, pre-existing: `Parser.parseSingleQuotes` drops the `E` prefix on a continued literal, so `E'a'<newline>'\''` is rejected as an unterminated string. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:431-441` (outside the diff) · Confidence: high

- Problem: PostgreSQL concatenates literals separated by whitespace with a newline, and the continuation keeps the escape rules of the first part. The driver lexes the second part as a standard literal.
- Evidence:
  - fact: `core/Parser.java:434-439` switches to backslash processing only when the two characters before the quote are `E` and a terminator.
  - fact: Run on PostgreSQL 17 with escape processing off, `select E'a'<newline>'\'?'` returns `a'?`. Through `prepareStatement`, `select E'a'<newline>'\'?' , ?::int` fails with `Unterminated string literal started at position 16`.
  - fact: An updatable query `select id, name, E'a'<newline>'\'(' as z from updateable` fails in the same way before `PgResultSet` sees it.
- Reproducer:

  ```java
  con.prepareStatement("select E'a'\n'\\'?', ?::int").setInt(1, 7); // then executeQuery
  // expected: a'?, 7
  // actual: Unterminated string literal
  ```

- Proposed solution: Carry the escape mode of an `E''` literal across a continuation (whitespace and `--` comments that contain a newline).
- Retest: `select E'a'<newline>'\'?', ?::int` returns `a'?` and 7 with one parameter, also with a `-- c` line between the two parts.
- Disposition: follow_up
- Follow-up: not filed

### F26 minor, pre-existing: A `}` inside a literal or comment ends an `{oj}` or `{escape}` JDBC escape, so `{escape '}'}` fails as an unterminated string. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:1428-1438` (outside the diff) · Confidence: high

- Problem: The same holds for the date and time escapes. After the false terminator the closing quote opens a new literal.
- Evidence:
  - fact: `core/Parser.java:1428-1437`: in every `ESC_*` state except `fn`, the first `}` ends the escape; quotes and comments are not tracked.
  - fact: Run `nativeSQL` at the head: `select 'a}' like 'a}}' {escape '}'}` and `select * from {oj second a left outer join second b on a.name = '}'}` fail with `Unterminated string literal`; `{oj second a /* } */ left outer join second b on a.id = b.id}` yields `select * from second a /*  */ left outer join second b on a.id = b.id}`.
- Reproducer:

  ```java
  con.nativeSQL("select * from x where a like 'a}}' {escape '}'}");
  // expected: ... ESCAPE '}'
  // actual: Unterminated string literal
  ```

- Proposed solution: Skip literals, quoted identifiers, dollar quotes, and comments inside an escape, and end it only at a `}` in SQL code.
- Retest: `nativeSQL` keeps the literal for `{escape '}'}` and for `{oj a left outer join b on a.name = '}'}`, and removes only the escape's own braces.
- Disposition: follow_up
- Follow-up: not filed

### F17 nit, pre-existing: `singleTable` is always true where it is read, so the field and the "not a single table" branch can go (simplicity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2071` · Confidence: high

- Problem: The assignment suggests that multiple tables are detected somewhere, and nothing does.
- Evidence:
  - fact: The only write is `singleTable = true;` at `PgResultSet.java:2071`; the only read is `if (!singleTable)` at line 1861.
  - inference: When `parseQuery()` returns early because `originalQuery` is null, `tableName` stays null and `isUpdateable()` returns before line 1861.
  - fact: The base also assigns `singleTable = true` unconditionally in `parseQuery()`.
- Proposed solution: Remove the field, this assignment, and the `if (!singleTable)` block in `isUpdateable()`.
- Retest: No `singleTable` field remains, or some path assigns it false.
- Disposition: follow_up
- Follow-up: not filed

### F27 nit, pre-existing: The driver's identifier characters are Java's, not the server's, so `$°$` quotes and names such as `returning°` are lexed wrongly. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:937-956` (outside the diff) · Confidence: high

- Problem: PostgreSQL accepts every character from 128 up in identifiers and dollar-quote tags. For those Java rejects, such as `°`, a `?` inside a dollar quote becomes a parameter, `x°$$` opens a dollar quote, and `returning°` is taken as `RETURNING`.
- Evidence:
  - fact: `core/Parser.java:945` and `:955` use `Character.isJavaIdentifierStart` and `isJavaIdentifierPart`; `parseDollarQuotes` (`:492-520`) and keyword detection (`:202-209`) depend on them.
  - fact: Run on PostgreSQL 17: `select $°$ ? $°$, ?::int` with one `setInt` fails with `No value specified for parameter 2.`; `select 1 as x°$$, ?::int as y$$` fails with `The column index is out of range`; `insert into t(v) select 1 as x°returning` with `RETURN_GENERATED_KEYS` returns no key row, while `select 1 as plain` returns one.
- Reproducer:

  ```java
  con.prepareStatement("select $\u00b0$ ? $\u00b0$, ?::int").setInt(1, 7); // then executeQuery
  // expected: ' ? ', 7
  // actual: No value specified for parameter 2.
  ```

- Proposed solution: Treat every character of 128 and above as an identifier start and continuation character.
- Retest: `select $°$ ? $°$, ?::int` takes one parameter, and `insert into t(v) select 1 as x°returning` returns its generated key.
- Disposition: follow_up
- Follow-up: not filed

### F28 nit, pre-existing: `Parser.isSpace` omits vertical tab, so `E'...'` directly after one is lexed as a standard literal. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:892-894` (outside the diff) · Confidence: high

- Problem: PostgreSQL 16 and later treat `\v` as whitespace.
- Evidence:
  - fact: `core/Parser.java:893` lists space, tab, `\n`, `\r`, `\f`; `charTerminatesIdentifier` (`:963-965`) uses it to recognize the `E` prefix.
  - fact: Run on PostgreSQL 17: `prepareStatement("select<VT>E'\'?', ?::int")` fails with `Unterminated string literal started at position 12`; the same with `<FF>` returns `'?` and 7.
- Reproducer:

  ```java
  con.prepareStatement("select\u000bE'\\'?', ?::int");
  // expected: one parameter
  // actual: Unterminated string literal
  ```

- Retest: `select<VT>E'\'?', ?::int` returns `'?` and 7 with one parameter on PostgreSQL 16 or later.
- Disposition: follow_up
- Follow-up: not filed

### F29 nit, pre-existing: `{fn}` escape parsing does not skip comments when it looks for `(` and `}`, so a comment holding either produces broken SQL. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:1463-1478` (outside the diff) · Confidence: high

- Evidence:
  - fact: `core/Parser.java:1444-1450` (`findOpenParenthesis`) and `:1474-1476` scan characters without lexing.
  - fact: Run `nativeSQL`: `select {fn lcase /* ( */ ('A')}` yields `select lcase /*( */ ('A')})`, and `select {fn ucase('a') /* } */}` yields `select upper('a') /*  */}`.
- Reproducer:

  ```java
  con.nativeSQL("select {fn ucase('a') /* } */}");
  // expected: select upper('a') /* } */
  // actual: select upper('a') /*  */}
  ```

- Proposed solution: Skip comments while looking for the opening parenthesis and the closing brace.
- Retest: `nativeSQL` of both inputs in the evidence yields SQL without a stray `}` and with the comment intact.
- Disposition: follow_up
- Follow-up: not filed
