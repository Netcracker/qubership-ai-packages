confkitd re-reads `server.conf` on SIGHUP. Add `confkit.reload.restart_needed(old_text, new_text)`, which the
daemon calls with the old and the new text of the file. It returns `True` exactly when the value of `listen` in the
`[server]` section changes, because only a restart moves the socket. A restart that is not needed drops every open
connection, and a missed one leaves the server on the old address.
