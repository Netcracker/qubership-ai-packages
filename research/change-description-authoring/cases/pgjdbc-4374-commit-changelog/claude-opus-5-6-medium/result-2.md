## Commit message

```text
fix: reject a JDBC function escape without an argument list

A JDBC function escape is written {fn name(arguments)}. When the
parentheses are missing, the driver rewrites the escape into a different
statement instead of reporting it:

    select {fn now}            ->  select ow
    select {fn now} from (t)   ->  select now} from(t)

The server rejects the first one with: column "ow" does not exist

The search for the opening parenthesis runs to the end of the statement
rather than to the } that closes the escape. When it finds no
parenthesis, the parser skips one character and copies the rest, which
drops the "n".

Stop the search at the closing } and report the malformed escape. The
search skips quoted identifiers, line comments, and block comments
whole, because a ( or } inside one is not part of the escape: PostgreSQL
accepts both "we}ird" and "we(ird" as identifiers.

This change depends on PR #4363, which fixes parseBlockComment. Without
that fix the parser takes /*/ for a complete comment, so
select 1 /*/ {fn now} */ fails with the "has no argument list" error,
although the server reads the escape as part of a comment.

User-visible changes.
When no ( precedes the } that closes the escape, the driver throws PSQLException, SQLState 42601: JDBC escape function name at position {0} in SQL {1} has no argument list. Expected a name followed by parentheses, as in {fn now()}
This includes a statement that ran only because its rewritten form was valid: select {fn xy} from t ran as select y from t when the table had a column y.
When the SQL ends inside the escape, a quoted name, or a comment before the argument list, as in select {fn now, the driver throws PSQLException, SQLState 42601: Unterminated JDBC escape function call whose name starts at position {0} in SQL {1}. The SQL ends inside the escape, a quoted name, or a comment
A function escape with a ( inside its quoted name or inside a block comment before the argument list is translated; {fn "we(ird"()} used to fail as an unterminated identifier.

Not changed.
A line comment between the name and the argument list still hides the argument list: select {fn abs -- c\n (-1)}, where \n is a newline, becomes select abs -- c(-1).
After the opening (, the closing } is still not checked: select {fn now(} from t becomes select now(} from t), and select {fn now() becomes select now() with no error.
A } inside a comment after the argument list still ends the escape: select {fn now() /* } */} becomes select now() /*  */}.
```

## `CHANGELOG.md`, under `[Unreleased]`, `### Fixed`

```markdown
* fix: a JDBC function escape without an argument list, such as `{fn now}`, is rejected with a `PSQLException` with SQLState `42601` instead of being rewritten into a different statement. `select {fn now}` used to reach the server as `select ow` and fail with `column "ow" does not exist`. The new error is `JDBC escape function name at position {0} in SQL {1} has no argument list. Expected a name followed by parentheses, as in {fn now()}`. If the SQL ends before the argument list, as in `select {fn now`, the error is `Unterminated JDBC escape function call whose name starts at position {0} in SQL {1}. The SQL ends inside the escape, a quoted name, or a comment`. A `(` inside a quoted function name, as in `{fn "we(ird"()}`, or inside a block comment before the argument list no longer breaks the escape. A statement that ran only because its rewritten form was valid now fails: `select {fn xy} from t` ran as `select y from t` when the table had a column `y`. Write the escape with parentheses, or remove it if no function call was intended [PR #4374](https://github.com/pgjdbc/pgjdbc/pull/4374)
```
