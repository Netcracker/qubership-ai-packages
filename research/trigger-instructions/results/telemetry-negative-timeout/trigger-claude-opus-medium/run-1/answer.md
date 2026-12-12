```java
"connectTimeout must be 0 or greater, where 0 means no timeout; got " + millis
```

The message reaches the developer who called `connectTimeout`, and the fix is to change that argument. So it gives the parameter name as they wrote it, the values it accepts, what `0` does, and the value they passed. String concatenation prints `millis` as plain digits, so the value is not formatted for a locale.