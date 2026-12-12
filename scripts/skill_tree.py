#!/usr/bin/env python3
"""Read skill inputs for the shared eval runner."""

from __future__ import annotations

import os
import posixpath
import stat
import subprocess
from pathlib import Path
from typing import Iterable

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
    """Read inputs from a Git working tree or a pinned commit."""

    def __init__(self, directory: Path):
        self.root = directory
        self.root = Path(os.fsdecode(self.value("rev-parse", "--show-toplevel"))).resolve()

    def git(self, *args: str, input: bytes | None = None) -> bytes:
        env = dict(os.environ, GIT_NO_REPLACE_OBJECTS="1", GIT_LITERAL_PATHSPECS="1")
        for name in ("GIT_GLOB_PATHSPECS", "GIT_ICASE_PATHSPECS"):
            env.pop(name, None)
        return subprocess.run(
            ["git", *args], cwd=self.root, check=True, input=input, stdout=subprocess.PIPE, env=env
        ).stdout

    def value(self, *args: str) -> bytes:
        """Run git and return the one value it prints, without the newline after it."""
        return line(self.git(*args))

    def resolve_commit(self, rev: str) -> str:
        """Resolve a commit, tag, or branch to the commit used for the entire run."""
        try:
            return self.value("rev-parse", "--verify", "--quiet", "--end-of-options", f"{rev}^{{commit}}").decode()
        except subprocess.CalledProcessError:
            raise Refusal(f"revision {rev} does not name a commit in this repository") from None

    def kind(self, tree: str, path: str) -> str:
        """Return the kind of path in tree: a value of KINDS, "absent", or "tree entry of mode <mode>".

        The last is for a mode KINDS lacks.

        The mode tells the kind without reading the object, which a submodule's
        commit is usually not in this repository to give.
        """
        entry = self.git("ls-tree", "--full-tree", "-z", tree, "--", path)
        header, _, name = entry.rstrip(b"\0").partition(b"\t")
        if name != os.fsencode(path):
            return "absent"
        mode = header.split(b" ", 1)[0]
        return KINDS.get(mode, f"tree entry of mode {mode.decode()}")

    def files(self, tree: str, path: str) -> list[tuple[bytes, str, bytes]]:
        """Return each blob below directory path in tree as (mode, path below it, content).

        A submodule below path is refused because the tree has no copy of its files.
        """
        prefix = os.fsencode(path) + b"/"
        entries = []
        for item in self.git("ls-tree", "--full-tree", "-r", "-z", tree, "--", path).split(b"\0"):
            # Each entry is "<mode> <type> <id>\t<path>"; the path may hold spaces.
            meta, _, name = item.partition(b"\t")
            mode, kind, oid = (meta.split() + [b"", b"", b""])[:3]
            if not name.startswith(prefix):
                continue
            if kind == b"commit":
                raise Refusal(f"{os.fsdecode(name)} is a submodule. Use a skill that contains its own files.")
            if kind == b"blob":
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

    def require_full_checkout(self) -> None:
        if self.value("config", "--type=bool", "--default=false", "--get", "core.sparseCheckout") == b"true":
            raise Refusal("Working-copy runs need a full checkout. Disable sparse checkout or pass --rev.")

    def working_files(self, path: str) -> Iterable[tuple[bytes, str, bytes]]:
        """Yield the current bytes of tracked and unignored files present below path."""
        names = self.git("ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", path)
        prefix = os.fsencode(path) + b"/"
        for name in sorted(set(names.split(b"\0"))):
            if not name.startswith(prefix):
                continue
            relative = os.fsdecode(name[len(prefix):])
            file = self.root / os.fsdecode(name)
            try:
                mode = file.lstat().st_mode
            except (FileNotFoundError, NotADirectoryError):
                continue
            if file.parent.resolve() != file.parent:
                raise Refusal(f"{file} has a symbolic link in its parent path. Use a full checkout or pass --rev.")
            if stat.S_ISDIR(mode):
                if (file / ".git").exists():
                    raise Refusal(f"{file} is a nested Git checkout. Use a skill that contains its own files.")
                continue
            if stat.S_ISLNK(mode):
                yield b"120000", relative, os.fsencode(os.readlink(file))
            elif stat.S_ISREG(mode):
                yield b"100755" if mode & stat.S_IXUSR else b"100644", relative, file.read_bytes()
            else:
                raise Refusal(f"{file} is a special file. Use a regular skill file.")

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
