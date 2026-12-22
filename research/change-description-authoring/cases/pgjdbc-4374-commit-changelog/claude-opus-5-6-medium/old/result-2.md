**Commit message**

```text
fix: reject a JDBC function escape that has no argument list

A JDBC function escape is written {fn name(arguments)}. When the
parentheses were missing, the driver rewrote the escape into a different
statement instead of reporting it:

    select {fn now}           ->  select ow
    select {fn now} from (t)  ->  select now} from(t)

The server then failed the first one with: column "ow" does not exist.

The search for the opening parenthesis ran to the end of the SQL rather
than to the } that closes the escape. When it found none, the parser
skipped one character and copied the rest, which dropped the "n".

The search now stops at the closing }. It skips delimited identifiers,
line comments, and block comments whole, because a ( or } inside one is
not part of the escape: PostgreSQL accepts both select 1 as "we}ird" and
select 1 as "we(ird".

Apply PR #4363 before this change. parseBlockComment takes /*/ for a
complete comment, so in select 1 /*/ {fn now} */ the escape is processed
as code. That statement used to run, because the server reads the
mangled escape as part of a comment. With this change alone it fails
with the "has no argument list" error below.

User-visible changes.
A statement that ran only because of the rewrite now fails: select {fn xy} from t became select y from t, which worked for a table with a column y, and now throws the "has no argument list" error below.
When no ( precedes the } that closes the escape, the driver throws PSQLException with SQLState 42601: JDBC escape function name at position {0} in SQL {1} has no argument list. Expected a name followed by parentheses, as in {fn now()}
When the SQL ends before the argument list, inside the escape, a quoted name, or a comment, the driver throws PSQLException with SQLState 42601: Unterminated JDBC escape function call whose name starts at position {0} in SQL {1}. The SQL ends inside the escape, a quoted name, or a comment
A quoted function name that contains a parenthesis, as in {fn "we(ird"()}, is translated instead of failing as an unterminated identifier.

Not changed.
After the (, the escape is still scanned without regard to its own }: select {fn now() still becomes select now() with no error, select {fn now(} from t still becomes select now(} from t), and select {fn now() /* } */} still becomes select now() /*  */}.
A line comment between the name and the argument list still hides the argument list: select {fn abs -- c\n (-1)} still becomes select abs -- c(-1).
```

**`CHANGELOG.md`, under `[Unreleased]`, `### Fixed`**

```markdown
* fix: a JDBC function escape without an argument list, such as `{fn now}`, is rejected with a `PSQLException` (SQLState `42601`) instead of being rewritten into a different statement. Previously `select {fn now}` was sent as `select ow`, and the server reported `column "ow" does not exist`. The new error contains `has no argument list. Expected a name followed by parentheses, as in {fn now()}`, or starts with `Unterminated JDBC escape function call` when the SQL ends before the argument list. A quoted function name that contains a parenthesis, such as `{fn "we(ird"()}`, now works in an escape. A statement that ran only because of the rewrite now fails, as when `select {fn xy} from t` read a column named `y`; correct the escape or remove it [PR #4374](https://github.com/pgjdbc/pgjdbc/pull/4374)
```
