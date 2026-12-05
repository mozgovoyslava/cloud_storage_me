from collections.abc import AsyncIterator
from typing import Protocol


class ArchiveItem(Protocol):
    @property
    def name(self) -> str:
        ...

    @property
    def is_folder(self) -> bool:
        ...


class FileStream(Protocol):
    @property
    def filename(self) -> str:
        ...

    @property
    def body(self) -> AsyncIterator[bytes]:
        ...
