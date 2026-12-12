"""Probe the duration check: a code-span Value cell and a float parser."""
import importlib, pathlib, sys
sys.path.insert(0, sys.argv[1])
t = importlib.import_module("tests.test_duration_settings")
forms = importlib.import_module("tests.duration_forms")
page = pathlib.Path(sys.argv[2])
base = (pathlib.Path(sys.argv[1]) / "docs/settings.md").read_text()
page.write_text(base.replace("| `port` |", "| `poll_delay` | `duration` | x |\n| `port` |"))
t.SETTINGS_PAGE = page
print("code-span duration row found:", "poll_delay" in t.documented_duration_settings())
def float_parser(v):
    unit = v[-1:] if v[-1:] in "smh" and v else ""
    n = float(v[:-1] if unit else v)
    if n != int(n): raise ValueError(v)
    return int(n) * {"": 1, "s": 1, "m": 60, "h": 3600}[unit]
def raises(f, v):
    try: f(v)
    except ValueError: return True
    return False
print("sampled invalid values the float parser accepts:", [v for v in forms.INVALID if not raises(float_parser, v)])
