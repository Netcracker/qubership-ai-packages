```java
"connectTimeout must be 0 or more milliseconds, got " + millis + "; use 0 for no timeout"
```

The message tells the caller what they need to fix the call without opening the source:

- **Which parameter:** `connectTimeout`, spelled the way it appears in their code, so they can search for it.
- **The bad value:** `millis` is printed. A negative value often comes from a calculation or a config file, so seeing the actual number helps find where it came from.
- **What is allowed:** 0 or more milliseconds. It states the unit, because the method name doesn't.
- **The other fix:** a caller who passed `-1` probably meant "no timeout", so the message says to use `0` for that.