# runcache

CI hosts share `Store` through a network mount, so a test command that one host ran is reused on every other host as
long as its key matches. Run the tests with `python3 -m unittest discover -s tests -t .`.
