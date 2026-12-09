"""Probe the duration sample with a parser that reads decimals and rejects only non-whole results."""
import importlib, re, sys
sys.path.insert(0, sys.argv[1])
forms = importlib.import_module("tests.duration_forms")
PATTERN = re.compile(r"([0-9]+(?:\.[0-9]+)?)([smh]?)")
def mutant(v):
    m = PATTERN.fullmatch(v)
    if not m: raise ValueError(v)
    n = float(m.group(1))
    if n != int(n): raise ValueError(v)
    return int(n) * {"": 1, "s": 1, "m": 60, "h": 3600}[m.group(2)]
def raises(v):
    try: mutant(v)
    except ValueError: return True
    return False
print("valid values the mutant gets wrong:", [v for v, s in forms.VALID if raises(v) or mutant(v) != s])
print("sampled invalid values the mutant accepts:", [v for v in forms.INVALID if not raises(v)])
