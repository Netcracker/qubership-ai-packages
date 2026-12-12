```java
"connectTimeout millis must be 0 (no timeout) or a positive number of milliseconds, got " + millis
```

I kept it to one expression for these reasons:

- **Caller's channel:** `httpkit` is a library, and the exception goes to the caller, who can fix the input. So the message needs no log call and no remedy beyond the input.
- **What it names:** the message names the method and parameter, the rejected value, and the accepted values. It includes the meaning of `0`, so the caller doesn't have to look it up.
- **Number formatting:** string concatenation prints `-5` as `-5`, with no locale digit grouping.