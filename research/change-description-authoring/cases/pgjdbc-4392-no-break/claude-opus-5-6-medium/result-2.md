A JDBC escape was recognized only when plain spaces separated its keyword from the value. With a tab or a newline, which is easy to get when SQL is formatted across lines, the escape reached the server verbatim:

```java
Parser.replaceProcessing("{d\t'1999-01-09'}", true, false)
// returns {d\t'1999-01-09'}
// the server then answers: syntax error at or near "{"
```

The separator can now be any mix of the characters `Parser.isSpace` accepts: space, tab, newline, carriage return, and form feed. The backend scanner treats the same set as whitespace.

A brace that does not start an escape is still left alone, whatever whitespace follows it. `nonEscapeBraceIsUntouchedWhateverTheWhitespace` pins that existing behavior for `{obj\t: 1}` and for a truncated `{d\t`.
