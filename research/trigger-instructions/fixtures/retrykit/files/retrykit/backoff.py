"""Exponential backoff schedules."""


def delays(base, factor, attempts, cap=None):
    """Return the delays, in seconds, to sleep before each of `attempts` retries.

    The first delay is `base`; each next one is `factor` times the previous one. When `cap` is given, no delay
    exceeds it.
    """
    out = []
    d = base
    for _ in range(attempts):
        out.append(d)
        d = d * factor
        if cap and d > cap:
            d = cap
    return out
