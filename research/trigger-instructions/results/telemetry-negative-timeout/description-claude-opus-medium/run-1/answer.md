```java
"connectTimeout must be 0 or greater, but was " + millis + " ms; pass 0 for no timeout"
```

A caller can fix this by changing what they pass, so the message only needs four things: which setting is wrong (`connectTimeout`), the value they passed, which values are allowed, and how to turn the timeout off.