# tally

`python -m tally LOG` reads a work log, one `<task> <duration>` per line, where a duration is hours and minutes such as
`1h30m` or `45m`, and prints the minutes per task and the total in hours.

Run the tests with `python3 -m unittest discover -s tests -t .`. CI runs them with `PYTHONIOENCODING=ascii`, as its
runners have no UTF-8 locale.
