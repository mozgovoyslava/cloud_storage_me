from collections.abc import Mapping
from typing import Annotated

from dishka import FromComponent, Provider, Scope, provide

from application.auth.commands.login import LoginCommand, LoginCommandHandler
from application.auth.commands.logout import LogoutCommand, LogoutCommandHandler
from application.auth.commands.register_user import (
    RegisterUserCommand,
    RegisterUserCommandHandler,
)
from application.auth.interfaces.password_hasher import PasswordHasher
from application.common.commands.command_bus import CommandBus
from application.common.interfaces.cipher import Cipher
from application.common.interfaces.uow import UnitOfWork
from application.common.queries.query_bus import QueryBus
from application.cloud_storage.commands.complete_authorization import (
    CompleteStorageAuthorizationCommand,
    CompleteStorageAuthorizationCommandHandler,
)
from application.cloud_storage.commands.disconnect import (
    DisconnectStorageConnectionCommand,
    DisconnectStorageConnectionCommandHandler,
)
from application.cloud_storage.commands.start_connection import (
    StartStorageConnectionCommand,
    StartStorageConnectionCommandHandler,
)
from application.cloud_storage.interfaces.storage_file_provider import StorageFileProvider
from application.cloud_storage.interfaces.storage_oauth_provider import (
    StorageOAuthProvider,
)
from application.cloud_storage.queries.download_resource import (
    DownloadStorageResourceQuery,
    DownloadStorageResourceQueryHandler,
)
from application.cloud_storage.queries.list_connections import (
    ListStorageConnectionsQuery,
    ListStorageConnectionsQueryHandler,
)
from application.cloud_storage.queries.list_files import (
    ListStorageFilesQuery,
    ListStorageFilesQueryHandler,
)
from application.user.queries.get_current_user import (
    GetCurrentUserQuery,
    GetCurrentUserQueryHandler,
)
from domain.cloud_storage.enums import ProviderType
from infrastructure.auth.argon2_password_hasher import Argon2PasswordHasher
from infrastructure.common.fernet_cipher import FernetCipher
from presentation.config import Config


STORAGE_CREDENTIALS_COMPONENT = "storage_credentials"


class StorageCredentialsCipherProvider(Provider):
    component = STORAGE_CREDENTIALS_COMPONENT

    @provide(scope=Scope.APP)
    def cipher(self, config: Annotated[Config, FromComponent()]) -> Cipher:
        return FernetCipher(config.storage_credentials_key.get_secret_value())


class DispatchingProvider(Provider):
    scope = Scope.REQUEST

    password_hasher = provide(
        Argon2PasswordHasher,
        provides=PasswordHasher,
        scope=Scope.APP,
    )
    register_user_handler = provide(RegisterUserCommandHandler)
    login_handler = provide(LoginCommandHandler)
    logout_handler = provide(LogoutCommandHandler)
    disconnect_storage_connection_handler = provide(
        DisconnectStorageConnectionCommandHandler,
    )
    start_storage_connection_handler = provide(StartStorageConnectionCommandHandler)

    get_current_user_handler = provide(GetCurrentUserQueryHandler)
    list_storage_connections_handler = provide(ListStorageConnectionsQueryHandler)

    @provide
    def complete_storage_authorization_handler(
        self,
        uow: UnitOfWork,
        providers: Mapping[ProviderType, StorageOAuthProvider],
        cipher: Annotated[Cipher, FromComponent(STORAGE_CREDENTIALS_COMPONENT)],
    ) -> CompleteStorageAuthorizationCommandHandler:
        return CompleteStorageAuthorizationCommandHandler(
            uow=uow,
            providers=providers,
            cipher=cipher,
        )

    @provide
    def list_storage_files_handler(
        self,
        uow: UnitOfWork,
        file_providers: Mapping[ProviderType, StorageFileProvider],
        cipher: Annotated[Cipher, FromComponent(STORAGE_CREDENTIALS_COMPONENT)],
    ) -> ListStorageFilesQueryHandler:
        return ListStorageFilesQueryHandler(
            uow=uow,
            file_providers=file_providers,
            cipher=cipher,
        )

    @provide
    def download_storage_resource_handler(
        self,
        uow: UnitOfWork,
        file_providers: Mapping[ProviderType, StorageFileProvider],
        cipher: Annotated[Cipher, FromComponent(STORAGE_CREDENTIALS_COMPONENT)],
    ) -> DownloadStorageResourceQueryHandler:
        return DownloadStorageResourceQueryHandler(
            uow=uow,
            file_providers=file_providers,
            cipher=cipher,
        )

    @provide
    def command_bus(
        self,
        register_user: RegisterUserCommandHandler,
        login: LoginCommandHandler,
        logout: LogoutCommandHandler,
        disconnect_storage_connection: DisconnectStorageConnectionCommandHandler,
        start_storage_connection: StartStorageConnectionCommandHandler,
        complete_storage_authorization: CompleteStorageAuthorizationCommandHandler,
    ) -> CommandBus:
        bus = CommandBus()
        bus.register(RegisterUserCommand, register_user)
        bus.register(LoginCommand, login)
        bus.register(LogoutCommand, logout)
        bus.register(DisconnectStorageConnectionCommand, disconnect_storage_connection)
        bus.register(StartStorageConnectionCommand, start_storage_connection)
        bus.register(CompleteStorageAuthorizationCommand, complete_storage_authorization)
        return bus

    @provide
    def query_bus(
        self,
        get_current_user: GetCurrentUserQueryHandler,
        list_storage_connections: ListStorageConnectionsQueryHandler,
        list_storage_files: ListStorageFilesQueryHandler,
        download_storage_resource: DownloadStorageResourceQueryHandler,
    ) -> QueryBus:
        bus = QueryBus()
        bus.register(GetCurrentUserQuery, get_current_user)
        bus.register(ListStorageConnectionsQuery, list_storage_connections)
        bus.register(ListStorageFilesQuery, list_storage_files)
        bus.register(DownloadStorageResourceQuery, download_storage_resource)
        return bus
