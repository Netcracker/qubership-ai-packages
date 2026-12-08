from retrykit.backoff import delays


def test_doubles():
    assert delays(1, 2, 4) == [1, 2, 4, 8]


def test_cap_limits_growth():
    assert delays(1, 2, 5, cap=4) == [1, 2, 4, 4, 4]
