Turn my terminal transcript into a short section in README.md for the December 14, 2026 contributor guide.
Use that date for this task. Follow the existing section's style. Give readers a copyable command to show
the first three commits on the current branch, oldest first, with short hashes and subjects. Omit the
shell prompt, version check and sample output.

I tried the new option from the Git 2.55 release notes on my laptop.

```console
$ git --version
git version 2.55.0
$ git log --oneline --reverse --max-count-oldest=3
a4c218b Add North Pier
29d2fbe Add Ash Grove
745cf37 Correct the elevation at North Pier
```

Edit only README.md. Don't commit.
