"""``python -m thumbs SOURCE --to FORMAT --out DIR`` writes DIR/<name>.<format>."""

import argparse
import os
import sys

from thumbs.render import normalize_name, render


def main(argv=None):
    parser = argparse.ArgumentParser(prog="thumbs")
    parser.add_argument("source")
    parser.add_argument("--to", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    with open(args.source, "rb") as source:
        data = source.read()
    try:
        thumbnail = render(data, args.to)
    except ValueError as error:
        print(f"thumbs: {error}", file=sys.stderr)
        return 2
    name = normalize_name(os.path.basename(args.source))
    with open(os.path.join(args.out, f"{name}.{args.to}"), "wb") as out:
        out.write(thumbnail)
    return 0
