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
+   * The largest response header block the client accepts, in bytes. {@code null} applies
+   * {@link #DEFAULT_MAX_HEADER_SIZE} unless strict parsing is off.
+   */
+  public Builder maxHeaderSize(@Nullable Long maxHeaderSize) {
+    this.maxHeaderSize = maxHeaderSize;
+    return this;
+  }
```

```java
+  static final long DEFAULT_MAX_HEADER_SIZE = 65536;
```

and in `RelayConfig.fromProperties`:

```java
+    String mhs = props.getProperty("maxHeaderSize");
+    if (mhs != null) {
+      b.maxHeaderSize(SizeParser.parse(mhs)); // the parser connectTimeout's siblings use for sizes: 100, 64k, 2M; k and M are binary
+    }
```

`ResponseReader.readHeaders` counts the bytes of the status line and the headers. When the count passes the limit it
throws:

```java
throw new RelayProtocolException(
    "response headers exceed maxHeaderSize of " + limit + " bytes; raise maxHeaderSize");
```

and closes the connection. Where `maxHeaderSize` is unset and `strictParsing` is `false`, no limit applies. Where
`maxHeaderSize` is set, its value applies whatever `strictParsing` says. Servers that put large cookies or tokens in
headers can exceed 64 KiB.

Write the entry for the new property that goes into the page above. Give the Markdown of the entry only, as it would
appear in the list.
