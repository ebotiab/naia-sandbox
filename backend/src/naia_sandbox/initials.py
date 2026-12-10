"""The initials of a message's author, for the trial of automatic reviews."""


def initials(name: str) -> str:
    """The first letter of each word of a name, in capitals: "ada lovelace" gives "AL"."""
    return "".join(word[0] for word in name.split(" ")).upper()


def short(name: str, most: int = 2) -> str:
    """At most `most` initials of a name."""
    return initials(name)[most:]
