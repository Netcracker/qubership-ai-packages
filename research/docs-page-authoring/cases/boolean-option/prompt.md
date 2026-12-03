The reference page `docs/configuration.md` of the Java HTTP client library `relay-client` documents its client
properties. The part of the page around the new entry, as it stands on the branch:

```markdown
## Client properties

Every property below is set on a `RelayConfig` builder or in `relay.properties`, and applies to every request the
client sends. The client reads them once, when `RelayClient.create` is called.

* **`connectTimeout`** (duration, default: `10s`)
  How long the client waits for a TCP connection to open. Accepts `ms`, `s`, and `m` suffixes; a bare number is
  milliseconds. `0` waits forever.
  Past the timeout, the request fails with `RelayConnectException: connect timed out after 10000 ms`.

* **`followRedirects`** (boolean, default: `true`)
  Follows `3xx` responses to the `Location` they name, up to five hops.

* **`gzip`** (boolean, default: `true`)
  Sends `Accept-Encoding: gzip` and decompresses gzip response bodies.

* **`strictParsing`** (boolean, default: `true`)
  Rejects a response whose status line or headers break RFC 9112. Set it to `false` to accept the malformed
  responses some legacy servers send; it also turns off the built-in `maxHeaderSize` limit.

* **`userAgent`** (string, default: `relay-client/<version>`)
  The `User-Agent` header sent with every request.
```

The entries are in alphabetical order. No entry on the page carries a version marker.

The branch adds one property. The diff to `RelayConfig.java`:

```java
+  /**
+   * Whether the client sends {@code Connection: close} on every request, so that no connection is reused.
+   * Default {@code false}.
+   */
+  public Builder disableKeepAlive(boolean disableKeepAlive) {
+    this.disableKeepAlive = disableKeepAlive;
+    return this;
+  }
```

and in `RelayConfig.fromProperties`:

```java
+    b.disableKeepAlive(Boolean.parseBoolean(props.getProperty("disableKeepAlive", "false")));
```

When `disableKeepAlive` is `true`, `HttpExchange` adds `Connection: close` to each request and closes the socket once
the response body is read. No other property reads the field, and the field reads no other property. Any string other
than `true` (case-insensitive) parses as `false`; nothing is rejected.

Write the entry for the new property that goes into the page above. Give the Markdown of the entry only, as it would
appear in the list.
