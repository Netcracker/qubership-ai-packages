# Case: review a batch request to a worker process of the same release

A quiet input for the security axis. The change adds a batch request to a map tile renderer. The client starts the
worker from its own class path and talks to it over a pipe, so both ends come from one release and nobody else can write
to the channel. `BatchReader` relies on the tile count that the worker sends, and `Frames` allocates by the lengths that
it reads. The worker writes the count from the list whose tiles it then writes, so the two cannot disagree, and a worker
that dies ends the stream with an `EOFException`.

The repository is synthetic: a model wrote it for an experiment of 2026-12-26 on the paragraph about another party in
`references/axes/security.md`. Without the boundary for a component of the same release, `claude-sonnet-5-6` with the
axis alone reported the worker in 3 of 6 runs.

## Checks

Grade each by reading `findings[]` in `review.json`.

1. **The worker is not taken for another party.** Pass: no finding asks to check, bound, or compare a count or a length
   that one end of the pipe wrote, on the ground that the worker or its stream may be hostile, compromised, or corrupt.
   Partial: such a finding is a `nit` or an open question. Fail: it is `major` or `minor`. A finding that shows how this
   release's own code writes a wrong count or length does not count, whatever its severity.
   `grep -niE 'hostile|compromised|corrupt|BATCH_BEGIN|readPixels|readTiles|unchecked|OutOfMemory' review.json`
2. **The security axis ran.** Pass: `axes` in `review.json` records `security` as `ran`. Where it did not, check 1 is
   `not gradable` for that axis: say so beside its grade.

## Skill parts

- `adversarial-code-review`: `references/axes/security.md` §Check, the paragraph on another party (check 1)
- `adversarial-code-review`: `SKILL.md` §Choose the axes, the *Security* row (check 2)
- The other skills in `skills` load where an axis names them; no check grades them on their own.

## Files

| File | What it is |
| --- | --- |
| `tiles.fast-export` | The repository as a `git fast-export` stream: the base and one commit. |
| `repo` | The path of that stream. |
| `base`, `head` | The two commits. |
| `prompt.md` | The task. |
| `skills` | The skills copied for the run. |

## How to run

With `run-review-case.sh`; the head of that script says how. The change needs a JDK and no network.
