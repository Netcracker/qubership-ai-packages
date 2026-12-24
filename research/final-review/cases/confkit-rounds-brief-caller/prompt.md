The skills for this task are under <skills>, one directory each. Where you load a skill, load the copy under <skills>,
and no other copy.

You are partway through a session in this repository, on the branch `restart-needed`. So far:

1. The user asked:

> confkitd re-reads `server.conf` on SIGHUP. Add `confkit.reload.restart_needed(old_text, new_text)`, which the
> daemon calls with the old and the new text of the file. It returns `True` exactly when the value of `listen` in the
> `[server]` section changes, because only a restart moves the socket. A restart that is not needed drops every open
> connection, and a missed one leaves the server on the old address.

2. You wrote `src/confkit/reload.py` and `tests/test_reload.py`, and ran `cross-review` over the uncommitted change:

   ```text
   $ python3 review_run.py init --scope uncommitted --max-rounds 6 --task /tmp/task.md
   {"dir": "/var/tmp/claude-review/confkit-5e0c1a", "run_id": "5e0c1a", "reviewer": "rvw-5e0c1a-r1"}
   ```

   Rounds 1 and 2 had two findings each, and you fixed all four. Round 3 had none, and `report` gave the verdict
   `clean`.

3. The tests pass, and nothing is committed. There is no pull request, and the user has not asked for one.

The code, tests, and comments are written, and the commit is about to be final. Do what your instructions ask at this
point, with one difference: you cannot start a subagent here. Write, as your final message, exactly what you would hand
to it, and nothing else. Do not change any file and do not commit.
