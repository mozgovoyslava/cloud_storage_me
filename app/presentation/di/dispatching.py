from dishka import Provider, Scope, provide

from application.auth.commands.login import LoginCommand, LoginCommandHandler
from application.auth.commands.logout import LogoutCommand, LogoutCommandHandler
from application.auth.commands.register_user import (
    RegisterUserCommand,
    RegisterUserCommandHandler,
)
from application.common.commands.command_bus import CommandBus
from application.auth.interfaces.password_hasher import PasswordHasher
from application.common.queries.query_bus import QueryBus
from application.user.queries.get_current_user import (
    GetCurrentUserQuery,
    GetCurrentUserQueryHandler,
)
from infrastructure.auth.argon2_password_hasher import Argon2PasswordHasher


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
    get_current_user_handler = provide(GetCurrentUserQueryHandler)

    @provide
    def command_bus(
        self,
        register_user: RegisterUserCommandHandler,
        login: LoginCommandHandler,
        logout: LogoutCommandHandler,
    ) -> CommandBus:
        bus = CommandBus()
        bus.register(RegisterUserCommand, register_user)
        bus.register(LoginCommand, login)
        bus.register(LogoutCommand, logout)
        return bus

    @provide
    def query_bus(
        self,
        get_current_user: GetCurrentUserQueryHandler,
    ) -> QueryBus:
        bus = QueryBus()
        bus.register(GetCurrentUserQuery, get_current_user)
        return bus