from collections.abc import AsyncIterator
from dataclasses import dataclass, field


@dataclass(frozen=True, kw_only=True)
class ZipArchive:
    filename: str
    body: AsyncIterator[bytes] = field(repr=False)
    media_type: str = field(init=False, default="application/zip")
