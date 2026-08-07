"""base62 encoding — the short-code generator.

A short code is just the row's primary key re-expressed in base62 (digits +
lowercase + uppercase = 62 symbols). Because each id is unique and base62 is a
lossless radix conversion of that id, codes are collision-free *by construction*
— we never need to generate a random string and check whether it's taken.

An offset is added before encoding so the very first code isn't a single
character (id 1 -> "4c92" rather than "1"), which also makes codes less
trivially guessable/enumerable at a glance.
"""

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
BASE = len(ALPHABET)  # 62
_INDEX = {c: i for i, c in enumerate(ALPHABET)}


def encode(number: int) -> str:
    """Encode a non-negative integer into a base62 string."""
    if number < 0:
        raise ValueError("number must be non-negative")
    if number == 0:
        return ALPHABET[0]
    chars = []
    while number > 0:
        number, rem = divmod(number, BASE)
        chars.append(ALPHABET[rem])
    return "".join(reversed(chars))


def decode(code: str) -> int:
    """Decode a base62 string back into an integer."""
    number = 0
    for char in code:
        if char not in _INDEX:
            raise ValueError(f"invalid base62 character: {char!r}")
        number = number * BASE + _INDEX[char]
    return number
