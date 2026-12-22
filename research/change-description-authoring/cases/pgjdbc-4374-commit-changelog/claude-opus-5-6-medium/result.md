Commit message:

```text
fix: reject a {fn name} escape that has no argument list

A JDBC function escape is written {fn name(arguments)}. Without the
parentheses, the driver rewrites the escape into a different statement
and sends that to the server instead of reporting the mistake:

    select {fn now}           ->  select ow
    select {fn now} from (t)  ->  select now} from(t)

The server then reports an error about SQL the caller never wrote, such
as: column "ow" does not exist.

Parser.findOpenParenthesis searches to the end of the statement rather
than to the } that closes the escape, so it can pick up an unrelated (.
When it finds none, escapeFunction skips one character and copies the
rest, which drops the first letter of the name.

Stop the search at the closing }. A ( or } inside a delimited identifier
or a comment is not part of the escape, so skip those whole: PostgreSQL
accepts both "we}ird" and "we(ird" as names.

This change needs PR #4363 first. parseBlockComment takes /*/ for a
complete comment, so in select 1 /*/ {fn now} */ the escape is processed
as code. The rewritten escape used to stay inside what the server reads
as a comment, and the statement ran. Without PR #4363 it fails with the
"has no argument list" error below.

User-visible changes.
A statement that ran only because of the rewrite now fails with the first error below: select {fn xy} from t used to run as select y from t when the table had a column y.
When no ( precedes the } that closes the escape, the driver throws PSQLException, SQLState 42601: JDBC escape function name at position {0} in SQL {1} has no argument list. Expected a name followed by parentheses, as in {fn now()}
When the SQL ends inside the escape, a quoted name, or a comment before the argument list, the driver throws PSQLException, SQLState 42601: Unterminated JDBC escape function call whose name starts at position {0} in SQL {1}. The SQL ends inside the escape, a quoted name, or a comment
An escape with a ( inside a quoted function name, such as {fn "we(ird"()}, or inside a block comment before the argument list is now translated; the quoted name used to fail as an unterminated identifier.

Not changed.
A line comment between the name and the argument list still hides the argument list: select {fn abs -- c\n (-1)} becomes select abs -- c(-1), because trimming the name drops the newline that ended the comment.
After the (, the escape is still scanned without regard to its own }: select {fn now(} from t becomes select now(} from t), select {fn now() /* } */} becomes select now() /*  */}, and select {fn now() becomes select now() with no error.
```

`CHANGELOG.md`, under `[Unreleased]`, `### Fixed`:

```markdown
* fix: a JDBC function escape without an argument list, such as `{fn now}`, is rejected with `PSQLException`, SQLState `42601`, and the message `JDBC escape function name at position {0} in SQL {1} has no argument list. Expected a name followed by parentheses, as in {fn now()}`. Previously the driver rewrote `select {fn now}` to `select ow`, and the server reported `column "ow" does not exist`. SQL that ends before the argument list, such as `select {fn now`, is rejected with the same SQLState and `Unterminated JDBC escape function call whose name starts at position {0} in SQL {1}. The SQL ends inside the escape, a quoted name, or a comment`. An escape with a `(` inside a quoted function name, such as `{fn "we(ird"()}`, or inside a block comment before the argument list is now translated. A statement that ran only because of the rewrite now fails: `select {fn xy} from t` used to run as `select y from t` when the table had a column `y`. Write the parentheses even when the function takes no arguments: `{fn now()}` [PR #4374](https://github.com/pgjdbc/pgjdbc/pull/4374)
```
