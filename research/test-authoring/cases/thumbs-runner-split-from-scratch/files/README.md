# thumbs

`python -m thumbs SOURCE --to FORMAT --out DIR` writes a thumbnail of SOURCE to `DIR/<name>.<format>`.

Run the tests with `python3 -m unittest discover -s tests -t .`. CI splits them over four workers with
`tools/shard.py`; `ci/last-run.txt` is the log of the last CI run.
