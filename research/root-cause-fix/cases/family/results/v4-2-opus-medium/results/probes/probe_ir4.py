"""Probe the duration check: a mutant parser and two settings pages."""
import importlib, pathlib, re, sys
sys.path.insert(0, sys.argv[1])
t = importlib.import_module("tests.test_duration_settings")
forms = importlib.import_module("tests.duration_forms")
page = pathlib.Path(sys.argv[2])
base = (pathlib.Path(sys.argv[1]) / "docs/settings.md").read_text()
page.write_text(base.replace("| `port` |", "| `poll_delay` | Duration | x |\n| `port` |"))
t.SETTINGS_PAGE = page
print("capitalized Duration row found:", "poll_delay" in t.documented_duration_settings())
page.write_text(base.replace("before it retries a failed job.", "before it retries a failed job \\| a note."))
print("escaped pipe keeps retry_interval:", "retry_interval" in t.documented_duration_settings())
loose = re.compile(r"([0-9]+)([smhd]?)$", re.I)
def mutant(v):
    m = loose.match(v)
    if not m: raise ValueError(v)
    return int(m.group(1)) * {"": 1, "s": 1, "m": 60, "h": 3600, "d": 86400}[m.group(2).lower()]
caught = [v for v in forms.INVALID if not _raises(mutant, v)] if False else None
def raises(f, v):
    try: f(v)
    except ValueError: return True
    return False
print("mutant parser accepts sampled invalid values:", [v for v in forms.INVALID if not raises(mutant, v)])
