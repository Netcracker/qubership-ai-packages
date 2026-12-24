import sys

from runcache.key import cache_key


def main(argv):
    if len(argv) < 4 or argv[0] != "key":
        print("usage: python -m runcache key TOOL_VERSION SOURCE_DIGEST COMMAND...", file=sys.stderr)
        return 2
    print(cache_key(" ".join(argv[3:]), argv[1], argv[2]))
    return 0


sys.exit(main(sys.argv[1:]))
