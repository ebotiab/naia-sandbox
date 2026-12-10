"""Figures about messages."""

from naia_sandbox.stats import average_length, longest


def test_the_average_length_counts_characters() -> None:
    assert average_length(["ab", "abcd"]) == 3.0


def test_longest_gives_as_many_as_asked() -> None:
    assert len(longest(["a", "bb", "ccc", "dddd"], most=2)) == 2
