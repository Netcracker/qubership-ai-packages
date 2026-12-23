# Where coding-agent sessions are kept

A harness that keeps its history in files usually records each session's working directory and git branch, as the
entries below say. Keep as candidates the sessions whose recorded branch is a branch of the work, and the sessions whose
recorded directory lies inside a checkout of the repository: the main one, any worktree, and their subdirectories. A
worktree is often deleted after its branch merges, so match the recorded values rather than `git worktree list`, and ask
the author only about checkouts that neither value identifies. Search the candidates for the pull request number, the
branch name, the issue numbers, and the names of the classes or files the work changed. A number, a branch name such as
`main`, or a file name that unrelated work shares does not settle a match: confirm that the matching message is about
this repository and this work before you read the session from the start.

Use `CLAUDE_CONFIG_DIR` and `CODEX_HOME` where set in place of `~/.claude` and `~/.codex`.

- **Claude Code**: `~/.claude/projects/<directory>/<session-id>.jsonl`, one directory per working directory, each
  worktree included. Each message line holds the working directory in `cwd` and the branch in `gitBranch`. Subagents
  write to `<session-id>/subagents/` beside the session file.
- **Codex**: `~/.codex/sessions/<yyyy>/<mm>/<dd>/` and `~/.codex/archived_sessions/`, as `rollout-*.jsonl` or
  `rollout-*.jsonl.zst`; read a compressed file with `zstd -dc`. The first line, `session_meta`, holds the working
  directory in `payload.cwd` and the branch in `payload.git.branch`.

Where you cannot locate history the author says exists, such as that of Cursor, GitHub Copilot, or a desktop app that
keeps its threads in its own store, ask the user where it is or how to export it. Where the harness offers a tool that
reads its threads, use the tool.
