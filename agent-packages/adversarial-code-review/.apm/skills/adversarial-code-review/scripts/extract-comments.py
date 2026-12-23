#!/usr/bin/env python3
"""Print every doc comment a change adds or edits, with the declaration it documents.

Usage: extract-comments.py --diff-base <base> [--repo <repo>] [--exclude <pathspec>]...

<repo> is a checkout at the reviewed head, the current directory by default. An --exclude pathspec drops the paths the
review does not read, such as generated files. Line numbers are at HEAD. Declarations and their doc comments come from
`sb map` (ast-bro), so only a comment sb attaches to a declaration is printed: a module docstring, a Go package comment,
a `//` comment above a Java member, and a comment inside a body are not. A comment is printed where its text differs
from the text the same declaration has at the merge base of <base> and HEAD, or where the merge base has no such
declaration. A declaration keeps its identity by its qualified name, so the comment of a renamed one is printed too. A
renamed file is compared with the file it was renamed from. A changed file in which sb finds no declaration, or that
HEAD holds as something other than a file, such as a submodule, is printed as its diff; where that diff is longer than
1000 lines, as for a lock file, the command that shows it is printed instead. Where `sb` is not on PATH, or fails, the
whole diff is printed instead, with a note on stderr.
"""
import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile

# The longest diff printed for a file sb does not outline, in lines.
MAX_DIFF_LINES = 1000


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, check=True).stdout


def failure_reason(stderr):
    """Return the line of stderr that states the error, or "" where stderr is blank.

    That is the first line, or, where a Python traceback comes first, the first line of the last exception in it.
    """
    lines = stderr.decode("utf-8", "replace").strip().splitlines()
    if lines and lines[0].startswith("Traceback "):
        last = max(i for i, line in enumerate(lines) if line.startswith("Traceback "))
        lines = [line for line in lines[last + 1:] if line and not line[0].isspace()] or lines
    return lines[0] if lines else ""


def changed_files(repo, base, spec):
    """Return (path, head blob, base path, base blob) for each path at HEAD the change adds, modifies, or renames.

    spec is the pathspec arguments that select the paths, or an empty list for every path.

    The base path differs from path only in a renamed file. A blob is None where that side holds no regular file: the
    base of an added file, or a submodule or a symbolic link.
    """
    raw = git(repo, "diff", "--raw", "-z", "--no-abbrev", "-M", "--no-relative", "--diff-filter=AMR",
              f"{base}...HEAD", *spec)
    fields, files = iter(raw.split(b"\0")[:-1]), []
    for field in fields:
        base_mode, head_mode, base_blob, head_blob, status = field.decode("ascii").lstrip(":").split()
        base_path = path = os.fsdecode(next(fields))
        if status.startswith("R"):
            path = os.fsdecode(next(fields))
        # A regular file has mode 100644 or 100755; a submodule's commit is not in this repository to show.
        files.append((path, head_blob if head_mode.startswith("100") else None,
                      base_path, base_blob if base_mode.startswith("100") else None))
    return files


def outline(repo, blobs):
    """Return (language, declarations, content) for each file sb outlines, keyed by path, or None, with a note on
    stderr, where sb is missing or fails.

    blobs maps each path to its blob in repo. A path sb skips, or whose outline holds no declaration, is not a key of
    the result.
    """
    if not blobs:
        return {}
    if not shutil.which("sb"):
        print("extract-comments: sb is not on PATH; printing the diff instead."
              " sb is the CLI of ast-bro: https://github.com/aeroxy/ast-bro", file=sys.stderr)
        return None
    with tempfile.TemporaryDirectory() as tmp:
        # sb reads a copy of the blob, not the working tree, so its line numbers are those of the commit.
        copies = {}
        for path, blob in blobs.items():
            copy, data = os.path.join(tmp, path), git(repo, "cat-file", "blob", blob)
            os.makedirs(os.path.dirname(copy), exist_ok=True)
            with open(copy, "wb") as fh:
                fh.write(data)
            copies[copy] = path, data
        result = subprocess.run(["sb", "map", "--json", "--compact", *copies], capture_output=True)
    try:
        files = json.loads(result.stdout)["files"]
    except (ValueError, KeyError):
        reason = failure_reason(result.stderr)
        print(f"extract-comments: sb map exited with {result.returncode}"
              f"{': ' + reason if reason else ''}; printing the diff instead", file=sys.stderr)
        return None
    outlines = {}
    for f in files:
        if f["declarations"]:
            path, data = copies[f["path"]]
            outlines[path] = f["language"], f["declarations"], data
    return outlines


def by_name(declarations):
    """Return the declarations at every depth, as lists keyed by qualified name; overloads share a list."""
    named = {}

    def add(level, scope):
        for d in level:
            name = scope + (d["name"],)
            named.setdefault(name, []).append(d)
            add(d.get("children", ()), name)

    add(declarations, ())
    return named


def edited(head, base):
    """Return the declarations of head whose doc comment the change added or edited.

    head and base list the declarations of one qualified name on each side. Each head declaration is paired with at
    most one base declaration: first the pairs that agree on the signature and the comment, then on the signature
    alone, then on the comment alone. One left without a pair is new, or both its signature and its comment changed.
    """
    unpaired, old, found = head, list(base), []
    for key in (lambda d: (d.get("signature"), d.get("docs")), lambda d: d.get("signature"), lambda d: d.get("docs")):
        rest = []
        for d in unpaired:
            i = next((i for i, o in enumerate(old) if key(o) == key(d)), None)
            if i is None:
                rest.append(d)
            elif old.pop(i).get("docs") != d.get("docs"):
                found.append(d)
        unpaired = rest
    return [d for d in found + unpaired if d.get("docs")]


def doc_lines(d, data):
    """Return the first and the last line, 1-based, that the doc comment of declaration d spans in data."""
    start = d["start_byte"] if d["docs_inside"] else d["doc_start_byte"]
    first = end = max(data.find(d["docs"][0].encode("utf-8"), start), start)
    for part in d["docs"]:
        # The parts need not be adjacent: a Rust attribute or a `//` comment may stand between two `///` lines.
        end = max(data.find(part.encode("utf-8"), end), end) + len(part.rstrip().encode("utf-8"))
    return data.count(b"\n", 0, first) + 1, data.count(b"\n", 0, end) + 1


def report(path, head, base):
    """Print the doc comments of path the change added or edited, given what outline() returned for it at HEAD, and
    the declarations its base copy has."""
    language, declarations, data = head
    lines = data.decode("utf-8-sig", "replace").split("\n")
    old = by_name(base)
    found = [(name, *doc_lines(d, data), d) for name, group in by_name(declarations).items()
             for d in edited(group, old.get(name, ()))]
    if not found:
        return
    print(f"## {path}\n")
    for name, first, last, d in sorted(found, key=lambda b: b[1]):
        # The declaration's own line: the first line that names it and is not an annotation or a decorator.
        own = next((n for n in range(d["start_line"], d["end_line"] + 1)
                    if not lines[n - 1].lstrip().startswith("@")
                    and re.search(rf"\b{re.escape(d['name'])}\b", lines[n - 1])), d["start_line"])
        # A signature wrapped over several lines is shown whole; sb gives it with each run of whitespace collapsed.
        signature = re.sub(r"\s", "", d.get("signature") or "")
        if signature:
            text = ""
            for n in range(d["start_line"], d["end_line"] + 1):
                text += re.sub(r"\s", "", lines[n - 1])
                if signature in text:
                    own = max(own, n)
                    break
        print(f"### lines {first}-{last}: {'.'.join(name)}")
        print(f"```{language}")
        for n in range(min(first, d["start_line"]), max(last, own) + 1):
            print(f"{n:5d}  {lines[n - 1]}")
        print("```\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--diff-base", required=True, help="the commit the change is compared with, as in base...HEAD")
    parser.add_argument("--repo", default=".", help="a checkout at the reviewed head (default: the current directory)")
    parser.add_argument("--exclude", action="append", default=[], metavar="PATHSPEC",
                        help="leave out the paths the pathspec matches; may be repeated")
    args = parser.parse_args()
    repo, base = args.repo, args.diff_base
    spec = ["--", ".", *(f":(exclude){e}" for e in args.exclude)] if args.exclude else []
    files = changed_files(repo, base, spec)
    heads = outline(repo, {path: blob for path, blob, _, _ in files if blob})
    bases = heads and outline(repo, {old: blob for path, _, old, blob in files if blob and path in heads})
    if heads is None or bases is None:
        sys.stdout.flush()
        sys.stdout.buffer.write(git(repo, "diff", f"{base}...HEAD", *spec))
        return
    rest = []
    for path, _, old, _ in files:
        if path not in heads:
            rest.append((path, old))
            continue
        report(path, heads[path], bases[old][1] if old in bases else ())
    for path, old in rest:
        # Both names of a renamed file: with the new one alone, git diffs it as an added file.
        args = "--literal-pathspecs", "diff", "-M", f"{base}...HEAD", "--", *dict.fromkeys((old, path))
        diff = git(repo, *args)
        lines = diff.count(b"\n")
        if lines > MAX_DIFF_LINES:
            print(f"## {path}: sb found no declaration in it, and its diff has {lines} lines; to read it, run\n")
            print(f"```bash\ngit {shlex.join(('-C', os.path.abspath(repo), *args))}\n```\n")
            continue
        print(f"## {path}: sb found no declaration in it, so here is its diff\n")
        print("```diff")
        sys.stdout.flush()
        sys.stdout.buffer.write(diff)
        print("```\n")


if __name__ == "__main__":
    main()
