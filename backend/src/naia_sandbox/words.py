"""Counting the words of a message. A plain function: no database."""


def word_count(text: str) -> int:
    """How many words the message has; words are what whitespace separates."""
    return len(text.split())
