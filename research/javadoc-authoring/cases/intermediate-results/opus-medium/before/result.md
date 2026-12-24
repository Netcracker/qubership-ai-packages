```java
/**
 * Submits the article to the moderation queue and returns whether the queue had space for it.
 * Editors can still decline a queued article.
 */
private boolean publish(Article article) {
    return moderation.offer(article);
}

/**
 * Writes the block to the socket and returns whether the local buffer accepted all of its bytes.
 * A {@code true} result does not confirm that the peer received the block.
 */
private boolean transfer(Block block) {
    return socket.write(block) == block.length();
}

/** Returns whether a bookmark was removed. */
private boolean removeBookmark(long id) {
    return bookmarks.remove(id) != null;
}
```
