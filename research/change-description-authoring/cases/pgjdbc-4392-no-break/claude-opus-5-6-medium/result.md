A JDBC escape is not recognized when a tab or a newline separates its keyword from its value, so it reaches the server verbatim:

```java
Parser.replaceProcessing("{d\t'1999-01-09'}", true, false)
// -> {d\t'1999-01-09'}
// the server then answers: syntax error at or near "{"
```

The same escape written with a space works. A newline is easy to hit when the SQL is formatted across lines.

The separator can now be any character that `Parser.isSpace` accepts: space, tab, newline, carriage return, or form feed. This is the set the backend scanner treats as whitespace. A brace that does not start an escape is still passed through unchanged, whatever whitespace follows it.

`nonEscapeBraceIsUntouchedWhateverTheWhitespace` pins behavior that already worked: `{obj\t: 1}` and a truncated `{d\t` pass through unchanged.
