from abc import ABC
from dataclasses import dataclass
from typing import Generic, TypeVar

V = TypeVar("V")


@dataclass(frozen=True)
class ValueObject(Generic[V]):
    value: V

    def __post_init__(self) -> None:
        self._validate()

    def _validate(self) -> None:
        """Проверить корректность значения."""

    def to_raw(self) -> V:
        return self.value