# Plan
Four classes, one finding each, no check (single member each, no cousins found; slugify is the only slug producer).
- C1 (F1): a slug has a hyphen only between two alphanumerics. Owner: slugify, now emits a hyphen only before the next alphanumeric.
- C2 (F2): a line of width characters fits. wrap compares with <=.
- C3 (F3): minutes are rounded up, minimum 1. reading_minutes uses ceiling division.
- C4 (F4): truncate docstring names the single character U+2026.
No deferrals, no disputes, no tooling change. Single session, no workers.
