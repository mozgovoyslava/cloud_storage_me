from dishka import Provider, Scope, provide

from application.commands.auth.register_user import (
    RegisterUserCommand,
    RegisterUserCommandHandler,
)
from application.commands.command_bus import CommandBus
from application.interfaces.auth.argon2_password_hasher import Argon2PasswordHasher
from application.interfaces.password_hasher import PasswordHasher
from application.queries.query_bus import QueryBus


class DispatchingProvider(Provider):
    scope = Scope.REQUEST

    password_hasher = provide(
        Argon2PasswordHasher,
        provides=PasswordHasher,
        scope=Scope.APP,
    )
    register_user_handler = provide(RegisterUserCommandHandler)
    query_bus = provide(QueryBus)

    @provide
    def command_bus(
        self,
        register_user: RegisterUserCommandHandler,
    ) -> CommandBus:
        bus = CommandBus()
        bus.register(RegisterUserCommand, register_user)
        return bus