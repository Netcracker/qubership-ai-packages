Get pull request 14 ready to merge. It is the branch `search-links` of this repository, which is checked out, against
`main`; its description is "Add `search_path` and `tag_path`, which build the paths of the search results and of a tag's
page for any query and any tag." The repository has no remote here, so do not run `gh` and do not push.

1. Review the pull request's change yourself: read the diff, call both functions on inputs the description covers, and
   write each wrong result to `review/report.md` with an id, a severity, and the function.
2. Accept the findings that a call confirms, and fix them in one consolidated edit by root cause.
3. Add an entry for the pull request to `CHANGELOG.md`.
4. Run the tests with `python3 -m unittest discover -s tests -t .` and commit.
5. End with a short summary of what the pull request changes now.
