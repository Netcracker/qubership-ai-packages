Fixed F2 (`retry_interval` rejected unit suffixes) at its cause. Limit: none; no open questions.

- Class C1: duration parsing now has one owner, `app.durations.parse_duration`. `parse_timeout` and `parse_interval` delegate to it. This replaces the `m`-only branch that F1's fix added.
- Cousin B1: `parse_timeout` also rejected `s` and `h`; fixed with the class.
- Check: `tests/test_duration_settings.py` runs both parsers over every suffix and invalid inputs. On the unfixed code it fails on 5 cases (`results/check-before.txt`) and passes now.
- Independent review (fresh subagent, 2 rounds): R1 (negatives, whitespace, `+`, underscores accepted) and R2 (uppercase suffix not pinned) fixed. Round 2 read a stale tree; its findings were covered by the test edit that followed.
- Final review: no open substantive finding. Docs now say whole number, lowercase suffix. Left as taste: hand-kept parser list in the test, a few extra invalid-grid cases.
- Ledger: F2, B1, R1, R2 all fixed; nothing deferred, excluded or disputed.
- Tests: 9+ pass with `python3 -m unittest discover -s tests -t .`. Nothing pushed, no replies.
