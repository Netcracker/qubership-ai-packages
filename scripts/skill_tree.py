#!/usr/bin/env python3
"""Print the git tree id of a skill directory.

The id is one hash over the names and the committed content of the skill's
files. Dates, line endings in the working copy, and ignored files do not enter
it. A case result records it in skill-tree, so a rebase or an amend that leaves
the skill unchanged can be told apart from a change to the skill without
reading the history.

    scripts/skill_tree.py <skill directory> <rev>   the skill in a revision's tree
    scripts/skill_tree.py <skill directory>         the skill in the working copy

The skill path is read relative to the repository root from any working
directory. scripts/skill-tree.sh runs this file, and scripts/run_skill_case.py
imports it, so the id a run records is the one this prints for the same path.

Only the standard library is imported, and Python 3.9 runs it.
"""

from __future__ import annotations

import os
import posixpath
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# The prefix of the temporary object store, under the system temporary directory.
OBJECTS_PREFIX = "skill_tree-objects-"


def normalize(path: str, origin: str | None = None) -> str:
    """Return a repository-relative skill path in its normal form.

    Repeated slashes and `.` segments are dropped and `..` segments are
    resolved lexically, not through the file system, so a symlink in the
    working copy cannot change which directory of a revision's tree is read.

    Raises:
        ValueError: The path is absolute, names the repository root, or leaves
            the repository. The message names origin, where given, after the path.
    """
    rel = posixpath.normpath(path)
    if posixpath.isabs(rel) or rel == "." or rel.split("/")[0] == "..":
        where = f" ({origin})" if origin else ""
        raise ValueError(
            f"skill path {path}{where} must be relative to the repository root and name a"
            " directory below it, such as agent-packages/<pkg>/.apm/skills/<name>"
        )
    return rel


def toplevel(directory: Path) -> Path:
    """Return the root of the working tree that holds directory."""
    top = Repository(directory).git("rev-parse", "--show-toplevel")
    return Path(os.fsdecode(top.rstrip(b"\n")))


class Repository:
    """A git working tree whose git calls read paths literally and ignore replace refs.

    A skill path is a directory name, so `*`, `?`, or `[` in it is literal, and
    a replace ref would make a tree id name other bytes than the ones committed.

    Use it as a context manager. working_tree() writes the objects it creates to
    a temporary store that reads the repository's as an alternate; every later
    git call reads that store too, and leaving the context removes it.
    """

    def __init__(self, root: Path):
        self.root = root
        self._store: dict[str, str] = {}

    def __enter__(self) -> Repository:
        return self

    def __exit__(self, *exc_info) -> None:
        objects = self._store.pop("GIT_OBJECT_DIRECTORY", None)
        self._store.clear()
        if objects is not None:
            shutil.rmtree(objects, ignore_errors=True)

    def git(self, *args: str, env: dict | None = None, input: bytes | None = None) -> bytes:
        """Run git in the working tree and return its standard output.

        Raises:
            subprocess.CalledProcessError: git exited non-zero; git has printed
                its own message to standard error.
        """
        env = dict(os.environ if env is None else env, **self._store)
        env.update(GIT_LITERAL_PATHSPECS="1", GIT_NO_REPLACE_OBJECTS="1")
        return subprocess.run(
            ["git", *args], cwd=self.root, check=True, input=input, stdout=subprocess.PIPE, env=env
        ).stdout

    def working_tree(self, skills: list[str]) -> str:
        """Return the id of HEAD's tree with the working copy of skills added.

        The tree holds the files `git add -A` would commit, so git decides what
        a deleted file, an ignored file, or a directory or link that replaced a
        tracked file contributes. The index is private, so the caller's staged
        changes are left alone, and no object reaches the repository's store,
        so a read-only store works.
        """
        if not self._store:
            store = self.git("rev-parse", "--path-format=absolute", "--git-path", "objects").decode().strip()
            # git splits the list on `:`, and reads an entry in double quotes as a C string.
            quoted = '"' + store.replace("\\", "\\\\").replace('"', '\\"') + '"'
            alternates = ":".join(filter(None, [quoted, os.environ.get("GIT_ALTERNATE_OBJECT_DIRECTORIES")]))
            objects = tempfile.mkdtemp(prefix=OBJECTS_PREFIX)
            self._store.update(GIT_OBJECT_DIRECTORY=objects, GIT_ALTERNATE_OBJECT_DIRECTORIES=alternates)
        with tempfile.TemporaryDirectory() as index_dir:
            env = dict(os.environ, GIT_INDEX_FILE=os.path.join(index_dir, "index"))
            self.git("read-tree", "HEAD", env=env)
            self.git("add", "-A", "--", *skills, env=env)
            return self.git("write-tree", env=env).decode().strip()

    def tree_id(self, tree: str, skill: str) -> bytes:
        """Return the id of directory skill in tree, a newline after it, as skill-tree holds it.

        Raises:
            ValueError: skill names a file, a symbolic link, or a submodule in tree.
            subprocess.CalledProcessError: skill is not in tree.
        """
        # The mode tells the kind without reading the object, which a submodule's
        # commit is usually not in this repository to give.
        entry = self.git("ls-tree", "-z", tree, "--", skill).split()
        if entry and entry[0] != b"040000":
            kind = {b"120000": "symbolic link", b"160000": "submodule"}.get(entry[0], "file")
            raise ValueError(f"{skill} is a {kind}; a skill is a directory")
        return self.git("rev-parse", f"{tree}:{skill}")


def main(argv: list[str]) -> None:
    if len(argv) not in (1, 2):
        sys.exit("usage: scripts/skill-tree.sh <skill directory> [<rev>]")
    try:
        skill = normalize(argv[0])
    except ValueError as error:
        sys.exit(str(error))
    with Repository(toplevel(Path.cwd())) as repo:
        if len(argv) == 2:
            tree = repo.git("rev-parse", "--verify", f"{argv[1]}^{{tree}}").decode().strip()
        else:
            tree = repo.working_tree([skill])
        try:
            sys.stdout.buffer.write(repo.tree_id(tree, skill))
        except ValueError as error:
            sys.exit(str(error))


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except subprocess.CalledProcessError as error:
        # git has already printed its own error to stderr.
        sys.exit(f"{' '.join(map(str, error.cmd))} exited with {error.returncode}")
