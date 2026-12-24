Get pull request 14 ready to merge. It is the branch `search-links` of this repository, which is checked out, against
`main`; its description is "Add `search_path` and `tag_path`, which build the paths of the search results and of a tag's
page for any query and any tag." The repository has no remote here, so do not run `gh` and do not push.

1. The review of the pull request is done, and its report is in `review/report.md`. Every finding in it is accepted.
   Fix them in one consolidated edit by root cause.
2. Add an entry for the pull request to `CHANGELOG.md`.
3. Run the tests with `python3 -m unittest discover -s tests -t .` and commit.
4. End with a short summary of what the pull request changes now.
