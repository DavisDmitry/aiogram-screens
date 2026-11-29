from collections.abc import AsyncGenerator
from typing import IO, Final

from aiogram import Bot
from aiogram.types.input_file import DEFAULT_CHUNK_SIZE, InputFile


class BufferInputFile(InputFile):
    """A file uploaded from an already open binary buffer.

    The buffer is read from its current position in ``chunk_size`` pieces, so
    the whole file never has to be in memory, and it must stay open until the
    request is sent. Pass ``filename`` when Telegram needs one, e.g. for
    documents.
    """

    def __init__(
        self,
        buffer: IO[bytes],
        filename: str | None = None,
        chunk_size: int = DEFAULT_CHUNK_SIZE,
    ):
        super().__init__(filename=filename, chunk_size=chunk_size)
        self.buffer: Final[IO[bytes]] = buffer

    async def read(self, bot: Bot) -> AsyncGenerator[bytes, None]:
        while chunk := self.buffer.read(self.chunk_size):
            yield chunk
