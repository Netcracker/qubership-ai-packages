**Commit message**

```text
fix: reject a {fn} escape that has no argument list

A JDBC function escape without parentheses was rewritten into a
different statement instead of being reported:

    select {fn now}           ->  select ow
    select {fn now} from (t)  ->  select now} from(t)

findOpenParenthesis searched to the end of the statement rather than to
the } that closes the escape. When it found no (, escapeFunction skipped
one character, here the n, and copied the rest.

findOpenParenthesis now stops at that }. It skips a delimited
identifier, a line comment, and a block comment whole, because a ( or }
inside one is not part of the escape.

User-visible changes.
A {fn} escape with no ( before its closing } now fails with PSQLException, SQLState 42601: "JDBC escape function name at position {0} in SQL {1} has no argument list. Expected a name followed by parentheses, as in {fn now()}". Up to 42.7.13 it was sent to the server rewritten and could run by accident (select {fn xy} from t became select y from t); add the parentheses.
SQL that ends inside the escape, a quoted name, or a comment before the argument list now fails with PSQLException, SQLState 42601: "Unterminated JDBC escape function call whose name starts at position {0} in SQL {1}. The SQL ends inside the escape, a quoted name, or a comment".
An escape with a ( inside a quoted name or a block comment before its argument list is now translated; for example, {fn "we(ird"()} no longer fails as an unterminated identifier.

Not changed.
A line comment between the name and the argument list still hides the argument list: trimming the name drops the newline that ends the comment.
After the (, the escape is still scanned without regard to its closing }, so select {fn now() still becomes select now() with no error.

This change depends on the parseBlockComment fix in pull request #4363.
parseBlockComment takes /*/ for a complete comment, so without that fix
select 1 /*/ {fn now} */, which used to run, fails with the "has no
argument list" error.
```

**`CHANGELOG.md` entry**, under `[Unreleased]` → `### Fixed`

```markdown
* fix: a JDBC function escape without an argument list, such as `{fn now}`, is now reported as an error instead of being rewritten into a different statement. `select {fn now}` became `select ow`, and the server reported `column "ow" does not exist`. It now fails with SQLState `42601` and `JDBC escape function name at position {0} in SQL {1} has no argument list. Expected a name followed by parentheses, as in {fn now()}`. SQL that ends inside the escape, a quoted name, or a comment before the argument list fails with the same SQLState and `Unterminated JDBC escape function call whose name starts at position {0} in SQL {1}. The SQL ends inside the escape, a quoted name, or a comment`. A `(` inside a quoted name or a block comment before the argument list no longer prevents translation [PR #4374](https://github.com/pgjdbc/pgjdbc/pull/4374). A statement that ran only because the rewritten SQL happened to be valid now fails; add the parentheses to the escape.
```
