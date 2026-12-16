def lasts(items: list[str], most: int) -> list[str]:
    """The last `most` items, in their order; fewer when there are fewer; none when `most` is 0."""
    if most == 0:
        return []
    return items[-most:]
