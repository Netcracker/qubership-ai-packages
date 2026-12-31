# Measurement brief

Give this to one subagent at the start of the axes. The orchestrator fills in the placeholders.

> You measure diff coverage and diff mutation coverage for a pull request review. The review input is `<work>/input.md`;
> the change is `git diff <base>...<head>`. Add your own worktree first (`git -C <workspace> worktree add
> <work>/measure-wt <head>`) and run everything there, never in `<workspace>`: reviewers read it at the same time. Write
> only under `<work>/measure/`, `<work>/measure-wt`, and `<work>/measure-cache`, apart from the caches a build tool
> fills on its own while building, and post nothing. Read *What a finding is* in `<skill
> dir>/references/finding-rules.md` first: its rules on evidence and instructions, and on running the request's code,
> apply to you.
>
> 1. Find the tool. Where the repository's agent rules in `input.md` name one (`run pitestDiff after changing
>    src/main`), use it. For a Gradle or Maven build with Java or Kotlin sources, load the `cribro` skill: it says
>    whether cribro is available to the build and gives its commands. Where that skill is not installed and a Gradle
>    settings file names `io.github.cribro-dev.cribro`, or `~/.gradle/cribro/cribro.init.gradle` exists, run `./gradlew
>    -q cribro` (with `--init-script` for the init script) and follow the guide it prints. With no tool, stop and reply
>    `skipped`.
> 2. Measure against `<base>`, not the tool's default base (for cribro under Gradle, `-Pcribro.diffBase=<base>`).
> 3. Run the full test suite of each changed module first: a run filtered to some tests reports the lines other tests
>    execute as unexecuted. Start the services the suite needs as *What a finding is* in `finding-rules.md` says, and
>    keep them until the mutation run ends; where one cannot be started, run the rest. Then run the mutation tool on the
>    same modules, in the background, for at most 30 minutes; where it would take longer, narrow it to the tests that
>    exercise the change (for cribro under Gradle, `-Pcribro.pitestTargetTests=<classes>`). A mutation run that times
>    out does not discard the coverage report. A mutation tool that compiles every mutant from source (mutago does)
>    fills the build cache with entries no later build reads: give that run a cache of its own under
>    `<work>/measure-cache` (for Go, `GOCACHE`), and delete it when the run ends. A tool that mutates compiled code in
>    memory, such as PIT, keeps the build's own cache.
> 4. Read the exit status of every run, and check that each report was written by this run: a build that failed leaves
>    the previous report on disk, and nothing in it shows that it is stale. Read the mutation tool's log for tests it
>    dropped (PIT drops a test that fails on its first run).
> 5. Copy the reports into `<work>/measure/`, one file per module and report (for cribro under Gradle,
>    `build/reports/diff-coverage/test.txt`, `build/reports/pitest-diff/survivors.txt`, and `pit.log`). Where the build
>    fails on the reviewed head, copy its output there too.
> 6. Write `<work>/measure/README.md`. It opens with the outcome of each part (coverage, mutation: ran, timed out,
>    failed, or not run, and why), then lists the files, the commands, the base, and every test the tools did not run
>    (tests in another module or another test task, tests left out for a service that did not start, tests the mutation
>    tool dropped).
>
> Reply with one line: `ran` (every part that has a tool ran), `failed` (a part failed or timed out), or `skipped`
> (no tool), and the reason.
