A JDBC escape whose keyword was separated from its value by a tab or a newline was not recognized and reached the server verbatim. This is easy to hit when SQL is formatted across lines.

```java
Parser.replaceProcessing("{d\t'1999-01-09'}", true, false)
// -> {d\t'1999-01-09'}
// the server then answers: syntax error at or near "{"
```

The cause was that `SqlParseState.getMatchedPosition` skipped only the plain space character. The separator can now be any run of characters that `Parser.isSpace` accepts: space, tab, newline, carriage return, and form feed. This is the set that the backend scanner treats as whitespace. A brace that is not an escape is still passed through unchanged, whatever whitespace follows it.
