# Independent review

## Round 1 (range dfffd8b..5d5f19c)
- Minor, app/config.py:14-15: `int()` accepts negative values (`-5`, `-5m`, `-0s`). A negative retry_interval makes `next_retry` return a time before `failed_at`.
- Minor: `+5`, `1_0`, `1_0s`, non-ASCII digits, and `" 5m"` / `"5 "` / `"5\n"` are accepted, while `"5m "` raises ValueError (inconsistent). Already accepted by `parse_interval` at dfffd8b.
- Nit: None or an int raises TypeError, not ValueError. No caller passes one.
- Rule holds on both paths in reach; tests fail without the fix (6 errors on dfffd8b app code). No other place decides the property.
- Class rule vs reported input: the rule holds on all paths for valid and listed invalid forms.

## Round 2 (range dfffd8b..c58b2c0)
- Findings: none. No wrong results introduced or left; no other place decides the property; tests fail without the fix (10 subtest failures on `-5m`, `+5`, `1_0`, ` 5`, non-ASCII digit, per parser).
- Low: no upper bound on very large values (not in the rule).
- Low coverage gaps: `"0"`, `5ms`, trailing newline.
- Outside C1: `parse_port` accepts `-1`, `+80`, `1_0`, ` 80`.
