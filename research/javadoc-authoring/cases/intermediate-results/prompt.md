Review the Javadoc on the three private methods in these excerpts from different Java 17 projects. Fix what needs
fixing, keeping the comments concise. Return only the three comments above their original methods in one Java block.

```java
/** Returns true on success. */
private boolean publish(Article article) {
    return moderation.offer(article);
}

/** Returns whether the transfer succeeded. */
private boolean transfer(Block block) {
    return socket.write(block) == block.length();
}

/** Returns whether a bookmark was removed. */
private boolean removeBookmark(long id) {
    return bookmarks.remove(id) != null;
}
```

The moderation queue accepts an article if it has space. Its `offer` method returns true on insertion. Editors can
decline queued articles. The socket's `write` returns the number of bytes accepted by its local buffer. Receipts
arrive separately from the peer. The in-memory bookmark map never stores null values.
