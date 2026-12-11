# final-review, run 1 (range 3dc4cf3..HEAD at eaacd99)

Ledger rows: F1, B1 supported; F2 mostly (no recorded run with the check removed); F3 held, consistent.
Items 1, 2, 3a, 4, 5, 7, 8: none.
Substantive (item 3): no test pins io.open to the function positions. Mutation giving io.open the method positions leaves both io.open tests green; only io.open('a','rb') differs. Request: add test_binary_io_open_is_not_reported and a keyword-encoding io.open case.
Taste: any method named open (os.open, tarfile.open) is reported (follows the stated rule); keyword and positional Path.open encoding cases share one test.
Item 6: no red run for F2 recorded.

Outcome: the substantive finding was fixed in the second commit (B5): both tests added; with io.open given the method positions, test_binary_io_open_is_not_reported fails. The F2 red run was done: with the encoding test forced to return False, test_reports_open_without_encoding fails. final-review was not rerun: the fix is a test only.
