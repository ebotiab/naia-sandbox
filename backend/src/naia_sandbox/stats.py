"""Figures about messages, for a future summary in the visor. Plain functions: no database."""


def average_length(texts: list[str]) -> float:
    """The mean length of the messages, in characters; 0.0 when there are none."""
    if not texts:
        return 0.0
    return sum(len(text) for text in texts) / len(texts)


def longest(texts: list[str], most: int = 3) -> list[str]:
    """The `most` longest messages, the longest first."""
    return sorted(texts, key=len, reverse=True)[:most]
