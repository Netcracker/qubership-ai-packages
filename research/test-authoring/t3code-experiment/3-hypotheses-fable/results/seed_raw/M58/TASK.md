# PR #37898: fix(gitlab): large merge request files show counts and load their diff

Fixes pingdotgg/t3code#37891

## Reproduction on main

Commit ccae953c46 (origin/main). Created a private gitlab.com project with a merge request changing 122 files: 120 small text files (+40/-40 each), src/medium.txt (+2,000 lines) and src/huge.txt (+20,000 lines). The GitLab /merge_requests/1/diffs API (per_page=30) returned all 120 small files in full; it returned src/huge.txt with too_large=true and diff="". Started the web dev server with T3CODE_DEV_SEED=0 on a fresh database, added a clone of the repo as a project with `t3 project add`, opened /pull-requests?projectId=<id>&repository=<owner>/<repo>&number=1&host=gitlab.com and switched to the Code tab. Files load 30 per page ('30 files+', '60 files+') until the counter reads '122 files', and the header totals are correct (+26,800 -4,800). The src/huge.txt row has no +/- counts (src/medium.txt next to it shows +2,000 -0), a warning triangle is shown next to the 'viewed in T3 Code' counter, and clicking its chevron flips it to expanded with no diff content shown. This is the same as the reporter's screenshot: an expanded row with nothing under it and later rows without counts. On gitlab.com, file count alone (120 files, 9,600 changed lines) did not trigger the problem; a file GitLab marks too_large (or collapsed) did.

## Not in this change

- Single-commit diffs (the `commit` input) still show too_large files without counts or a way to load them: GitLab's commit diff API has no per-file stats and no raw diff endpoint.
- On GitLab older than 17.9, raw_diffs does not exist, so loading a withheld file fails with the existing load error. Falling back to computing the diff from both versions of the file (as the Azure DevOps adapter does) would be a separate change.
- Each page that has withheld files reads the whole merge request's diffStats. A per-path GraphQL query would be cheaper for merge requests with many such files.
- Mobile was not exercised on a device. It reads the same omittedFileStats and withheldFilesReadable fields, so it should be covered.
- Single-commit diffs still show too_large files without counts or a way to load them: GitLab's commit diff API has no per-file stats and no raw diff endpoint.
- On GitLab older than 17.9, raw_diffs does not exist, so loading a withheld file shows the existing load error.
- Single-commit diffs still show too_large files without counts or a way to load them: GitLab's commit diff API has no per-file stats and no raw diff endpoint, and the adapter refuses `path` reads for commits.
- On GitLab older than 17.9, raw_diffs does not exist, so Load diff shows the existing load error even though the capability is now declared.
- Mobile was not exercised on a device. It reads the same omittedFileStats and withheldFilesReadable fields and goes through the same server check.
