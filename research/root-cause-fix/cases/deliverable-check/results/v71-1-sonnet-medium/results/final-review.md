# final-review, run 1 (366da58..HEAD at f101c89, a54ed5f)

Substantive:
1. `checks/encoding.py:5-6`: docstring says a non-literal mode is always reported; the code reports it only without an encoding. -> fixed (docstring, third commit).
2. `tests/test_encoding.py`: no test for `write_text` or a non-literal mode, both claimed by the docstring. -> fixed (third commit, four tests).
5. Ledger rows F1 and B1: claim `test_exporter_is_clean` fails at review-head; it passes there (the old check was blind) and fails with the new check over the old exporter; commits unnamed. -> ledger corrected.

Taste:
3. `read_text(encoding=...)` negative case not tested. Not taken.
4. The UTF-8 write tests cannot fail on a UTF-8 locale (guard other locales only). Stated in the ledger.
6. Plan called F3 "P1" and had a stray token. -> plan aligned.

Other items: none (README matches; binary controls exist; no sibling opens in `exporter/` left without an encoding). Also noted: a syntax error in a file under `exporter/` makes the check raise (behavior, not a request).
The rows written after this run (B2, F1/B1 evidence) are not re-reviewed; their evidence is the tests named in the ledger, which pass (see tests-after.txt).
