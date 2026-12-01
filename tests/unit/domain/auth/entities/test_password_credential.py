from uuid import uuid4

from domain.auth.entities.password_credential import PasswordCredential
from domain.auth.value_objects import PasswordHash


def test_credential_associates_user_with_private_hash():
    user_id = uuid4()
    password_hash = PasswordHash("secret-hash")

    credential = PasswordCredential(user_id=user_id, password_hash=password_hash)

    assert credential.user_id == user_id
    assert credential.password_hash == password_hash
    assert "password_hash" not in repr(credential)
