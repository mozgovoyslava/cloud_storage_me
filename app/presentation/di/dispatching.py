from dishka import Provider, Scope, provide

from application.commands.auth.login import LoginCommand, LoginCommandHandler
from application.commands.auth.register_user import (
    RegisterUserCommand,
    RegisterUserCommandHandler,
)
from application.commands.command_bus import CommandBus
from application.interfaces.password_hasher import PasswordHasher
from application.queries.query_bus import QueryBus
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
    query_bus = provide(QueryBus)

    @provide
    def command_bus(
        self,
        register_user: RegisterUserCommandHandler,
        login: LoginCommandHandler,
    ) -> CommandBus:
        bus = CommandBus()
        bus.register(RegisterUserCommand, register_user)
        bus.register(LoginCommand, login)
        return bus