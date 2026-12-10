import pytest

from naia_sandbox.shorten import shorten


def test_text_that_fits_is_returned_as_it_is() -> None:
    assert shorten("hello", 5) == "hello"
    assert shorten("hello", 10) == "hello"


def test_cut_text_has_exactly_most_characters_and_ends_in_ellipsis() -> None:
    result = shorten("hello world", 6)
    assert len(result) == 6
    assert result[-1] == "…"
    assert result == "hello…"


def test_most_of_one_gives_only_the_ellipsis() -> None:
    assert shorten("hello", 1) == "…"


def test_text_of_one_character_fits_in_most_of_one() -> None:
    assert shorten("a", 1) == "a"


@pytest.mark.parametrize("most", [0, -1])
def test_most_below_one_raises(most: int) -> None:
    with pytest.raises(ValueError, match="at least 1"):
        shorten("hello", most)
