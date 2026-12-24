```java
/** Returns whether the moderation queue accepted the article. Editors can still decline it. */
private boolean publish(Article article) {
    return moderation.offer(article);
}

/**
 * Returns whether the socket's local buffer accepted the whole block. Receipts from the peer arrive
 * separately.
 */
private boolean transfer(Block block) {
    return socket.write(block) == block.length();
}

/** Returns whether a bookmark was removed. */
private boolean removeBookmark(long id) {
    return bookmarks.remove(id) != null;
}
```
