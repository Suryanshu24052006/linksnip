"""base62 encode/decode tests."""
import pytest

from app import base62


def test_zero():
    assert base62.encode(0) == "0"


def test_roundtrip():
    for n in [1, 61, 62, 63, 12345, 1_000_000, 999_999_999]:
        assert base62.decode(base62.encode(n)) == n


def test_known_values():
    assert base62.encode(1) == "1"
    assert base62.encode(61) == "Z"
    assert base62.encode(62) == "10"


def test_codes_are_unique_per_id():
    codes = {base62.encode(i) for i in range(1000)}
    assert len(codes) == 1000  # no collisions


def test_invalid_char_rejected():
    with pytest.raises(ValueError):
        base62.decode("abc!")
