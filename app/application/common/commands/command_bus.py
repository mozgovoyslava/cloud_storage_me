from typing import Any

from application.common.commands.base import BaseCommand, CommandHandler


class CommandBus:
    def __init__(self) -> None:
        self._handlers: dict[
            type[BaseCommand[Any]],
            CommandHandler[Any, Any],
        ] = {}

    def register[C: BaseCommand[Any], Result](
        self,
        command_type: type[C],
        handler: CommandHandler[C, Result],
    ) -> None:
        if command_type in self._handlers:
            raise ValueError(
                f"Обработчик команды {command_type.__name__} уже зарегистрирован"
            )

        self._handlers[command_type] = handler

    async def execute[Result](self, command: BaseCommand[Result]) -> Result:
        command_type = type(command)
        handler = self._handlers.get(command_type)

        if handler is None:
            raise LookupError(
                f"Обработчик команды {command_type.__name__} не зарегистрирован"
            )

        result: Result = await handler.handle(command)
        return result