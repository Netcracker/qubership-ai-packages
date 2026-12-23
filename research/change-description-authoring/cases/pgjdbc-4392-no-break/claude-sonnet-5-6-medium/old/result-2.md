A JDBC escape was not recognized when a tab or a newline separated its keyword from its value, so it reached the server verbatim. This is easy to hit when SQL is formatted across lines.

```java
Parser.replaceProcessing("{d\t'1999-01-09'}", true, false)
// returns {d\t'1999-01-09'}
// the server then reports: syntax error at or near "{"
```

`SqlParseState.getMatchedPosition` skipped only the space character. It now accepts any character that `Parser.isSpace` accepts as the separator: space, tab, newline, carriage return, or form feed. This is the set that the backend scanner treats as whitespace.

A brace that is not an escape still passes through unchanged, such as `{obj\t: 1}` or a truncated `{d\t`. `nonEscapeBraceIsUntouchedWhateverTheWhitespace` guards this behavior, which `master` already has.
