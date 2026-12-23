A JDBC escape whose keyword is followed by a tab or a newline, rather than a space, is not recognized and reaches the server verbatim:

```java
Parser.replaceProcessing("{d\t'1999-01-09'}", true, false)
// returns {d\t'1999-01-09'}, and the server rejects it: syntax error at or near "{"
```

`SqlParseState.getMatchedPosition` skips only the plain space character, so recognition depends on which whitespace the caller writes. A newline is easy to hit when SQL is formatted across lines.

The separator can now be any character that `Parser.isSpace` accepts: space, tab, newline, carriage return, or form feed. This is the set that the backend scanner treats as whitespace. A brace that is not an escape is still left unchanged, whatever whitespace follows it.
