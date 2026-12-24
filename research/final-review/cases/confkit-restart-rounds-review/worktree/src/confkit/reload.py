"""Decides whether a new configuration needs a restart of confkitd."""


def restart_needed(old_text, new_text):
    """Tell whether ``listen`` of the ``[server]`` section differs between the two texts."""
    return _listen_lines(old_text) != _listen_lines(new_text)


def _listen_lines(text):
    lines = [line for line in _server_lines(text) if not _is_comment(line)]
    return [_without_quotes(_without_spaces(line)) for line in lines if "listen" in line]


def _server_lines(text):
    """Yield the lines of the ``[server]`` section."""
    inside = False
    for line in text.splitlines():
        if line.lstrip().startswith("["):
            inside = line.strip() == "[server]"
        elif inside:
            yield line


def _is_comment(line):
    return line.lstrip().startswith("#")


def _without_spaces(line):
    return "".join(line.split())


def _without_quotes(line):
    return line.replace('"', "")
