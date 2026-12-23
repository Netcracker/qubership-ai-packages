**Commit message**

```text
fix: report a {fn} escape that has no argument list

A JDBC function escape is written {fn name(arguments)}. Without the
parentheses, the driver rewrites it into a different statement instead
of reporting it:

    select {fn now}           ->  select ow
    select {fn now} from (t)  ->  select now} from(t)

The server then fails on the rewritten SQL, for example with
column "ow" does not exist. findOpenParenthesis searches to the end of
the statement rather than to the } that closes the escape. When it finds
no (, escapeFunction skips one character and copies the rest.

Stop the search at that }, and skip delimited identifiers, line comments
and block comments whole, because a ( or } inside one is not part of the
escape. PostgreSQL accepts both "we}ird" and "we(ird" as names.

This change depends on PR #4363. parseBlockComment takes /*/ for a
complete comment, so without that fix the escape in
select 1 /*/ {fn now} */ is processed as code, and the statement, which
used to run, fails with the "has no argument list" error.

User-visible changes.
An escape with no ( before its closing } throws PSQLException, SQLState 42601, even where the rewritten SQL used to run (select {fn xy} from t became select y from t): "JDBC escape function name at position {0} in SQL {1} has no argument list. Expected a name followed by parentheses, as in {fn now()}"
SQL that ends inside the escape, a quoted name, or a comment before the argument list throws PSQLException, SQLState 42601, instead of being rewritten: "Unterminated JDBC escape function call whose name starts at position {0} in SQL {1}. The SQL ends inside the escape, a quoted name, or a comment"
{fn "we(ird"()} is translated instead of failing as an unterminated identifier.

Not changed.
A line comment between the name and the argument list still hides the list: select {fn abs -- c\n (-1)} becomes select abs -- c(-1).
After the (, the escape is still scanned without regard to its own }, so select {fn now() is still accepted and becomes select now().
```

**`CHANGELOG.md` entry, under `[Unreleased]` → `### Fixed`**

```markdown
* fix: a JDBC function escape with no argument list, such as `{fn now}`, is now reported as an error instead of being rewritten into a different statement (`select {fn now}` became `select ow`, and the server reported `column "ow" does not exist`). The driver throws `PSQLException` with SQLState `42601` and `JDBC escape function name at position {0} in SQL {1} has no argument list. Expected a name followed by parentheses, as in {fn now()}`. If the SQL ends inside the escape, a quoted name, or a comment before the argument list, the message is `Unterminated JDBC escape function call whose name starts at position {0} in SQL {1}. The SQL ends inside the escape, a quoted name, or a comment`. A `(` or `}` inside a quoted name or comment is no longer taken as part of the escape while the driver looks for the argument list, so `{fn "we(ird"()}` now works. A malformed escape that used to run by accident now fails: write the function name followed by parentheses [PR #4374](https://github.com/pgjdbc/pgjdbc/pull/4374)
```
