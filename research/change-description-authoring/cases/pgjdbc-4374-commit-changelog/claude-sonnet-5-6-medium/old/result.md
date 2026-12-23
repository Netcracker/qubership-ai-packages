**Commit message**

```text
fix: report a {fn} escape with no argument list instead of rewriting it

A JDBC function escape written without parentheses was rewritten into a
different statement, which then reached the server:

    select {fn now}            ->  select ow
    select {fn now} from (t)   ->  select now} from(t)

The first failed with `column "ow" does not exist`.
findOpenParenthesis searched past the closing `}` to the end of the
statement, and when it found no `(`, escapeFunction skipped one
character and copied the rest.

findOpenParenthesis now stops at the `}`. It skips delimited identifiers,
line comments, and block comments whole, because a `(` or `}` inside one
is not part of the escape.

This change relies on the parseBlockComment fix in PR #4363 and should
not be merged before it. parseBlockComment otherwise takes `/*/` for a
complete comment, so `select 1 /*/ {fn now} */`, which used to run,
fails with the "has no argument list" error.

User-visible changes.
A statement with no `(` before the `}` that closes the escape now fails in the driver with SQLState 42601, `JDBC escape function name at position {0} in SQL {1} has no argument list. Expected a name followed by parentheses, as in {fn now()}`, including one that used to run by accident, such as `select {fn xy} from t` (sent as `select y from t`) on a table with a column `y`.
SQL that ends inside the escape, a quoted name, or a comment before the argument list now fails with SQLState 42601, `Unterminated JDBC escape function call whose name starts at position {0} in SQL {1}. The SQL ends inside the escape, a quoted name, or a comment`, instead of being rewritten without an error.
`{fn "we(ird"()}` is now translated instead of failing as an unterminated identifier.

Not changed.
A line comment between the name and the argument list still hides the argument list: `select {fn abs -- c\n (-1)}` becomes `select abs -- c(-1)`.
After the `(`, the escape is still scanned without regard to its own `}`: `select {fn now(} from t` becomes `select now(} from t)`, `select {fn now() /* } */}` becomes `select now() /*  */}`, and `select {fn now()` becomes `select now()` with no error.
```

**`CHANGELOG.md` entry, under `[Unreleased]` → `### Fixed`**

```markdown
* fix: a JDBC function escape with no argument list, such as `{fn now}`, is now reported instead of being rewritten into a different statement (`select {fn now}` reached the server as `select ow` and failed with `column "ow" does not exist`). The driver throws `PSQLException` with SQLState `42601`: `JDBC escape function name at position {0} in SQL {1} has no argument list. Expected a name followed by parentheses, as in {fn now()}`, or, when the SQL ends inside the escape, a quoted name, or a comment before the argument list, `Unterminated JDBC escape function call whose name starts at position {0} in SQL {1}. The SQL ends inside the escape, a quoted name, or a comment`. A `(` or `}` inside a quoted name or a comment before the argument list is no longer read as part of the escape, so `{fn "we(ird"()}` now works. A malformed escape that happened to run after being rewritten now fails, so add the parentheses [PR #4374](https://github.com/pgjdbc/pgjdbc/pull/4374)
```
