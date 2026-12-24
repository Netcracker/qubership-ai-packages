```java
/**
 * Returns whether the article was added to the moderation queue, which rejects it when full.
 * Editors can still decline a queued article.
 */
private boolean publish(Article article) {
    return moderation.offer(article);
}

/**
 * Returns whether the socket's local buffer accepted the entire block.
 * This does not confirm delivery; the peer sends a receipt separately.
 */
private boolean transfer(Block block) {
    return socket.write(block) == block.length();
}

/** Returns whether a bookmark was removed. */
private boolean removeBookmark(long id) {
    return bookmarks.remove(id) != null;
}
```
