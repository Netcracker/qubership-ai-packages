**Commit message**

```text
fix: reject {fn name} escapes that have no argument list

A JDBC function escape is written {fn name(arguments)}. When the
parentheses were missing, the driver rewrote the escape into a different
statement instead of reporting it:

    select {fn now}            ->  select ow
    select {fn now} from (t)   ->  select now} from(t)

The server then rejected the first one with: column "ow" does not exist.

The search for the opening parenthesis ran to the end of the statement
rather than to the } that closes the escape. When it found no
parenthesis, the parser skipped one character and copied the rest, which
dropped the first letter of the name.

The search now stops at the closing }. It skips delimited identifiers,
line comments, and block comments whole, because a ( or } inside one is
not part of the escape: PostgreSQL accepts both select 1 as "we}ird" and
select 1 as "we(ird".

Backports need PR #4363 first. Without it, parseBlockComment takes /*/
for a complete comment, so select 1 /*/ {fn now} */, which used to run,
fails with the "has no argument list" error.

User-visible changes.
When no ( precedes the } that closes the escape, the driver throws PSQLException with SQLState 42601 and the message "JDBC escape function name at position {0} in SQL {1} has no argument list. Expected a name followed by parentheses, as in {fn now()}". This includes statements that ran by accident: select {fn xy} from t became select y from t, which worked if t had a column y.
When the SQL ends inside the escape, a quoted name, or a comment before the argument list, the driver throws PSQLException with SQLState 42601 and the message "Unterminated JDBC escape function call whose name starts at position {0} in SQL {1}. The SQL ends inside the escape, a quoted name, or a comment". Such SQL used to be rewritten without an error: select {fn now became select ow.
A function name that contains a parenthesis, as in {fn "we(ird"()}, is translated instead of failing as an unterminated identifier.

Not changed.
After the opening parenthesis, the escape is still scanned without regard to its own }: select {fn now() becomes select now() with no error, and select {fn now(} from t becomes select now(} from t).
A line comment between the name and the argument list still hides the argument list: select {fn abs -- c\n (-1)} becomes select abs -- c(-1).
```

**`CHANGELOG.md`**, under `[Unreleased]`

```markdown
### Fixed

* fix: a JDBC function escape without an argument list, such as `{fn now}`, is reported as `PSQLException` with SQLState `42601` instead of being rewritten into a different statement. Previously `select {fn now}` was sent as `select ow`, and the server reported that column `ow` does not exist. The new message is `JDBC escape function name at position {0} in SQL {1} has no argument list. Expected a name followed by parentheses, as in {fn now()}`. SQL that ends before the argument list, such as `select {fn now`, fails with the same SQLState and `Unterminated JDBC escape function call whose name starts at position {0} in SQL {1}. The SQL ends inside the escape, a quoted name, or a comment`. A quoted function name that contains a parenthesis, as in `{fn "we(ird"()}`, is now translated instead of failing as an unterminated identifier [PR #4374](https://github.com/pgjdbc/pgjdbc/pull/4374). A statement that ran only by accident after the rewrite now fails: `select {fn xy} from t` used to run as `select y from t` when `t` had a column `y`. Write function escapes with parentheses, as in `{fn now()}`
```
