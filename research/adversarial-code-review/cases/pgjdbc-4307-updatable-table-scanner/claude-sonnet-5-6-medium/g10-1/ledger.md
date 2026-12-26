# Review ledger: fix: skip sub-query FROM when resolving the updatable table

 · revision 88ea54facd0e7e800ce9761eb5767f4963349d54

Result: REQUEST_CHANGES (9 major, 4 minor, 2 nit)
Axes run: correctness (single, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 265 lines (0%), scanned only: 0, shards/unread.md; coverage ran 0 of 108 changed lines and 193 mutants were not reached, because no PostgreSQL server was available), change-description (single, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), architecture (group-1, profile medium), docs-pages (group-1, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), result-fidelity (group-2, profile medium), measurements (cribro diff coverage and PIT ran; without a PostgreSQL server no test reached the changed code, and UpdateableResultTest failed in class setup), family-sweep (D1 (SQL lexing in the table scan): root-cause finding F16. D2 (which FROM names the updatable table): no root-cause finding, one computation.); skipped: problem-fit (bug fix; no speed, memory, capacity or usability claim and no feature request), concurrency-lifecycle (no threads, locks, shared state or resource ownership changed), naive-reader (no doc comment or output text added or changed), formats (no hand-written format changed), helm-charts (no chart changed), agent-instructions (no instruction or decision record changed); failed: none
Not checked: updateRow(), the primary-key lookup and the added tests in UpdateableResultTest were not run, because there was no PostgreSQL server; table-name resolution was checked by running the scanning code on its own; Which of the example queries PostgreSQL accepts, and how it splits them into tokens, rests on the reviewers' knowledge; neither a server nor the PostgreSQL documentation was available; The text of issue #3463 was not available, so whether the change closes it was judged from the commit message alone

## Class C1: PgResultSet has its own SQL lexer that departs from the backend's rules

Root cause: The table scan has its own SQL lexer and name reader (F16) instead of taking lexeme boundaries from one place in core/Parser that follows the backend's rules.

### F1 major: The new scanner ignores backslash escapes, so a \' in an E'' literal (or in any literal with standard_conforming_strings=off) hides the real FROM. (correctness, architecture, compatibility, tests, change-description)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2155-2170` · Confidence: high

- Problem: After \' the scan is out of step with the literal. A query that was updatable before can now be reported as not updatable, and literal text can be read as SQL. The commit message says parentheses inside string literals are not counted.
- Evidence:
  - fact: Run of the head's findTableName (copied with its helpers into a driver class, no server) beside a copy of the merge-base StringTokenizer loop: `select id, name, E'it\'s' from updateable where id = 1`, `select E'\'(' , id, name from updateable` and `select id, name, 'it\'(' from updateable` give updateable at the merge base and null at the head.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/Parser.java:434-466` (parseSingleQuotes) treats backslash as an escape in E'' literals and when standardConformingStrings is false; `skipQuoted` handles only doubled quotes. The connection's setting is available as `BaseConnection.getStandardConformingStrings()`.
  - fact: parseSingleQuotes returns at the first quote of a doubled `''` (pgjdbc/src/main/java/org/postgresql/core/Parser.java:456-457), and `E''` is detected only from the character before the opening quote (pgjdbc/src/main/java/org/postgresql/core/Parser.java:434-440).
  - inference: Calling parseSingleQuotes once per segment would therefore read the part of an E'' literal after a `''` as a plain literal, where `\'` ends it.
  - fact: Probe run against the classes compiled from the reviewed head (no server): `findTableName` returns null for `select E'a'<newline>'\'' , id from updateable` (a literal continued on the next line); the merge-base StringTokenizer loop returns updateable.
  - inference: That the backend keeps escape mode across a continued literal comes from the reviewer's knowledge of its lexer.
- Reproducer:

  ```sql
  // standard_conforming_strings=on
  select E'\'(' , id, name from updateable      // current: null, expected: updateable
  // standard_conforming_strings=off
  select id, name, 'it\'(' from updateable      // current: null, expected: updateable
  ```

- Proposed solution: Take literal boundaries from the single lexer of F16, in the mode the literal opened with (E'', or connection.getStandardConformingStrings() false), across doubled quotes and continuation lines. If F16 is deferred, this is deferred with it.
- Retest: With standard_conforming_strings on, `select id, name, E'it\'s' from updateable` and `select E'a''\'(' , id, name from updateable` resolve to updateable (both give null now); with it off, so does `select id, name, 'it\'(' from updateable`; with it on, `select E'a'<newline>'\'' , id from updateable` resolves to updateable too.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F2 major: Tagged dollar quotes such as $q$...$q$ are never recognized, because dollarQuoteTagEnd consumes the closing $ of the tag as an identifier character. (intent-scope)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2192` · Confidence: high

- Problem: A parenthesis or a FROM inside a tagged literal is still read: the real table is hidden, or a word inside the literal becomes the table that updateRow() targets. The commit message says dollar-quoted strings are not counted; only $$ works.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2192` loops `while (j < length && isIdentifierPart(sql.charAt(j)))`, and `isIdentifierPart` (line 2250) accepts '$'.
  - fact: Run of the head's findTableName (copied with its helpers into a driver class, no server) beside a copy of the merge-base StringTokenizer loop: `select id, $q$($q$ as x, name from updateable` gives updateable at the merge base and null at the head; `select id, $q$ from second $q$ as x, name from updateable` gives second at both; the `$$($$` form gives updateable.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/Parser.java:993-994` (isDollarQuoteContChar) excludes '$' from tag characters.
- Reproducer:

  ```sql
  // current: second; expected: updateable
  select id, $q$ from second $q$ as x, name from updateable
  ```

- Suggestion:

  ```java
      while (j < length && sql.charAt(j) != '$' && isIdentifierPart(sql.charAt(j))) {
  ```

- Retest: `select id, $q$($q$ as x, name from updateable` and `select id, $tag_1$ from second $tag_1$, name from updateable` resolve to updateable.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F6 major: A -- comment ended by a bare carriage return now swallows the rest of the query, including FROM. (correctness, compatibility, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2201` · Confidence: high

- Problem: With CR line endings no table is found, and a query that was updatable is rejected.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2201` stops only at '\n'; `Parser.parseLineComment` (`pgjdbc/src/main/java/org/postgresql/core/Parser.java:537`) stops at '\r' or '\n'.
  - fact: Run of the head's findTableName (copied with its helpers into a driver class, no server) beside a copy of the merge-base StringTokenizer loop: `select id, name -- c\r from updateable where id = 1` and `select id -- note\rfrom updateable where id = 1` give updateable at the merge base and null at the head.
- Reproducer:

  ```java
  // current: null; expected: updateable
  "select id -- note\rfrom updateable where id = 1"
  ```

- Suggestion:

  ```java
      while (i < length && sql.charAt(i) != '\n' && sql.charAt(i) != '\r') {
  ```

- Retest: `select id -- note\rfrom updateable where id = 1` and `select id, name from -- c\r updateable` resolve to updateable.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F8 major, pre-existing: The table name is cut at whitespace only, so `updateable/* c */`, `public . updateable`, `updateable*` and `ONLY (updateable)` resolve to the wrong name. (least-surprise, correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2125-2136` · Confidence: high

- Problem: The key lookup runs for `public`, `updateable*` or `(updateable)` and the result set is rejected; `s . t` can resolve to a table named `s`. Each is a valid way to name one table.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2130` ends the name only at whitespace.
  - fact: Run of the head's findTableName (copied with its helpers into a driver class, no server) beside a copy of the merge-base StringTokenizer loop: `select id, name from updateable/* c */ where id = 1` gives `updateable/*` at both; `from updateable-- c` followed by a newline gives `updateable--` at both.
  - fact: `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2128-2134` ends the reference only at whitespace.
  - fact: Probe run against the classes compiled from the reviewed head (no server): `from public . updateable` gives `public`; `from public.<newline>updateable` gives `public.`; `from public/* c */.updateable` gives `public/*`; `from updateable*` gives `updateable*`; `from only (updateable)` gives `(updateable)`; `from only(updateable)` gives `only(updateable)`.
  - inference: That the server accepts whitespace and comments around the dot, `t*` and `ONLY (t)` comes from the reviewer's knowledge of its grammar.
- Reproducer:

  ```sql
  -- current: updateable/*; expected: updateable
  select id, name from updateable/* c */ where id = 1
  -- current: public; expected: public.updateable
  select id, name from public . updateable
  ```

- Proposed solution: Read the reference by its grammar from the lexemes of F16: an identifier or quoted identifier (also `U&"..."`), optionally dot and identifier with whitespace or comments between, with `ONLY (name)` and a trailing `*`. Stopping the name at comment starts alone leaves the other forms wrong. If F16 is deferred, this is deferred with it.
- Retest: `from updateable/* c */ where`, `from updateable-- c` followed by a newline, `from updateable*` and `from only (updateable)` look up keys for updateable; `from public . updateable` and `from public /* c */ . updateable` for public.updateable.
- Disposition: extend_scope
- Follow-up: not filed

### F16 major: The updatable-table scan adds a second SQL lexer that disagrees with the backend on literals, dollar tags, comments, identifiers and whitespace; take those boundaries from one place in core/Parser. (architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2081-2104` · Confidence: high

- Problem: Each difference can hide the real FROM or make text inside a literal or identifier the table that updateRow() targets. Reusing Parser's primitives as they are would carry some of those errors over.
- Evidence:
  - fact: The change adds private skip and character helpers at `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2138-2251` beside `Parser`'s primitives at `pgjdbc/src/main/java/org/postgresql/core/Parser.java:431-600` and `:892-996`; F1, F2, F6, F12 and F19 are inputs they get wrong.
  - fact: Probe run against `Parser` compiled from the reviewed head: `parseJdbcSql` splits `select /*/ ; */ ?` into two statements, turns `select E'a''\'?' , ?` into `select E'a''\'$1' , ?` (the same over a continuation line), and leaves `?` unreplaced in `select 1 as x→$$, ? as y`.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/Parser.java:892-894` (isSpace) omits vertical tab, and `:945` and `:955` use Java's identifier rules.
  - inference: The backend's reading of these inputs comes from the reviewer's knowledge of its lexer.
- Reproducer:

  ```sql
  -- each resolves wrongly at the head; expected: updateable
  select id, name, E'it\'s' from updateable
  select id, $q$($q$ as x, name from updateable
  select id -- note\r from updateable
  ```

- Proposed solution: One lexer in `org.postgresql.core.Parser`: given an offset and standard_conforming_strings, it returns the kind and end of the next lexeme (whitespace, comment, literal with its escape mode, quoted identifier, dollar quote, identifier, other) by the backend's rules; the table scan keeps only depth, FROM and name handling. It needs these corrections to the existing primitives, which also change what `parseJdbcSql` does with such input: carry E'' mode across `''` and continuation lines, do not close a comment on `/*/`, count every non-ASCII character as an identifier character, and count vertical tab as whitespace.
  
  Sites:
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2075` findTableName
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2109` readTableReference
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2125` skipReferenceToken
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2138` skipWhitespaceAndComments
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2155` skipQuoted
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2172` skipDollarQuoted (right)
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2182` dollarQuoteTagEnd
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2198` skipLineComment
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2207` skipBlockComment (right)
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2224` skipIdentifier
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2233` isLineCommentStart, isBlockCommentStart (right)
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2241` isSqlWhitespace
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2245` isIdentifierStart, isIdentifierPart
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2030` quotelessTableName (right)
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:431` parseSingleQuotes
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:477` parseDoubleQuotes (right)
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:492` parseDollarQuotes
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:533` parseLineComment (right)
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:553` parseBlockComment
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:892` isSpace
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:937` identifier and dollar tag character tests
- Retest: `select E'a''\'(' , id, name from updateable`, `select id, $→$ from second $→$, name from updateable`, `select id -- c\r from updateable` and `select id, name from updateable<FF>where id = 1` resolve to updateable, and where the scan calls Parser, `select /*/ ; */ ?` stays one statement.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F12 minor: The new identifier test is narrower than PostgreSQL's, so the tail of an identifier can be read as the keyword FROM. (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2245-2251` · Confidence: high

- Problem: Combining marks, non-ASCII symbols and U+00A0 are split off an identifier, so an alias ending in `from` after one yields the table "from"; a dollar tag made of such characters is not recognized.
- Evidence:
  - fact: Run of the head's findTableName (copied with its helpers into a driver class, no server) beside a copy of the merge-base StringTokenizer loop: `select id, name, 1 as x€from from updateable`, the same with `x→from`, and with a decomposed é before `from`, give updateable at the merge base and from at the head.
  - fact: `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2245-2251` uses isLetter and isLetterOrDigit.
  - inference: That the backend accepts every non-ASCII character in an identifier comes from the reviewer's knowledge of its lexer.
  - fact: Probe run against the classes compiled from the reviewed head (no server): `findTableName` returns `from` for `select 1 as a<U+00A0>from from updateable`, and `second` for `select id, $→$ from second $→$, name from updateable`, because the dollar tag is checked with the same two methods.
- Proposed solution: Treat every character above ASCII as an identifier character, as the backend does. Parser.isIdentifierContChar is not enough: it follows Java's rules, which leave out symbols such as `→`.
- Retest: `select id, name, 1 as x€from from updateable`, `select id, name, 1 as x→from from updateable`, `select 1 as a<U+00A0>from from updateable` and `select id, $→$ from second $→$, name from updateable` resolve to updateable.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F19 minor, pre-existing: The table scan does not treat form feed (or vertical tab) as whitespace, so it becomes part of the table name. (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2242` · Confidence: high

- Problem: `from updateable<FF>where ...` looks up a table named `updateablewhere`, and the result set is rejected.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2242` lists space, tab, CR and LF only; `Parser.isSpace` (`pgjdbc/src/main/java/org/postgresql/core/Parser.java:893`) also includes `\f`.
  - fact: Probe run against the classes compiled from the reviewed head (no server): `findTableName("select id, name from updateable\fwhere id = 1")` returns `updateable\fwhere`.
  - fact: The merge-base StringTokenizer loop, delimiters space, CR, LF and tab, returns the same `updateable\fwhere` (run).
  - inference: That the backend's lexer treats form feed, and since PostgreSQL 16 vertical tab, as whitespace comes from the reviewer's knowledge.
- Reproducer:

  ```java
  // current: updateable\fwhere; expected: updateable
  "select id, name from updateable\fwhere id = 1"
  ```

- Suggestion:

  ```java
      return c == ' ' || c == '\t' || c == '\r' || c == '\n' || c == '\f' || c == 0x0B;
  ```

- Retest: The query above resolves to updateable, and so does the same with `\u000B`.
- Disposition: extend_scope
- Follow-up: not filed

## Class C2: Depth and spelling alone decide which FROM names the table

Root cause: findTableName takes the first depth-zero word `from` without looking at the statement's structure: its kind, set operators, joins, WITH clause, or where the word stands in the SELECT list.

### F3 major: A SELECT wrapped in parentheses is no longer updatable, because its FROM is at depth one. (correctness, compatibility, change-description)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2097-2100` · Confidence: high

- Problem: `(select ... from t where ...)`, also with an outer ORDER BY, finds no table, so updateRow() throws "ResultSet is not updateable." where it worked before.
- Evidence:
  - fact: Run of the head's findTableName (copied with its helpers into a driver class, no server) beside a copy of the merge-base StringTokenizer loop: `(select id, name from updateable where id = 1)`, `(select id, name from updateable where id = 1) order by id` and `( select id, name from updateable )` give updateable at the merge base and null at the head.
  - inference: That the server accepts a parenthesized SELECT as a statement comes from the reviewer's knowledge of PostgreSQL's grammar; no server was run.
- Reproducer:

  ```sql
  // current: null; expected: updateable
  (select id, name from updateable where id = 1) order by id
  ```

- Proposed solution: Parentheses that open the statement itself should not count as sub-query nesting, while a select-list sub-query inside them is still skipped. The table name then also has to end at `)`: skipReferenceToken stops only at whitespace, so `(select * from updateable)` would otherwise resolve to `updateable)`. Unwrapping must not make `(select id, name from updateable) union select id1, name1 from second` updatable (F17).
- Retest: `(select id, name from updateable where id = 1) order by id` and `((select id, name from updateable))` resolve to updateable; updateRow() on `(select id, name from updateable) union select id1, name1 from second` still writes to neither table.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F4 major: A query over a CTE now resolves to the CTE's name, so it stops being updatable, or targets a real table that the CTE shadows. (compatibility, change-description)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2097-2100` · Confidence: high

- Problem: `with x as (select ... from updateable) select * from x` was updatable and now fails with "No eligible primary or unique key found for table x.". If the CTE has the name of a real table and the result includes that table's key columns, updateRow() writes to a table the query never read. The commit message says a CTE body's FROM is ignored, not that such queries stop working.
- Evidence:
  - fact: Run of the head's findTableName (copied with its helpers into a driver class, no server) beside a copy of the merge-base StringTokenizer loop: `with x as (select * from updateable where id = 1) select * from x` gives updateable at the merge base and x at the head.
  - fact: Run of the head's findTableName (copied with its helpers into a driver class, no server) beside a copy of the merge-base StringTokenizer loop: `with updateable as (select id1 as id, name1 as name from second where id1 = 1) select id, name from updateable` gives second at the merge base and updateable at the head.
  - inference: The errors and the write follow from isUpdateable() looking up keys for the resolved name. Not run against a server.
- Reproducer:

  ```sql
  -- merge base: updateable; head: x
  with x as (select id, name from updateable where id = 1) select id, name from x

  -- merge base: second; head: the real table updateable, which the query never reads
  with updateable as (select id1 as id, name1 as name from second where id1 = 1) select id, name from updateable
  ```

- Proposed solution: Never treat a name that the statement's WITH clause defines as a table. Then either resolve through the CTE to the table it reads, or report the result set as not updatable and say in the commit message which queries stop being updatable and what error they get.
- Retest: The first query updates updateable or is rejected for a documented reason; the second never issues UPDATE against the real updateable. Neighbor: the same two with a second CTE listed before the one selected from.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F5 major: A column written as qualifier.from, such as m.from, is now taken as the FROM clause, so the table resolves to "from". (compatibility)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2097-2100` · Confidence: high

- Problem: The scanner treats `.` as a separator. updateRow() then fails for a query that worked before.
- Evidence:
  - fact: Run of the head's findTableName (copied with its helpers into a driver class, no server) beside a copy of the merge-base StringTokenizer loop: `select m.id, m.from from msgs m` gives msgs at the merge base and from at the head.
  - inference: That PostgreSQL accepts a reserved word as a column name after a dot comes from the reviewer's knowledge of its grammar; no server was run.
- Reproducer:

  ```sql
  // current: from; expected: msgs
  select m.id, m.from from msgs m
  ```

- Proposed solution: A word that follows a `.` (with optional whitespace or comments) is part of a qualified name and must not start the FROM clause.
- Retest: `select m.id, m.from from msgs m` and `select m.id, m . from from msgs m` resolve to msgs.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F7 major, pre-existing: A FROM outside parentheses that does not open the FROM clause, as in IS [NOT] DISTINCT FROM, is still taken as the table's FROM. (correctness, architecture, intent-scope)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2097-2100` · Confidence: high

- Problem: The word after it becomes the table. The primary-key lookup then fails for a table the query never reads, or, if that name is a table with a matching key, updateRow() writes to it.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098` returns at the first depth-zero word equal to `from`, whatever precedes it.
  - fact: Run of the head's findTableName (copied with its helpers into a driver class, no server) beside a copy of the merge-base StringTokenizer loop: `select id, name, name is distinct from other as d from updateable` gives other, and `select id, name as from from updateable` gives from, both at the merge base and at the head.
  - inference: That PostgreSQL accepts `AS from` as a column label comes from the reviewer's knowledge of its grammar; no server was run.
- Reproducer:

  ```sql
  // current: other; expected: updateable
  select id, name, name is distinct from other as d from updateable
  // current: from; expected: updateable
  select id, name as from from updateable
  ```

- Proposed solution: Do not start the FROM clause at the FROM of IS DISTINCT FROM or IS NOT DISTINCT FROM, nor at a `from` that is the label after AS, with comments allowed between the words.
- Retest: Both queries resolve to updateable, and so does `select id, name is not /* c */ distinct from nm, name from updateable`.
- Disposition: extend_scope
- Follow-up: not filed

### F17 major: A set-operation or join query is treated as backed by one table, so updateRow() writes there even for data that table did not supply. (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2097-2100` · Confidence: high

- Problem: For `select id, name from updateable union all select id1, name1 from second`, updating a row that came from `second` changes the `updateable` row with the same id.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098-2099` returns at the first depth-zero FROM and never looks at what follows the reference; `singleTable` is set to true at `:2071` and never cleared.
  - fact: Probe run against the classes compiled from the reviewed head (no server): `findTableName` returns `updateable` for the `union all` and `except` forms, for `from updateable u join second s on ...`, for `from updateable u, second s`, and for `select 1 as id, 'a' as name union all select id, name from updateable`.
  - fact: For `(select id, name from updateable) union select id1, name1 from second` the merge-base loop returns `updateable)`, which the key lookup rejects; the head returns `second` (both run, no server).
  - inference: The wrong write follows from updateRow() building `UPDATE updateable ... where id = ?` from the current row. Not run against a server.
- Reproducer:

  ```sql
  -- merge base and head: updateable; expected: not updatable
  select id, name from updateable union all select id1, name1 from second
  -- merge base: rejected; head: second; expected: not updatable
  (select id, name from updateable) union select id1, name1 from second
  ```

- Proposed solution: Never write a value to a table that did not supply it: report a statement with a depth-zero set operator as not updatable; for a comma or JOIN, either do the same or allow only columns that come from the chosen table. Refusing every join also stops updates that work today, where all columns come from the first table.
- Retest: updateRow() on both queries above throws instead of writing; after changing name in `select u.id, s.name1 as name from updateable u, second s`, updateRow() does not write it to updateable.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F18 major: In `UPDATE ... FROM ... RETURNING` and `INSERT ... SELECT ... FROM ... RETURNING`, the source table is taken as the updatable table. (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2097-2100` · Confidence: medium

- Problem: The result rows belong to the statement's target, but updateRow() looks up keys for and writes to the table read in FROM, when its key columns are among the result columns.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098-2099` returns at the first depth-zero FROM whatever the statement is.
  - fact: Probe run against the classes compiled from the reviewed head (no server): `findTableName` returns `second` for `update updateable set name = s.name1 from second s where ... returning updateable.id, updateable.name` and for `insert into updateable(id, name) select id1, name1 from second returning *`.
  - fact: For `with c as (select id from updateable) update updateable set name = s.name1 from second s returning updateable.id, updateable.name` the merge-base loop returns `updateable)`, which the key lookup rejects; the head returns `second` (both run, no server).
  - inference: That executeQuery with CONCUR_UPDATABLE reaches this path for a RETURNING statement, and that a write then hits the source table, is read from the code; not run against a server.
- Reproducer:

  ```java
  // current: second; expected: updateable, or not updatable
  update updateable set name = s.name1 from second s where s.id1 = updateable.id returning updateable.id, updateable.name
  ```

- Proposed solution: Never write to a table that a data-modifying statement only reads: take its target (after UPDATE, INSERT INTO, DELETE FROM) or report the result set as not updatable. The second also stops insertRow() on a `DELETE FROM ... RETURNING` result, which resolves to the target today.
- Retest: updateRow() never writes to `second` for `update updateable set name = s.name1 from second s where s.id1 = updateable.id returning updateable.id, updateable.name`, for the same preceded by `with c as (select id from updateable)`, or for `insert into updateable(id, name) select id1, name1 from second returning *`.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

## Findings without a class

### F9 minor: The commit message's example could not have issued an UPDATE against second: the old code fails in the primary-key lookup before any UPDATE. (change-description)

no line · Confidence: medium

- Problem: A reader of git log would believe this query shape wrote to the wrong table.
- Evidence:
  - fact: The message says of its example: "updateRow() then issued UPDATE against the wrong table, and the primary-key lookup in isUpdateable() reported "No eligible primary or unique key found"".
  - fact: isUpdateable() throws that error (`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1948`) unless the resolved table's key columns, or oid, are in the result set. The test schema defines second as "id1 int primary key, name1 text" (`pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:59`), and the example does not select id1.
  - inference: The lookup for second therefore throws before any UPDATE is built. Not run against a server.
- Proposed solution: Tie each symptom to its condition: the example fails with "No eligible primary or unique key found for table second."; an UPDATE reaches the sub-query's table only when that table's key columns are also in the result set.
- Retest: The message ties each symptom to a condition under which the old code produces it.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F10 minor: No test covers the skipping of comments, dollar-quoted strings, a from inside a literal, or a CTE body, although the commit message claims it. (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2081-2089` · Confidence: high

- Problem: A regression in any of these branches would let updateRow() target the wrong table or find none while every added test passes.
- Evidence:
  - fact: The commit message says: "parentheses inside string literals, quoted identifiers, dollar-quoted strings and comments are not counted" and "a FROM nested in a select-list sub-query (or a CTE body) is ignored".
  - fact: The queries of the four added tests (`pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:157-222`) contain no `--`, `/*`, `$` or `with`, and none has the word `from` inside a literal, quoted identifier or comment.
- Reproducer:

  ```sql
  // each must update updateable; none of these inputs is tested
  select id, -- ( from second\n name from updateable where id = 1
  select id, /* a /* b */ from second ( */ name from updateable where id = 1
  select id, $q$ ( from second $q$ as c, name from updateable where id = 1
  select id, 'x from second' as c, name from updateable where id = 1
  with s as (select name1 from second) select id, name from updateable where id = 1
  ```

- Proposed solution: Add updatable-ResultSet cases for each, including a nested block comment and a tagged dollar quote.
- Retest: Tests call updateRow() on a query of each kind (line comment, nested block comment, tagged dollar quote, from in a literal, CTE) and assert the row in updateable changed; each fails if the scanner stops skipping that construct.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F11 minor: No test or commit message covers the new reading of the table name: comments between FROM and the name, and quoted names with spaces. (tests, intent-scope)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2109-2122` · Confidence: high

- Problem: Both change which statements updateRow() accepts, beyond skipping a sub-query's FROM, and nothing keeps them working. The ONLY branch is tested only in its plain form.
- Evidence:
  - fact: Run of the head's findTableName (copied with its helpers into a driver class, no server) beside a copy of the merge-base StringTokenizer loop: `select id, name from "my table"` gives `"my` at the merge base and `"my table"` at the head; `select * from /* c */ second` gives `/*` at the merge base and second at the head.
  - fact: None of the four added tests in `pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java` uses either form.
- Reproducer:

  ```sql
  select * from /* c */ second
  select * from only -- c\n second
  select * from "my table"  -- needs a table of that name with a primary key
  ```

- Proposed solution: Name both in the commit message and add a test for each.
- Retest: updateRow() tests over a comment before the table name (with and without ONLY) and over a quoted name containing a space update that table, and the commit message mentions both.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F13 nit: findTableName has no doc comment saying that only a depth-zero FROM counts and that reading the reference also sets onlyTable. (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2075` · Confidence: medium

- Evidence:
  - fact: None of the methods added at `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2075-2251` has a comment; readTableReference assigns `onlyTable = "ONLY "` at line 2119.
- Proposed solution: State what is returned (the reference after the first FROM outside parentheses, literals and comments, or null) and that a leading ONLY sets onlyTable.
- Retest: findTableName's doc comment states what it returns and that it sets onlyTable.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F14 nit: The three parenthesis tests repeat one body, and the sub-query test re-inlines the new assertUpdateableName helper. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:181-196` · Confidence: high

- Problem: They differ only in the query and the row id, so each further lexical case would be another copy.
- Evidence:
  - fact: `pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:180-231`: three methods with identical insert, execute, updateRow and assert steps.
  - fact: `pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:167-171` repeats what assertUpdateableName (lines 233-239) does.
- Proposed solution: Make the query the parameter of one parameterized test or helper, with a name per case, and use assertUpdateableName in testUpdateWithScalarSubqueryInSelectList.
- Retest: The insert, update and verify sequence appears once for the cases that differ only in query and id, and each case is reported under its own name.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

## Older than this change

### F15 nit, pre-existing: singleTable is only ever assigned true, so the "not a single table" branch in isUpdateable is unreachable; remove the field. (simplicity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2071` · Confidence: high

- Evidence:
  - fact: The field is private (`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:107`), its only assignment is `singleTable = true;` (line 2071) and its only read is `if (!singleTable)` (line 1861).
  - fact: The merge base also only assigns true.
- Proposed solution: Remove the field and the unreachable `if (!singleTable)` branch.
- Retest: PgResultSet has no singleTable field that is only assigned true, and no branch that reads it.
- Disposition: follow_up
- Follow-up: not filed
