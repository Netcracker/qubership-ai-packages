A JDBC escape was not recognized when a tab or a newline separated its keyword from the value, and it reached the server verbatim:

```java
Parser.replaceProcessing("{d\t'1999-01-09'}", true, false)
// returned {d\t'1999-01-09'}
// the server then fails with: syntax error at or near "{"
```

The same escape written with a space worked, because `SqlParseState.getMatchedPosition` skipped only the space character. SQL formatted across several lines easily puts a newline there.

The separator can now be any run of the characters `Parser.isSpace` accepts: space, tab, newline, carriage return, and form feed. The backend scanner treats the same set as whitespace. A brace that does not open an escape is still left alone, whatever whitespace follows it: `{obj\t: 1}` and a truncated `{d\t` pass through unchanged. `nonEscapeBraceIsUntouchedWhateverTheWhitespace` pins that existing behavior, so it also passes without the fix.
