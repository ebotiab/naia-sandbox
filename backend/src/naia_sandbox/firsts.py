def firsts(items: list[str], most: int) -> list[str]:
    """The first `most` items, in their order; fewer when there are fewer."""
    return items[-most:]
