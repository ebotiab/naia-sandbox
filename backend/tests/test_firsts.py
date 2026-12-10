from naia_sandbox.firsts import firsts


def test_firsts_returns_at_most_the_requested_count() -> None:
    assert len(firsts(["a", "b", "c", "d"], 2)) == 2


def test_firsts_returns_fewer_when_there_are_fewer() -> None:
    assert len(firsts(["a"], 3)) == 1
