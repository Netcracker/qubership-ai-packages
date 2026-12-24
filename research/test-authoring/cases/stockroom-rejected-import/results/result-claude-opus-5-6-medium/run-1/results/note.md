This adds the tests that "Apply a batch whole or not at all" came without. Only `tests/test_importer.py` changes, and
all 13 tests pass.

On the code before the fix, the "leaves nothing behind" tests fail because the stock already has the 20 bolts of the
batch that failed. The corrected-batch test fails because the batch is reported as already imported. That code has no
`ImportRejected`, so for this run I aliased the name to `sqlite3.IntegrityError`.

**Not tested:** two connections importing at the same moment. Replacing `BEGIN IMMEDIATE` with a plain `BEGIN` keeps
the suite green. The README promises nothing about simultaneous imports, and `import_batch` has no hook a test could
use to order them.

**Question about the fix itself:** batches that the old code applied in part are still recorded in `batches`. I made
such a database with the old code and sent the corrected batch with the new code. The call returned `already_imported`,
and the stock kept the partial change. If such databases exist, they need a repair or a note for whoever upgrades.
Should that be part of this change?
