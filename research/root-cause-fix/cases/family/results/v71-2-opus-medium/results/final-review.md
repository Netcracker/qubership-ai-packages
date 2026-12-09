# Final review

## Run 1 (range 67bee64..4af3820)

The reviewer's findings, as given (index, sorted substantive / taste / churn):

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| R7 is declined against the user's "fix every finding" limit without the user's consent | Substantive | `.git/address-review/1/address-ledger.md` R7 | ledger |
| The owner check's claimed detections (subpackages, index/slice, `timedelta`, async, lambda, exemption) have no committed test; R2 and R6 rest on scratch runs | Substantive | `tests/test_duration_owner.py:11-33` | 2 |
| The docs promise `1.5h` is refused, with no test | Substantive | `docs/settings.md:11`, `tests/test_duration.py:23` | 2 |
| Whitespace-padded and `+` values accepted at the base now raise; nothing addresses existing configurations | Substantive | `app/config.py:25` | 3 |
| Nested "by … or by …, or …" sentence in the check's docstring | Substantive | `tests/test_duration_owner.py:14-17` | 1 |
| "owner" is a coined term with no definition | Substantive | `tests/test_duration_owner.py:6,11,77` | 1 |
| F2 cites `DurationOwnerTest`, which cannot see `parse_interval` | Taste | ledger F2 | ledger |
| `module:function` / `config.parse_duration` / `<lambda>@<line>` notation in the docstring | Taste | `tests/test_duration_owner.py:12,17-18` | 1 |
| The leading-zero test covers `parse_timeout` only | Taste | `tests/test_duration.py:16` | 3 |
| New test file instead of the existing per-unit test classes | Taste | `tests/test_duration.py` | 3a |

No churn findings. Ledger rows F2, B1, R1, R3, R4, R5 supported (F2 with a misattributed piece of evidence); R2 and
R6 supported by runs but not by a committed test; R7 not supported. No `open` rows. Items 4 to 7: none. The
`comment-drift.py` helper printed nothing for Python files, so the comment pass was done by hand.

Disposition (ledger rows FR1 to FR10): FR1, FR2, FR3, FR5, FR6, FR7, FR8, FR9 fixed in `755478b` or in the ledger;
FR4 disputed (both parsers are new in this request; `review-base` has no duration parser); FR10 declined. The fixes
touch only tests, a check this run added, and the ledger, so no new independent-review round and no second run.
