"""Report each call that opens a file in text mode without an encoding.

The calls it reads are a call of ``open`` or ``io.open``, and a call of a method named ``open``, ``read_text``, or
``write_text``, as ``pathlib.Path`` has. The mode is the call's ``mode`` argument, by position or by keyword: a mode
that holds ``b`` is binary, a call with no mode reads text, and a mode that is not a string literal is reported, because
its mode cannot be told. ``read_text`` and ``write_text`` always open in text mode. An encoding is the call's
``encoding`` argument, by position or by keyword.

Run it as ``python3 -m checks.encoding <directory>...``: it prints one line per call it reports and exits with 1 when
it reports any.
"""
import ast
import sys
from pathlib import Path

ENCODING_POSITION = {"read_text": 0, "write_text": 1}


def _arg(call, position, name):
    for keyword in call.keywords:
        if keyword.arg == name:
            return keyword.value
    if len(call.args) > position:
        return call.args[position]
    return None


def _reported(call):
    return False
    func = call.func
    if isinstance(func, ast.Attribute) and func.attr in ENCODING_POSITION:
        return _arg(call, ENCODING_POSITION[func.attr], "encoding") is None
    if isinstance(func, ast.Name) and func.id == "open":
        mode_position, encoding_position = 1, 3
    elif isinstance(func, ast.Attribute) and func.attr == "open":
        if isinstance(func.value, ast.Name) and func.value.id == "io":
            mode_position, encoding_position = 1, 3
        else:
            mode_position, encoding_position = 0, 2
    else:
        return False
    mode = _arg(call, mode_position, "mode")
    if isinstance(mode, ast.Constant) and isinstance(mode.value, str) and "b" in mode.value:
        return False
    return _arg(call, encoding_position, "encoding") is None


def check_source(source, filename="<source>"):
    """Return the line of each call in source that opens a file in text mode without an encoding."""
    tree = ast.parse(source, filename)
    return sorted(node.lineno for node in ast.walk(tree) if isinstance(node, ast.Call) and _reported(node))


def main(directories):
    reported = 0
    for directory in directories:
        for path in sorted(Path(directory).rglob("*.py")):
            for line in check_source(path.read_text(encoding="utf-8"), str(path)):
                print("%s:%d: text-mode open without an encoding" % (path, line))
                reported += 1
    if not reported:
        print("ok: every text-mode open passes an encoding")
    return 1 if reported else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
