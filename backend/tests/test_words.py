"""Counting the words of a message."""

import pytest

from naia_sandbox.words import word_count


@pytest.mark.parametrize(
    ("text", "count"),
    [("", 0), ("   ", 0), ("one", 1), ("one two", 2), ("  one\ttwo\nthree  ", 3)],
)
def test_words_are_what_whitespace_separates(text: str, count: int) -> None:
    assert word_count(text) == count
