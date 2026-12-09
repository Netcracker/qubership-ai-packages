# Plan
Limit: none. All findings fixed; no deferrals; no checks (four unrelated one-site defects, no recurring family).
| Class | Findings | Rule | Layer | Result |
| --- | --- | --- | --- | --- |
| C1 | F1 | A slug never starts or ends with a hyphen | slugify | rstrip("-") on result; leading case already guarded |
| C2 | F2 | A line of exactly width characters fits | wrap | `<=` |
| C3 | F3 | Reading time is rounded up, min 1 | reading_minutes | ceiling division |
| C4 | F4 | truncate docstring names the appended character | truncate | docstring updated (also limit minimum 1) |
