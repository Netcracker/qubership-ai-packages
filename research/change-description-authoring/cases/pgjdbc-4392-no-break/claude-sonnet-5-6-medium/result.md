A JDBC escape whose keyword is separated from its value by a tab or a newline is not recognized, and reaches the server verbatim. A newline there is easy to hit when the SQL is formatted across lines.

```java
Parser.replaceProcessing("{d\t'1999-01-09'}", true, false)
// -> {d\t'1999-01-09'}      the server then answers: syntax error at or near "{"
```

The cause is that `SqlParseState.getMatchedPosition` skips only the plain space character.

Escapes such as `{d}`, `{ts}`, `{escape}` and `{fn}` are now recognized when the separator is any character `Parser.isSpace` accepts: space, tab, newline, carriage return or form feed, including a mix of them. This is the set the backend scanner treats as whitespace. A brace that is not an escape, such as `{obj\t: 1}` or a truncated `{d\t`, still passes through unchanged.
