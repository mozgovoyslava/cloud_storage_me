from dishka import Provider, Scope, provide

from application.commands.command_bus import CommandBus
from application.queries.query_bus import QueryBus


class DispatchingProvider(Provider):
    scope = Scope.REQUEST

    command_bus = provide(CommandBus)
    query_bus = provide(QueryBus)