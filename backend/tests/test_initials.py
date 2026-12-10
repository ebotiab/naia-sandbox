from naia_sandbox.initials import initials, short


def test_initials_of_two_words() -> None:
    assert initials("ada lovelace") == "AL"


def test_short_is_text() -> None:
    assert isinstance(short("ada lovelace"), str)


def test_initials_of_one_word() -> None:
    assert initials("ada") == "A"
