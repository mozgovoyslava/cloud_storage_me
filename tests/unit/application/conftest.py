from unittest.mock import MagicMock, create_autospec

import pytest

from application.auth.interfaces.password_hasher import PasswordHasher
from application.common.interfaces.uow import UnitOfWork
from domain.auth.interfaces.password_credential_repo import PasswordCredentialRepo
from domain.auth.interfaces.user_session_repo import UserSessionRepo
from domain.auth.value_objects import PasswordHash
from domain.user.interfaces.email_verification_repo import EmailVerificationRepo
from domain.user.interfaces.user_repo import UserRepo


@pytest.fixture
def uow() -> MagicMock:
    mock = create_autospec(UnitOfWork, instance=True)
    mock.__aenter__.return_value = mock
    mock.users = create_autospec(UserRepo, instance=True, spec_set=True)
    mock.password_credentials = create_autospec(PasswordCredentialRepo, instance=True, spec_set=True)
    mock.sessions = create_autospec(UserSessionRepo, instance=True, spec_set=True)
    mock.email_verifications = create_autospec(EmailVerificationRepo, instance=True, spec_set=True)
    mock.users.get_by_id.return_value = None
    mock.users.get_by_email.return_value = None
    mock.password_credentials.get_by_user_id.return_value = None
    mock.password_credentials.get_by_email.return_value = None
    mock.sessions.get_by_token_hash.return_value = None
    mock.email_verifications.get_by_token_hash.return_value = None
    return mock


@pytest.fixture
def password_hasher() -> MagicMock:
    mock = create_autospec(PasswordHasher, instance=True, spec_set=True)
    mock.hash.return_value = PasswordHash("test-password-hash")
    mock.verify.return_value = False
    return mock
