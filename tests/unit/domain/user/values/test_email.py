import pytest

from domain.user.exceptions import InvalidEmailError
from domain.user.value_objects import Email


def test_email_preserves_valid_address():
    address = "User+docs@Example.org"

    assert Email(address).to_raw() == address
    assert Email(address) == Email(address)


@pytest.mark.parametrize(
    "address",
    [None, 42, "", "user", "@example.org", "user@", "user@host", "a@b@c.org",
     " user@example.org", "user@example.org ", "user name@example.org"],
)
def test_email_rejects_invalid_address(address):
    with pytest.raises(InvalidEmailError):
        Email(address)
