# Independent review

## Round 1 (ee041b0, vs HEAD~1)
- Medium: `parse_duration` accepts negatives (`-5m` gives -300; new for `parse_interval`).
- Low-medium: stray whitespace accepted or rejected inconsistently (`5 m`, ` 5m` accepted, `5m ` rejected, `5\n` returns 5).
- Low: `1_0m`, non-ASCII digits, `+5` accepted.
- Low: non-str input raises TypeError, not ValueError.
- Proposal: validate with `re.fullmatch(r"\d+[smh]?", value, re.ASCII)`; add cases for the malformed forms. The owner test is weak (docstring wording, first line only).
- Rule held on all paths for valid input; tests fail without the fix; no place decides the property outside the owner.

## Round 2 (a4b646c..a05e0a2)
No wrong results introduced or left. Rule holds on all paths. Proposals only: owner test is a weak guard (docstring wording, `app/*.py` only, ignores async defs); malformed input for the two settings is tested only through `parse_duration`; add `٥m` to the accepted-forms test.
