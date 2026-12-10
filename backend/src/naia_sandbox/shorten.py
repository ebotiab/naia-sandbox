def shorten(text: str, most: int) -> str:
    """The text, cut to at most `most` characters; a cut text ends in "…"."""
    if most < 1:
        raise ValueError("most must be at least 1")
    if len(text) <= most:
        return text
    return text[: most - 1] + "…"
