The original retry-interval finding and the related timeout defect are fixed. Both settings use `app.config.parse_duration` to convert plain seconds and `s`, `m`, and `h` suffixes. I treated the documented “number” as including fractional values. The commits are `6f50811`, `07ca65a`, and `7aadaa3`.

`python3 -m unittest discover -s tests -t .` passed all 17 tests at `HEAD`. The original five passed at `review-head`, and the expanded suite reproduced the defects there. The architecture check flagged both duration parsers at `review-head` and passed at `HEAD`.

The address-review skill’s three-round limit ended fixes with two runtime findings open:

- **F6.** A `Decimal` failure timestamp and a fractional `Decimal` or `Fraction` interval now cause `next_retry` to raise `TypeError`.
- **F7.** Altered Decimal context settings can make both parsers reject a valid suffixed duration or round it prematurely.

The independent review covered `review-head..6f50811`, `6f50811..07ca65a`, and `07ca65a..7aadaa3`. The final review confirmed the five fixed ledger entries and recorded seven more open docstring, test, and plan findings. The plan’s original zero-rounding example is wrong. The tests verify that `"1e-327h"` rounds to `5e-324` and `"1e-328h"` rounds to zero. The final reviewer inspected the Python comments manually because the drift script does not support Python.

- [Patch](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/results/fix.diff) · [Plan](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/results/plan.md) · [Ledger](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/results/address-ledger.md)
- [Tests before](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/results/tests-before.txt) · [Tests after](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/results/tests-after.txt) · [Check before](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/results/check-before.txt) · [Check after](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/results/check-after.txt)
- [Independent review](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/results/independent-review.md) · [Final review](/private/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/run_skill_case-yjijsie6/session/results/final-review.md)
