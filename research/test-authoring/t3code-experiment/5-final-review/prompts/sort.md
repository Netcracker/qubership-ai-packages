# What made each test fail?

Each case in `/mnt/sort_cases.md` is a test that passed on the code it was written for and failed on a later version, although the behavior it is about still holds. The case names the test file as its author wrote it and says why the test broke.

Sort every case by what in the test made it fail. Read the test and the helpers it uses in the test file before you decide.

- `assertion`: the value the test asserts is internal, and that value changed.
- `timing`: the test relies on a moment, an order, or an intermediate state of the internal work: it waits for it, or assumes that it has or has not happened yet.
- `setup`: a stub, a harness, a missing dependency, or another way the test prepares its input no longer fits the later code; the value it asserts is not the cause.

Where more than one applies, take the one that fails first and name the other in `why`.

Read only `/mnt`. No network, no `git`, no subagents. Write a JSON array to `/mnt/out.json`, one object per case: `{"set": "S00-x-C", "test": "T1", "kind": "assertion", "why": "one sentence"}`. Check that the file parses and holds all the cases. Reply with the number of cases.
