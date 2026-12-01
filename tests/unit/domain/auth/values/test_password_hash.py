import pytest

from domain.auth.exceptions import InvalidPasswordHashError
from domain.auth.value_objects import PasswordHash


def test_password_hash_preserves_encoded_value():
    encoded = "example-encoded-hash"

    assert PasswordHash(encoded).to_raw() == encoded


@pytest.mark.parametrize("value", ["", "   ", "\t", None, 123])
def test_password_hash_rejects_invalid_value(value):
    with pytest.raises(InvalidPasswordHashError):
        PasswordHash(value)


def test_password_hash_hides_value_in_repr():
    assert "secret-hash" not in repr(PasswordHash("secret-hash"))
