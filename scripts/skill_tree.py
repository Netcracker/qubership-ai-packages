#!/usr/bin/env python3
"""Print the git tree id of a skill directory.

The id is one hash over the names, modes, and content that git stores for the
skill's files. A working-copy snapshot holds what `git add -A` would stage: a
file changed since it was staged, or untracked, after any line-ending conversion
or clean filter its .gitattributes set, and any other file as its staged blob;
dates and ignored files the index does not track do not enter it. A case result
records it in skill-tree, so a rebase or an amend that leaves the skill
unchanged can be told apart from a change to the skill without reading the
history.

    scripts/skill_tree.py <skill directory> <rev>   the skill in a revision's tree
    scripts/skill_tree.py <skill directory>         the skill in the working copy

The skill path is read relative to the root of the repository that git finds
from the working directory, as git itself finds it: GIT_DIR and GIT_WORK_TREE
apply, and a revision is read from a bare repository too. scripts/skill-tree.sh
runs this file, and scripts/run_skill_case.py imports it, so the id a run
records is the one this prints for the same path.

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
from typing import Iterable

# The prefix of the temporary object store, under the system temporary directory.
OBJECTS_PREFIX = "skill_tree-objects-"

# The kind of a tree entry, by its mode.
KINDS = {
    b"100644": "regular file",
    b"100755": "regular file",
    b"120000": "symbolic link",
    b"040000": "directory",
    b"160000": "submodule",
}


class Refusal(Exception):
    """A request the scripts refuse; the message names the input and what to change."""


def line(output: bytes) -> bytes:
    """Return output without the one newline git ends a single value with.

    Any other trailing byte, a second newline or a space, belongs to the value:
    a path may end in either.
    """
    return output[:-1] if output.endswith(b"\n") else output


def normalize(path: str, origin: str | None = None) -> str:
    """Return a repository-relative skill path in its normal form.

    Repeated slashes and `.` segments are dropped and `..` segments are
    resolved lexically, not through the file system, so a symlink in the
    working copy cannot change which directory of a revision's tree is read.

    Raises:
        Refusal: The path is absolute, names the repository root, or leaves
            the repository. The message names origin, where given, after the path.
    """
    rel = posixpath.normpath(path)
    if posixpath.isabs(rel) or rel == "." or rel.split("/")[0] == "..":
        where = f" ({origin})" if origin else ""
        raise Refusal(
            f"skill path {path}{where} must be relative to the repository root and name a"
            " directory below it, such as agent-packages/<pkg>/.apm/skills/<name>"
        )
    return rel


def not_a_skill(label: str, kind: str, source: str) -> str:
    """Return the refusal for a skill path whose entry in source is of kind, not a directory."""
    if kind == "absent":
        return f"{label} does not exist in {source}"
    return f"{label} in {source} is a {kind}; a skill is a directory"


class Repository:
    """The git repository that git finds from a directory, read with literal paths and no replace refs.

    Every git call goes through git(). It reads the repository the constructor
    found, whatever directory the call starts in: GIT_DIR, and GIT_WORK_TREE
    where there is a working tree, are passed as absolute paths. Each call
    starts in the root of the working tree, or, where git finds none, in the
    directory given, so a path is read from the repository root either way.
    A skill path is a directory name, so `*`, `?`, or `[` in it is literal, and
    a replace ref would make a tree id name other bytes than the ones committed.

    Use it as a context manager. working_copy_tree() writes the objects it
    creates to a temporary store that reads the repository's as an alternate;
    every later git call reads that store too, and leaving the context removes it.

    Raises:
        subprocess.CalledProcessError: git finds no repository from directory.
    """

    def __init__(self, directory: Path):
        self._cwd = directory
        self._pinned: dict[str, str] = {}
        self._store: dict[str, str] = {}
        # The root of the working tree git finds from directory; None in a bare
        # repository, inside a git directory that sets no core.worktree, and where
        # the directory GIT_WORK_TREE or core.worktree names does not exist.
        self.root: Path | None = None
        self._absent_root: Path | None = None
        git_dir = self.path("rev-parse", "--absolute-git-dir")
        self.git_dir = git_dir
        self._bare = self.value("rev-parse", "--is-bare-repository") == b"true"
        if not self._bare:
            # A working tree that GIT_WORK_TREE or core.worktree names need not hold
            # directory, so ask git for it rather than whether directory is inside one.
            try:
                root = Path(os.fsdecode(line(self.git("rev-parse", "--show-toplevel", stderr=subprocess.DEVNULL))))
            except subprocess.CalledProcessError:
                root = None
            # git prints the directory those settings name whether or not it exists.
            if root is not None and root.is_dir():
                self.root = root
            else:
                self._absent_root = root
        # git resolves a relative GIT_DIR or GIT_WORK_TREE against the directory it
        # starts in, and the calls below start in another one.
        self._pinned["GIT_DIR"] = os.fsdecode(git_dir)
        if self.root is not None:
            self._pinned["GIT_WORK_TREE"] = os.fsdecode(self.root)
            self._cwd = self.root

    def __enter__(self) -> Repository:
        return self

    def __exit__(self, *exc_info) -> None:
        objects = self._store.pop("GIT_OBJECT_DIRECTORY", None)
        self._store.clear()
        if objects is not None:
            shutil.rmtree(objects, ignore_errors=True)

    def git(self, *args: str, env: dict | None = None, input: bytes | None = None, stderr=None) -> bytes:
        """Run git and return its standard output.

        Raises:
            subprocess.CalledProcessError: git exited non-zero; git has printed
                its own message to standard error.
        """
        env = dict(os.environ if env is None else env, **self._pinned, **self._store)
        # git refuses literal pathspecs beside either of these.
        for name in ("GIT_GLOB_PATHSPECS", "GIT_ICASE_PATHSPECS"):
            env.pop(name, None)
        env.update(GIT_LITERAL_PATHSPECS="1", GIT_NO_REPLACE_OBJECTS="1")
        return subprocess.run(
            ["git", *args], cwd=self._cwd, check=True, input=input, stdout=subprocess.PIPE, stderr=stderr, env=env
        ).stdout

    def value(self, *args: str) -> bytes:
        """Run git and return the one value it prints, without the newline after it."""
        return line(self.git(*args))

    def path(self, *args: str) -> Path:
        """Run git and return the one path it prints, decoded as the file system names it."""
        return Path(os.fsdecode(self.value(*args)))

    def resolve_tree(self, rev: str) -> str:
        """Return the id of the tree that revision rev names.

        rev is any revision git accepts, a `:/<text>` search included; a rev
        that starts with `-` is read as a revision, not as an option.

        Raises:
            Refusal: rev names no object, or an object with no tree, such as a blob.
        """
        try:
            target = self.value("rev-parse", "--verify", "--quiet", "--end-of-options", rev).decode()
        except subprocess.CalledProcessError:
            raise Refusal(f"revision {rev} does not name a commit, a tag, or a tree in this repository") from None
        try:
            return self.value("rev-parse", "--verify", "--quiet", f"{target}^{{tree}}").decode()
        except subprocess.CalledProcessError:
            raise Refusal(
                f"revision {rev} names {target}, which holds no tree; pass a commit, a tag, or a tree"
            ) from None

    def kind(self, tree: str, path: str) -> str:
        """Return the kind of path in tree: a value of KINDS, "absent", or "tree entry of mode <mode>".

        The last is for a mode KINDS lacks.

        The mode tells the kind without reading the object, which a submodule's
        commit is usually not in this repository to give.
        """
        entry = self.git("ls-tree", "--full-tree", "-z", tree, "--", path)
        if not entry:
            return "absent"
        mode = entry.split(b" ", 1)[0]
        return KINDS.get(mode, f"tree entry of mode {mode.decode()}")

    def files(self, tree: str, path: str) -> list[tuple[bytes, str, bytes]]:
        """Return each blob below directory path in tree as (mode, path below it, content).

        A submodule below path has no blob and is left out.
        """
        prefix = os.fsencode(path) + b"/"
        entries = []
        for item in self.git("ls-tree", "--full-tree", "-r", "-z", tree, "--", path).split(b"\0"):
            # Each entry is "<mode> <type> <id>\t<path>"; the path may hold spaces.
            meta, _, name = item.partition(b"\t")
            mode, kind, oid = (meta.split() + [b"", b"", b""])[:3]
            if kind == b"blob" and name.startswith(prefix) and len(name) > len(prefix):
                entries.append((mode, oid, os.fsdecode(name[len(prefix):])))
        batch = self.git("cat-file", "--batch", input=b"".join(oid + b"\n" for _, oid, _ in entries))
        files = []
        offset = 0
        for mode, _, name in entries:
            # Each object is "<id> blob <size>\n<content>\n".
            header_end = batch.index(b"\n", offset)
            size = int(batch[offset:header_end].split()[2])
            files.append((mode, name, batch[header_end + 1 : header_end + 1 + size]))
            offset = header_end + 1 + size + 1
        return files

    def working_copy_tree(self, skills: Iterable[tuple[str, str]]) -> str:
        """Return the id of the tree `git add -A -- <skills>` would give the caller's index.

        skills holds (path, label) pairs; label names the path in a refusal.

        The tree is written from a private copy of the caller's index: its entries
        with their modes, a submodule as a gitlink, and the skip-worktree marks;
        below the skills, an entry is marked assume-unchanged where the caller marks
        it so or where `git diff-files` finds it unchanged. So git reads a
        .gitattributes missing from the working tree, and a skip-worktree
        .gitignore, from the caller's index. Under each path, `git add -A` then adds
        the untracked files it would add, and takes every tracked file that
        `git diff-files` finds changed since it was staged: its working-copy
        content, and its mode on disk where core.fileMode is on. Any other tracked
        file keeps its staged blob and mode, as `git add -A` keeps it. An entry the caller's index holds unmerged below a
        skill is resolved as `git add -A` would resolve it; an unmerged path
        elsewhere takes HEAD's entry, or none where HEAD has none. A skill path
        that matches skip-worktree entries alone ends in git's own refusal, as
        `git add -A` does in a sparse checkout.

        One input differs from `git add -A`: an intent-to-add entry (`git add -N`)
        that the caller's index also marks skip-worktree or assume-unchanged enters
        the tree as an empty file, where `git add -A` leaves it out, since the copy
        cannot carry the intent-to-add bit.

        The private index is never split, so the caller's index and its shared index
        files are left alone, and no object reaches the repository's store, so a
        read-only store works. core.safecrlf is off for the private `git add`: the
        snapshot is never checked out over the working copy, so a conversion it
        applies loses no byte there.

        Raises:
            Refusal: git finds no working tree (a bare repository, a start inside
                a git directory that sets no core.worktree, or a working tree that is
                not a directory), or a path does not exist in the working tree.
        """
        if self._absent_root is not None:
            raise Refusal(
                f"the working tree {os.fsdecode(self._absent_root)} that git finds from {os.fsdecode(self._cwd)}"
                " is not a directory; pass a revision"
            )
        if self.root is None and not self._bare:
            raise Refusal(
                f"{os.fsdecode(self._cwd)} is inside a git directory, where git finds no working tree;"
                " run from the working tree, or pass a revision"
            )
        if self.root is None:
            raise Refusal(f"{os.fsdecode(self._cwd)} is in a repository without a working tree; pass a revision")
        paths = []
        for path, label in skills:
            # git add refuses a path that matches nothing.
            if not os.path.lexists(self.root / path):
                raise Refusal(not_a_skill(label, "absent", "the working copy"))
            paths.append(path)
        paths = sorted(set(paths))
        if not self._store:
            store = os.fsdecode(self.value("rev-parse", "--path-format=absolute", "--git-path", "objects"))
            # git splits the list on `:`, and reads an entry in double quotes as a C string.
            quoted = '"' + store.replace("\\", "\\\\").replace('"', '\\"') + '"'
            alternates = ":".join(filter(None, [quoted, os.environ.get("GIT_ALTERNATE_OBJECT_DIRECTORIES")]))
            objects = tempfile.mkdtemp(prefix=OBJECTS_PREFIX)
            self._store.update(GIT_OBJECT_DIRECTORY=objects, GIT_ALTERNATE_OBJECT_DIRECTORIES=alternates)
        prefixes = [os.fsencode(path) for path in paths]

        def below_a_skill(name: bytes) -> bool:
            return any(name == prefix or name.startswith(prefix + b"/") for prefix in prefixes)

        # One read of the caller's index: in a sparse index each read expands it, and git would print its
        # advice to clean the sparse checkout, which is not this run's concern. Each record is
        # "<tag> <mode> <id> <stage>\t<path>"; without the tag it is a form `update-index --index-info`
        # reads. `ls-files -v` tags a skip-worktree entry `S` and an assume-unchanged one in lowercase.
        index = self.git("-c", "advice.sparseIndexExpanded=false", "ls-files", "--stage", "-v", "-z")
        staged = []
        for record in index.split(b"\0"):
            if record:
                tag, _, entry = record.partition(b" ")
                meta, _, name = entry.partition(b"\t")
                staged.append((tag, meta, name))
        listed = {name for _, _, name in staged}
        # An entry unmerged below a skill is copied at every stage, for `git add -A` to resolve; one unmerged
        # elsewhere gets HEAD's entry instead, since nothing resolves it and write-tree refuses an unmerged index.
        unmerged = {name for _, meta, name in staged if not meta.endswith(b" 0") and below_a_skill(name)}
        copied = b"".join(
            meta + b"\t" + name + b"\0" for _, meta, name in staged if meta.endswith(b" 0") or name in unmerged
        )
        # `git add -A` re-reads a tracked file only where the caller's index records it as changed since it was
        # staged; elsewhere it keeps the staged blob, even where the attributes now convert the file otherwise.
        # The private index has no stat data to tell, so it takes the answer from `git diff-files`, which reads
        # the caller's index without writing it, and marks every other entry below the skills assume-unchanged,
        # which `git add -A` leaves alone. A skip-worktree mark is copied everywhere: git reads a .gitignore or
        # .gitattributes marked so from the index rather than the working tree.
        changed = set(
            self.git(
                "-c", "advice.sparseIndexExpanded=false", "diff-files", "--name-only", "-z", "--", *paths
            ).split(b"\0")
        )
        flags: dict[str, list[bytes]] = {"--skip-worktree": [], "--assume-unchanged": []}
        for tag, meta, name in staged:
            if not meta.endswith(b" 0"):
                continue
            if tag.upper() == b"S":
                flags["--skip-worktree"].append(name)
            if below_a_skill(name) and (tag.islower() or name not in changed):
                flags["--assume-unchanged"].append(name)
        try:
            head = bool(self.git("rev-parse", "--verify", "--quiet", "HEAD^{tree}"))
        except subprocess.CalledProcessError:
            head = False
        with tempfile.TemporaryDirectory() as index_dir:
            env = dict(os.environ, GIT_INDEX_FILE=os.path.join(index_dir, "index"))
            # A split index would write its shared part into the repository's git
            # directory and expire the one the caller's index reads. Under
            # core.ignoreStat, `update-index --index-info` would mark every entry
            # unchanged, and `git add -A` would skip the edits; the marks the caller's
            # index holds are set below instead. The settings are
            # appended to GIT_CONFIG_PARAMETERS, the variable `git -c` sets, whose
            # entries git reads after every config file and in order, so an
            # inherited `-c core.splitIndex=true` loses. They are set in the environment,
            # not as `-c` in the arguments, so a failure prints the command written here.
            inherited = env.get("GIT_CONFIG_PARAMETERS")
            env["GIT_CONFIG_PARAMETERS"] = " ".join(
                filter(None, [inherited, "'core.splitindex=false'", "'core.safecrlf=false'", "'core.ignorestat=false'"])
            )

            def private(*args: str, input: bytes | None = None) -> bytes:
                return self.git(*args, env=env, input=input)

            # Before the first commit there is no HEAD, and the private index starts empty.
            if head:
                private("read-tree", "HEAD")
            gone = sorted((set(private("ls-files", "-z").split(b"\0")) - {b""} - listed) | unmerged)
            if gone:
                private("update-index", "--force-remove", "-z", "--stdin", input=b"\0".join(gone) + b"\0")
            if copied:
                private("update-index", "-z", "--index-info", input=copied)
            for flag, names in flags.items():
                if names:
                    private("update-index", flag, "-z", "--stdin", input=b"\0".join(names) + b"\0")
            private("add", "-A", "--", *paths)
            return line(private("write-tree")).decode()

    def tree_id(self, tree: str, path: str, label: str, source: str) -> bytes:
        """Return the id of directory path in tree, a newline after it, as skill-tree holds it.

        Raises:
            Refusal: path is absent from tree, or names anything but a directory;
                the message names it as label, in source.
        """
        kind = self.kind(tree, path)
        if kind != "directory":
            raise Refusal(not_a_skill(label, kind, source))
        return self.value("rev-parse", f"{tree}:{path}") + b"\n"


def main(argv: list[str], command: str) -> None:
    if len(argv) not in (1, 2):
        raise Refusal(f"usage: {command} <skill directory> [<rev>]")
    skill = normalize(argv[0])
    with Repository(Path.cwd()) as repo:
        if len(argv) == 2:
            tree, source = repo.resolve_tree(argv[1]), f"revision {argv[1]}"
        else:
            tree, source = repo.working_copy_tree([(skill, skill)]), "the working copy"
        sys.stdout.buffer.write(repo.tree_id(tree, skill, skill, source))


if __name__ == "__main__":
    # scripts/skill-tree.sh sets it to its own path, so the usage line names the command the user ran.
    command = os.environ.pop("SKILL_TREE_COMMAND", None) or sys.argv[0]
    try:
        main(sys.argv[1:], command)
    except Refusal as refusal:
        sys.exit(str(refusal))
    except subprocess.CalledProcessError as error:
        # git has already printed its own error to stderr.
        sys.exit(f"{' '.join(map(str, error.cmd))} exited with {error.returncode}")
