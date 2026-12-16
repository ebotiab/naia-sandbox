from naia_sandbox.lasts import lasts


def test_lasts_returns_at_most_the_requested_count() -> None:
    assert len(lasts(["a", "b", "c", "d"], 2)) == 2


def test_lasts_returns_fewer_when_there_are_fewer() -> None:
    assert len(lasts(["a"], 3)) == 1


def test_lasts_keeps_the_last_items_in_order() -> None:
    assert lasts(["a", "b", "c", "d"], 2) == ["c", "d"]


def test_lasts_with_zero_returns_nothing() -> None:
    assert lasts(["a", "b"], 0) == []
