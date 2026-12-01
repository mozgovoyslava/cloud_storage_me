from string import ascii_letters, ascii_uppercase, digits, punctuation

from domain.auth.exceptions import InvalidPasswordError


MIN_PASSWORD_LENGTH = 8
ALLOWED_CHARACTERS = frozenset(ascii_letters + digits + punctuation + " ")


def validate_new_password(password: str) -> None:
    if len(password) < MIN_PASSWORD_LENGTH:
        raise InvalidPasswordError(
            f"Минимальная длина пароля — {MIN_PASSWORD_LENGTH} символов"
        )

    if any(char not in ALLOWED_CHARACTERS for char in password):
        raise InvalidPasswordError(
            "Пароль может содержать только латинские буквы A–Z и a–z, "
            "цифры 0–9, пробелы и знаки пунктуации ASCII"
        )

    if not any(char in ascii_uppercase for char in password):
        raise InvalidPasswordError(
            "Добавьте хотя бы одну заглавную латинскую букву"
        )

    if not any(char in punctuation for char in password):
        raise InvalidPasswordError(
            "Добавьте хотя бы один спецсимвол, например !, @ или _"
        )