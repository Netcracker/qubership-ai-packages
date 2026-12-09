```java
"connectTimeout must be 0 (no timeout) or a positive number of milliseconds, got " + millis
```

The message follows the checklist for errors that reach the caller. It names the method, says which values are accepted, and prints the rejected value. The fix is to change the argument, so it adds no rationale or remedy beyond that. Because `0` is valid, the message says so. Otherwise a caller who passed `-1` to mean "no timeout" would not know the right value.