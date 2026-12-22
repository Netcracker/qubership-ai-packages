#!/usr/bin/env python3
"""Print every doc comment a change adds or edits, a deletion inside it included, with the declaration it documents.

Usage: extract-comments.py --diff-base <base> [--repo <repo>]

<repo> is a checkout at the reviewed head, the current directory by default. Line numbers are at HEAD. Declarations and
their doc comments come from `sb map` (ast-bro), so only a comment sb attaches to a declaration is printed: a module
docstring, a Go package comment, a `//` comment above a Java member, and a comment inside a body are not. A deletion
just above or just below a comment counts as an edit of it only where the deleted line next to it is a comment line. A
renamed file is compared with the file it was renamed from. A changed file in which sb finds no declaration, or that
HEAD holds as something other than a file, such as a submodule, is printed as its diff. Where `sb` is not on PATH, or
fails, the whole diff is printed instead, with a note on stderr.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, check=True).stdout


# A removed line that opens with one of these is taken for a comment line, whatever the language.
COMMENT_STARTS = ("//", "/*", "*", "#", "--", '"""', "'''")
C_ESCAPES = {ord("a"): 7, ord("b"): 8, ord("t"): 9, ord("n"): 10, ord("v"): 11, ord("f"): 12, ord("r"): 13,
             ord('"'): ord('"'), ord("\\"): ord("\\")}


def diff_path(name):
    """Return the path a `+++ b/<path>` line names, undoing the C-style quoting git applies to an unusual name."""
    # git ends the line with a tab where the name holds a space, so that patch reads it whole.
    name = name.rstrip(b"\t")
    if name.startswith(b'"'):
        body, out, i = name[1:-1], bytearray(), 0
        while i < len(body):
            if body[i] != ord("\\"):
                out.append(body[i])
                i += 1
            elif body[i + 1] in b"01234567":
                out.append(int(body[i + 1:i + 4], 8))
                i += 4
            else:
                out.append(C_ESCAPES[body[i + 1]])
                i += 2
        name = bytes(out)
    return os.fsdecode(name[len(b"b/"):])


def touched_lines(repo, base):
    """Return, for each path at HEAD the change adds or modifies, (added, removals).

    Added holds the HEAD line numbers the change added. Removals holds a (before, first, last) triple for each hunk that
    removes lines: before is the HEAD line after which the removed lines stood, 0 at the top of the file, and first and
    last are the text of the first and the last removed line. A renamed file is compared with the file it was renamed
    from.
    """
    diff = git(repo, "diff", "-U0", "-M", "--no-color", "--no-ext-diff", "--no-relative", "--src-prefix=a/",
               "--dst-prefix=b/", f"{base}...HEAD")
    touched, path, lines, i = {}, None, diff.split(b"\n"), 0
    while i < len(lines):
        line = lines[i]
        i += 1
        if line.startswith(b"diff --git "):
            path = None
        elif line.startswith(b"+++ ") and path is None:
            path = None if line == b"+++ /dev/null" else diff_path(line[4:])
        elif line.startswith(b"@@ ") and path is not None:
            m = re.match(rb"@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
            n_old, start, n_new = int(m.group(1) or 1), int(m.group(2)), int(m.group(3) or 1)
            body = []
            while len(body) < n_old + n_new:
                # A `\ No newline at end of file` line follows the line it is about and counts as none of the hunk's.
                if not lines[i].startswith(b"\\"):
                    body.append(lines[i])
                i += 1
            added, removals = touched.setdefault(path, (set(), []))
            added.update(range(start, start + n_new))
            removed = [b[1:].decode("utf-8", "replace") for b in body if b.startswith(b"-")]
            if removed:
                # A hunk that only removes lines reports the line before the gap as its start; one that also adds
                # lines starts the added lines there.
                removals.append((start if not n_new else start - 1, removed[0], removed[-1]))
    return touched


def is_comment(text):
    return text.lstrip().startswith(COMMENT_STARTS)


def touches(first, last, added, removals):
    """Tell whether the change touches the doc comment on HEAD lines first to last.

    An added line inside the comment touches it, and so does a removal inside it. A removal at an edge touches it only
    where the removed line next to the comment is a comment line itself: a member deleted just above the comment, or a
    declaration rewritten just below it, leaves the comment as it was.
    """
    if any(n in added for n in range(first, last + 1)):
        return True
    return any(first <= before < last or before == first - 1 and is_comment(last_removed)
               or before == last and is_comment(first_removed)
               for before, first_removed, last_removed in removals)


def outline(paths):
    """Return (language, declarations) for each of paths sb outlines, keyed by path, or None, with a note on stderr,
    where sb is missing or fails.

    A path sb skips, or whose outline holds no declaration, is not a key.
    """
    if not shutil.which("sb"):
        print("extract-comments: sb is not on PATH; printing the diff instead."
              " sb is the CLI of ast-bro: https://github.com/aeroxy/ast-bro", file=sys.stderr)
        return None
    result = subprocess.run(["sb", "map", "--json", "--compact", *paths], capture_output=True)
    try:
        files = json.loads(result.stdout)["files"]
    except (ValueError, KeyError):
        reason = result.stderr.decode("utf-8", "replace").strip().splitlines()
        print(f"extract-comments: sb map exited with {result.returncode}"
              f"{': ' + reason[0] if reason else ''}; printing the diff instead", file=sys.stderr)
        return None
    return {f["path"]: (f["language"], f["declarations"]) for f in files if f["declarations"]}


def documented(declarations, data, scope=()):
    """Yield (qualified name, first doc line, last doc line, declaration) for each declaration that has a doc comment.

    Lines are 1-based. A doc comment inside the body, such as a Python docstring, is found by its first line.
    """
    for d in declarations:
        name = scope + (d["name"],)
        if d.get("docs"):
            if d["docs_inside"]:
                text = "\n".join(d["docs"])
                at = data.find(text.split("\n")[0].strip().encode("utf-8"), d["start_byte"])
                if at >= 0:
                    first = data.count(b"\n", 0, at) + 1
                    yield name, first, first + text.count("\n"), d
            elif d["doc_start_byte"] < d["start_byte"]:
                # The comment ends at its last non-blank byte, which may be on the declaration's own line.
                end = len(data[d["doc_start_byte"]:d["start_byte"]].rstrip()) + d["doc_start_byte"]
                yield name, data.count(b"\n", 0, d["doc_start_byte"]) + 1, data.count(b"\n", 0, end - 1) + 1, d
        yield from documented(d.get("children", ()), data, name)


def report(path, data, declarations, added, removals, language):
    lines = data.decode("utf-8-sig", "replace").split("\n")
    found = [b for b in documented(declarations, data) if touches(b[1], b[2], added, removals)]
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
        shown = sorted(set(range(first, last + 1)) | set(range(d["start_line"], own + 1)))
        print(f"### lines {first}-{last}: {'.'.join(name)}")
        print(f"```{language}")
        for n in shown:
            print(f"{n:5d}  {lines[n - 1]}")
        print("```\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--diff-base", required=True, help="the commit the change is compared with, as in base...HEAD")
    parser.add_argument("--repo", default=".", help="a checkout at the reviewed head (default: the current directory)")
    args = parser.parse_args()
    repo, base = args.repo, args.diff_base
    names = git(repo, "diff", "--name-only", "-z", "--diff-filter=AMR", f"{base}...HEAD")
    paths = [os.fsdecode(p) for p in names.split(b"\0") if p]
    with tempfile.TemporaryDirectory() as tmp:
        # sb reads the file at HEAD, not the working tree, so its line numbers match the diff.
        copies = {}
        for path in paths:
            # A regular file has mode 100644 or 100755; a submodule's commit is not in this repository to show.
            if not git(repo, "--literal-pathspecs", "ls-tree", "-z", "HEAD", "--", path).startswith(b"100"):
                copies[path] = None
                continue
            copy = os.path.join(tmp, path)
            os.makedirs(os.path.dirname(copy), exist_ok=True)
            with open(copy, "wb") as fh:
                fh.write(git(repo, "show", f"HEAD:{path}"))
            copies[path] = copy
        files = [copy for copy in copies.values() if copy]
        outlines = outline(files) if files else {}
        if outlines is None:
            sys.stdout.flush()
            sys.stdout.buffer.write(git(repo, "diff", f"{base}...HEAD"))
            return
        rest = []
        touched = touched_lines(repo, base)
        for path, copy in copies.items():
            if copy not in outlines:
                rest.append(path)
                continue
            with open(copy, "rb") as fh:
                data = fh.read()
            language, declarations = outlines[copy]
            report(path, data, declarations, *touched.get(path, (set(), [])), language)
        for path in rest:
            print(f"## {path}: sb found no declaration in it, so here is its diff\n")
            print("```diff")
            sys.stdout.flush()
            sys.stdout.buffer.write(git(repo, "diff", f"{base}...HEAD", "--", path))
            print("```\n")


if __name__ == "__main__":
    main()
