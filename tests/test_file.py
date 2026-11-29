import io
from typing import cast

from aiogram import Bot

from aiogram_screens import BufferInputFile

# BufferInputFile.read() only reads from the buffer, so it never touches the bot.
BOT = cast(Bot, None)


async def read_chunks(file: BufferInputFile) -> list[bytes]:
    return [chunk async for chunk in file.read(BOT)]


async def test_reads_whole_buffer() -> None:
    file = BufferInputFile(io.BytesIO(b"hello world"))
    assert await read_chunks(file) == [b"hello world"]
    assert file.filename is None


async def test_reads_in_chunks() -> None:
    file = BufferInputFile(io.BytesIO(b"abcdef"), chunk_size=2)
    assert await read_chunks(file) == [b"ab", b"cd", b"ef"]


async def test_empty_buffer() -> None:
    assert await read_chunks(BufferInputFile(io.BytesIO(b""))) == []


async def test_filename_and_chunk_size_are_kept() -> None:
    file = BufferInputFile(io.BytesIO(b"x"), filename="a.txt", chunk_size=4)
    assert file.filename == "a.txt"
    assert file.chunk_size == 4
