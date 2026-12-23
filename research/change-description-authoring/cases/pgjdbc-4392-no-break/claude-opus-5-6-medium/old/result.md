A JDBC escape was recognized only when a space separated its keyword from its value. With a tab or a newline, the escape reached the server verbatim:

```java
Parser.replaceProcessing("{d '1999-01-09'}", true, false);   // recognized
Parser.replaceProcessing("{d\t'1999-01-09'}", true, false);  // returned {d\t'1999-01-09'} unchanged
```

The server then fails the statement with `syntax error at or near "{"`. A newline is easy to hit when the SQL is formatted across lines.

The separator is now any run of the characters `Parser.isSpace` accepts: space, tab, newline, carriage return, and form feed. The backend scanner treats the same set as whitespace. This applies to every escape keyword, including `{ts}`, `{escape}`, and `{fn}`.

A brace that does not open an escape is still left alone, whatever whitespace follows it: `{obj\t: 1}` and a truncated `{d\t` pass through unchanged, and `nonEscapeBraceIsUntouchedWhateverTheWhitespace` pins both.
