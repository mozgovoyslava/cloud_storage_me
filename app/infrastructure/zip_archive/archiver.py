import re
from collections.abc import AsyncIterator, Callable
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from pathlib import PurePosixPath
from tempfile import TemporaryFile
from typing import BinaryIO
from zipfile import ZIP_STORED, ZipFile

from infrastructure.zip_archive.dto import ZipArchive
from infrastructure.zip_archive.interfaces import ArchiveItem, FileStream


_UNSAFE_NAME_CHARACTERS = re.compile(r'[\\/:*?"<>|\x00-\x1f]')


class ZipArchiver:
    @classmethod
    @asynccontextmanager
    async def open_folder[Item: ArchiveItem](
        cls,
        folder: Item,
        *,
        list_children: Callable[[Item], AsyncIterator[Item]],
        open_file: Callable[[Item], AbstractAsyncContextManager[FileStream]],
    ) -> AsyncIterator[ZipArchive]:
        """Собрать архив папки и открыть его поток до выхода из контекста."""
        async def write_folder(archive: ZipFile, item: Item, path: str) -> None:
            archive.mkdir(path)
            used_names: set[str] = set()
            async for child in list_children(item):
                if child.is_folder:
                    name = cls._unique_name(child.name, used_names)
                    await write_folder(archive, child, f"{path}{name}/")
                else:
                    async with open_file(child) as download:
                        name = cls._unique_name(download.filename, used_names)
                        with archive.open(path + name, "w", force_zip64=True) as entry:
                            async for chunk in download.body:
                                entry.write(chunk)

        name = cls._safe_name(folder.name)
        with TemporaryFile() as file:
            with ZipFile(file, "w", compression=ZIP_STORED) as archive:
                await write_folder(archive, folder, f"{name}/")

            file.seek(0)
            yield ZipArchive(filename=f"{name}.zip", body=cls._read_archive(file))

    @staticmethod
    def _safe_name(name: str) -> str:
        return _UNSAFE_NAME_CHARACTERS.sub("_", name).strip(" .") or "resource"

    @classmethod
    def _unique_name(cls, name: str, used_names: set[str]) -> str:
        name = cls._safe_name(name)
        path = PurePosixPath(name)
        candidate = name
        number = 2
        while candidate.casefold() in used_names:
            candidate = f"{path.stem} ({number}){path.suffix}"
            number += 1
        used_names.add(candidate.casefold())
        return candidate

    @staticmethod
    async def _read_archive(file: BinaryIO) -> AsyncIterator[bytes]:
        while chunk := file.read(256 * 1024):
            yield chunk
