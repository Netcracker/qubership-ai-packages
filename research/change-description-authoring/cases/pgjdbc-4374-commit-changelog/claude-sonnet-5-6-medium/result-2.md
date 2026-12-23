**Commit message**

```text
fix: reject a {fn} escape without parentheses instead of rewriting it

A JDBC function escape is written {fn name(arguments)}. Without the
parentheses, the driver rewrites it into a different statement instead
of reporting it:

    select {fn now}           ->  select ow
    select {fn now} from (t)  ->  select now} from(t)

For the first statement, the server reports: column "ow" does not exist

findOpenParenthesis searches to the end of the statement rather than to
the } that closes the escape. When it finds no (, escapeFunction skips
one character and copies the rest, which drops the n.

findOpenParenthesis now stops at that }. It skips a delimited
identifier, a line comment, and a block comment whole, because a ( or }
inside one is not part of the escape.

This change needs PR #4363 first. parseBlockComment takes /*/ for a
complete comment, so the driver processes the escape in
select 1 /*/ {fn now} */ as code. That statement runs without this
change, and with this change alone it fails with the "has no argument
list" error. PR #4363 fixes parseBlockComment.

User-visible changes.
An escape with no ( before its closing } now fails with SQLState 42601 (PSQLException), even where the rewritten SQL used to run, as when select {fn xy} from t became select y from t for a table with a column y; add the parentheses: JDBC escape function name at position {0} in SQL {1} has no argument list. Expected a name followed by parentheses, as in {fn now()}
SQL that ends inside the escape, a quoted name, or a comment before the argument list now fails with SQLState 42601 (PSQLException) instead of being rewritten without an error: Unterminated JDBC escape function call whose name starts at position {0} in SQL {1}. The SQL ends inside the escape, a quoted name, or a comment
A ( inside a quoted name, as in {fn "we(ird"()}, or inside a block comment is no longer taken for the start of the argument list.

Not changed.
A line comment between the name and the argument list still hides the argument list: select {fn abs -- c\n (-1)} becomes select abs -- c(-1).
After the (, the escape is still scanned without regard to its own }: select {fn now(} from t becomes select now(} from t), select {fn now() /* } */} becomes select now() /*  */}, and select {fn now() becomes select now() with no error.
```

**`CHANGELOG.md` entry**

```markdown
### Fixed

* **Breaking:** fix: a JDBC `{fn}` escape with no argument list is now reported as an error instead of being rewritten into a different statement. `select {fn now}` became `select ow`, and the server reported `column "ow" does not exist`. The driver now throws `PSQLException` with SQLState `42601`: `JDBC escape function name at position {0} in SQL {1} has no argument list. Expected a name followed by parentheses, as in {fn now()}`. SQL that ends inside the escape, a quoted name, or a comment before the argument list gets the same SQLState: `Unterminated JDBC escape function call whose name starts at position {0} in SQL {1}. The SQL ends inside the escape, a quoted name, or a comment`. A `(` inside a quoted name or a block comment is also no longer taken for the start of the argument list, so `{fn "we(ird"()}` no longer fails as an unterminated identifier [PR #4374](https://github.com/pgjdbc/pgjdbc/pull/4374). Some statements that used to run now fail, such as `select {fn xy} from t`, which became `select y from t` for a table with a column `y`. Add the parentheses to a `{fn}` escape that lacks them, and close any escape, quoted name, or comment that is left open.
```
