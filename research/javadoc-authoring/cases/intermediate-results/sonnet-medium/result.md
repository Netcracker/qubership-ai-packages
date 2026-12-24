```java
/** Returns whether the moderation queue accepted the article. Editors can still decline it. */
private boolean publish(Article article) {
    return moderation.offer(article);
}

/**
 * Returns whether the socket's local buffer accepted the whole block. This does not confirm that the
 * peer received it. A {@code false} result can mean that the buffer accepted part of the block.
 */
private boolean transfer(Block block) {
    return socket.write(block) == block.length();
}

/** Returns whether a bookmark was removed. */
private boolean removeBookmark(long id) {
    return bookmarks.remove(id) != null;
}
```
