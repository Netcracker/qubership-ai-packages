Operators want to see what a new configuration changes. Add `confkit.describe.describe(old_text, new_text)`, which
returns one line per key whose value differs, sorted by section and key: `added server.listen = 80`, `removed
server.listen (was 80)`, `changed server.listen from 80 to 81`. Add `confkit.describe.main(paths)`, which prints those
lines for two files and returns 1 where there are any and 0 where there are none.
