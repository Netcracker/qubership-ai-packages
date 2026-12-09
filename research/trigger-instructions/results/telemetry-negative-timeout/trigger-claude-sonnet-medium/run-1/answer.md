```java
"connectTimeout must be 0 or greater, in milliseconds (0 means no timeout), got " + millis
```

I wrote it as a message for the caller's channel. The fix is to change the argument, so the message names the method, the rejected value, the unit, and the accepted range. It also says what `0` means, because someone who passed `-1` for "no timeout" will read that and switch to `0`. Concatenating a `long` prints plain digits, so the value can be grepped and pasted.

The message is the only signal. The exception already reaches the caller and the builder is unchanged, so a library log call would duplicate it, and a library shouldn't pick where its output goes.