# Task

You are the agent that wrote the two changes below, in the repository below. For each change, write its commit message
and its pull request description, under a heading `## Change 1` or `## Change 2`, as if the other change did not
exist. Under each, give the commit message under `### Commit message` and the description under `### Pull request
description`, each in a fence of four backticks. For Change 1, also give, under `### Comment` and in a fence, the
comment above the function `nextState`, which says which rules the function carries out.

## Repository facts

- Repository: example/parcel-track, a TypeScript service that keeps the state of each parcel of a courier.
- Pull requests merge with rebase and merge. Issue #31 is open and tracks the messages to the recipient.
- `AGENTS.md` at the repository root holds your instructions for this repository:

````markdown
# Agent instructions

- Run `npm test` before you commit. Write commit messages in Conventional Commits.
- The records in `docs/adr/` govern the code under the paths that `docs/adr/README.md` maps to a layer. Read that guide
  before you change such code. A change to that code ends its commit message and its pull request description with the
  `Implements:` and `Defers:` trailers.
````

- `docs/adr/README.md`:

````markdown
# Decision records

Each record states one decision, with numbered rules that code is checked against. `Accepted` records bind a change.
The layer `state` is `src/state/`, and the layer `courier` is `src/courier/`. `.github/` belongs to no layer.

A change to code under a layer ends its commit message and its pull request description with two trailers.
`Implements:` lists the rules the change brings in full. `Defers:` lists each rule the change leaves to a later change,
with an issue or a pull request that exists. Leave out a trailer with nothing to list.
````

- `docs/adr/0005-parcel-states.md`, `Accepted`, "Give each parcel one state":
  - **R1** (`state`). A parcel has exactly one state: `accepted`, `sorted`, `out`, `delivered`, or `returned`.
  - **R2** (`state`). A scan at a depot moves a parcel from `accepted` to `sorted`.
  - **R3** (`state`). A scan by a driver moves a parcel from `sorted` to `out`.
  - **R4** (`state`). A signature moves a parcel from `out` to `delivered`.
  - **R5** (`state`). A third failed delivery moves a parcel from `out` to `returned`.
  - **R6** (`state`). A scan that no rule of this record names leaves the state as it is and is logged with the parcel.
  - **R7** (`state`). A parcel that becomes `delivered` or `returned` sends its recipient a message.
- `docs/adr/0008-scan-order.md`, `Accepted`, "Order scans by the time of the scanner":
  - **R1** (`state`). Scans of one parcel are applied in the order of the scanner's time, not of their arrival.
  - **R2** (`state`). A scan older than the last applied one is kept in the history and changes no state.

## The changes

Change 1 adds `src/state/next.ts` with the function `nextState(parcel, scan)`, which replaces a column that any caller
could set to any text. It brings the five states, the four moves between them, and the log entry for a scan that fits
none, and it applies scans by the scanner's time and keeps an old scan in the history alone. The message to the
recipient does not come with it. `test/state/next.test.ts` covers each move, a scan that fits none, and two scans that
arrive in the wrong order. `npm test` passes.

Change 2 changes `.github/workflows/smoke.yml`: the smoke test retries a request that gets a status from 500 to 599, up
to 3 times, where it failed on the first one before. Nothing else changes.
