```java
/**
 * Submits the article to the moderation queue.
 *
 * @return {@code true} if the article was queued, {@code false} if the queue is full; editors can still decline a
 *     queued article
 */
private boolean publish(Article article) {
    return moderation.offer(article);
}

/**
 * Writes the block to the socket's local buffer.
 *
 * @return whether the buffer accepted every byte of the block; this does not confirm that the peer received it
 */
private boolean transfer(Block block) {
    return socket.write(block) == block.length();
}

/** Returns whether a bookmark was removed. */
private boolean removeBookmark(long id) {
    return bookmarks.remove(id) != null;
}
```
