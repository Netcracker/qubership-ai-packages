# Plan
Merge bar: none asked; every finding blocks, all fixed. No check built: four classes, one member each, no recurring family.
- C1 (F1): rule: a slug has a hyphen only between two alphanumerics. Owner: slugify; a pending-separator flag replaces emit-then-strip. Tests: trailing, leading/repeated, no alphanumerics.
- C2 (F2): rule: a line of exactly width characters fits. Owner: wrap comparison. Tests: width, width+1 over.
- C3 (F3): rule: partial minutes round up, minimum 1. Owner: reading_minutes. Tests: 0,1,200,201 and 300 words.
- C4 (F4): rule: truncate docstring names the appended character. Comment only. Cousins searched: no other doc mentions "...".
Workers: none.
