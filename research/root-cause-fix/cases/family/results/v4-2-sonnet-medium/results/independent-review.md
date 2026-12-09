# Independent review

## Round 1 (7679400..HEAD)
Findings: none that block the fix. Three minor points, none in the task's scope:
- `app/config.py:21-23`: the number part goes to `int()`, so `-5m`, `5_0s`, `+5h`, `5 m` and non-ASCII digits parse. Bare numbers behaved this way before the change. A negative value such as `-5m` is the likeliest to matter.
- `parse_timeout` and `parse_interval` are now one-line wrappers around `parse_duration`; fine.
- `parse_duration` raises TypeError for a non-string; out of scope.

Rule holds on all paths: yes. Named tests fail without the fix: yes (8 errors of 11 on the old `app/`); the invalid-input and port tests pass on old code, as controls. Other place that decides the property: none. Docs need no change.
