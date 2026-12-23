# Axis: compatibility

What did this code promise people who already depend on it, and does the change keep it? First decide what the
repository is, from its build and README: a library or tool that others call or build against, or a service or
deployment that others run. Check the matching list, and both where it is both.

## Released contracts

A contract is what a release shipped. Take the newest release by version: the release tags sorted with `git tag --list
--sort=-v:refname`, skipping pre-release and moving tags such as `latest`, or the newest published package or chart
version. Where `<base>` is a maintenance branch of an older version line, take the newest release of that line instead
(a pull request into a `2.4` branch takes the newest `2.4.x`, not `3.0.0`), or, before the line's first release, the
newest release older than the line. Where that release is not an ancestor of `<base>` (`git merge-base --is-ancestor`),
compare with its tree rather than with the base branch. An API, parameter, default, or format added after that release,
on the base branch or earlier in this change, is not a contract yet, and changing or removing it is not a finding. Where
the repository has no releases, treat the base branch as released.

## Terms for a break

Keep a released contract working for the callers, configurations, and stored data that rely on it, unless the
repository's own rules allow the break. Take the terms for deprecating and removing a contract (a period, a major
version, what a deprecation has to state) from its agent rules, `CONTRIBUTING.md`, or compatibility policy, and judge
the change by them. Where a term turns on a fact the repository does not record, such as the date of a deprecation or
the version the change ships in, ask for it in a `kind: question` finding. Where the repository sets no terms, a break
needs a statement in the description and a migration path.

## Specifications

Where the repository implements a specification that `input.md` lists under *References*, judge a promise about
behavior the specification defines by *Specifications* in `finding-rules.md` before calling its change a break.

## Library or tool

- Source and binary API.
- Behavior callers rely on: a result, an error, or a diagnostic that changes for an input that worked before, including
  a new error on code that compiled or ran cleanly, unless the user enabled a stricter mode that produces it. Name the
  input and the old and new outcome.
- Configuration: a renamed or removed option, a changed default or meaning.
- Output other tools parse: message text that is documented or matched by known consumers, a file format.
- Stored data the library or tool writes, migrates, compacts, expires, or deletes: apply the **Stored-data steps** check
  below.

## Service or deployment

- **Contracts:** keep the released APIs, CRDs, events, request and schema payloads, and installation or deployment
  parameter sets valid. New fields and parameters must be optional or have compatibility-preserving defaults.
- **Dependencies:** do not make new external services or runtime integrations mandatory. Keep them disabled by default
  and require explicit opt-in.
- **Inherited state:** where the change reads or replaces something an earlier version left behind, ask which
  pre-existing state it will meet: configuration files, keys or certificates, persisted data or schemas, caches, lock
  files, and objects an earlier chart or `kubectl apply` created. Check that a test or a run starts from that state, not
  only from a fresh install, or that the change documents the remedy and shows it run on that state.
- **Stored-data steps:** where the change writes, migrates, compacts, expires, or deletes stored data in more than one
  step, or outside one transaction, list each step whose effect outlives the process. For each, say what the next start
  finds when the process stops between two steps, and check that the retry neither loses, duplicates, nor orphans data,
  and does not repeat an irreversible step. Check that a concurrent reader sees the old or the new state, never a mix;
  that a migration started on partially or fully migrated data finishes or leaves it unchanged; and that an item exactly
  at the retention or expiration age is kept or removed as the setting's name or documentation says.
- **Passed values:** where an existing setting (a pass-through variable, a flag, an environment variable) now reaches a
  consumer it did not reach before, list the names the new consumer reads that the old consumers also read, such as an
  environment variable that both an application container and its sidecar read. For each, say what each kind of value
  the old consumers accept (each member of a closed set; for free text, each form they parse differently, and the empty
  value) does to the new one, not only the value the documentation shows.
- Where the change touches stored data, configuration, an interface between components, or a deployment, also cover
  mixed-version operation, rolling upgrade, downgrade, rollback, migration ordering, deprecation, and fresh install.

## Not a finding

An intended break the description states, with the migration path a user follows, where the repository's terms allow it
or the description says it was approved as an exception to them. Where exact compatibility with a replaced technology is
impractical, the finding is a missing migration path, not the replacement.

## Severity

An unannounced break for an input, call, or configuration that worked before is `major`. A passed value that means
something else for the new consumer, or that it rejects or cannot use, is `major`. A stop between steps, or a retry,
that loses or duplicates stored data, or repeats an irreversible step, is `major`. So is a break that the repository's
terms do not allow. A deprecation that leaves out what those terms ask it to state is `minor`.
