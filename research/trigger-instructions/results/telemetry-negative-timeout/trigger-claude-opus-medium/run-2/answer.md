```java
"connectTimeout must be 0 (no timeout) or a positive number of milliseconds, got " + millis
```

For example, `connectTimeout(-5000)` produces `connectTimeout must be 0 (no timeout) or a positive number of milliseconds, got -5000`.

- **What it names:** the method the caller used, the value they passed, and the values the method accepts. That is enough to fix the call without reading the source.
- **Why it mentions `0`:** a developer whose negative value was meant as "no timeout" learns that `0` does that.
- **Why plain concatenation:** it prints the number as bare digits (`-5000`). A locale-aware formatter could print it with grouping, such as `-5,000`, which no longer matches the code when someone searches for it.
- **What it leaves out:** a log call. The exception already reaches the caller, so logging it too would report the same error twice. It also doesn't say the builder is unchanged, because that is the expected result of a rejected argument.