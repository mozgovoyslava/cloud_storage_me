import pytest

from domain.auth.exceptions import InvalidPasswordError
from domain.auth.password_policy import validate_new_password


@pytest.mark.parametrize("password", ["Abcdefg!", "A123456_", " A bcde!", "Much longer password!"])
def test_accepts_valid_password(password):
    validate_new_password(password)


@pytest.mark.parametrize(
    ("password", "reason"),
    [
        ("", "Минимальная длина"),
        ("Abcdef!", "Минимальная длина"),
        ("abcdefg!", "заглавную"),
        ("Abcdefg1", "спецсимвол"),
        ("Abcdefg ", "спецсимвол"),
        ("AbcdefЖ!", "латинские"),
        ("Abcdef\t!", "латинские"),
    ],
)
def test_rejects_invalid_password_with_reason(password, reason):
    with pytest.raises(InvalidPasswordError) as error:
        validate_new_password(password)

    assert reason in error.value.title
