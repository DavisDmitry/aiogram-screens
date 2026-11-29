"""Static typing of generic screens.

assert_type() is a no-op at runtime; mypy (run by `nox -s lint`) checks that
each expression has exactly the stated type.
"""

from typing import Any, assert_type

from aiogram.methods import (
    EditMessageMedia,
    EditMessageText,
    SendMessage,
    SendPhoto,
    SendRichMessage,
    SendVideo,
    SendWidget,
)
from aiogram.types import (
    InputMediaPhoto,
    InputMediaVideo,
    InputRichMessage,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

from aiogram_screens import (
    EditableMediaMessageScreen,
    EditableTextMessageScreen,
    Replacer,
    TextMessageScreen,
    Widget,
    WidgetScreen,
)


class Text(EditableTextMessageScreen[str]):
    def create_text(self) -> str:
        return "text"


class Rich(EditableTextMessageScreen[InputRichMessage]):
    def create_text(self) -> InputRichMessage:
        return InputRichMessage(html="<b>rich</b>")


class Photo(EditableMediaMessageScreen[InputMediaPhoto]):
    def create_media(self) -> InputMediaPhoto:
        return InputMediaPhoto(media="photo-id")


class Clip(EditableMediaMessageScreen[InputMediaVideo]):
    def create_media(self) -> InputMediaVideo:
        return InputMediaVideo(media="video-id")


class Chart(WidgetScreen):
    def create_widget(self) -> Widget:
        return Widget("<b>chart</b>")


class MediaMismatch(EditableMediaMessageScreen[InputMediaPhoto]):
    # The type parameter of the screen must match what create_media() returns.
    def create_media(self) -> InputMediaVideo:  # type: ignore[override]
        return InputMediaVideo(media="video-id")


class MediaReplyKeyboard(EditableMediaMessageScreen[InputMediaPhoto]):
    # Editable screens allow only inline keyboards: edit methods can't send a
    # reply keyboard. If mypy stops reporting it, warn_unused_ignores fails.
    def create_media(self) -> InputMediaPhoto:
        return InputMediaPhoto(media="photo-id")

    def create_reply_markup(self) -> ReplyKeyboardMarkup:  # type: ignore[override]
        return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="ok")]])


class Mismatch(TextMessageScreen[str]):
    # Type checkers must reject a rich text in a str screen. If mypy stops
    # reporting it, warn_unused_ignores fails the lint session.
    def create_text(self) -> InputRichMessage:  # type: ignore[override]
        return InputRichMessage(html="x")


def test_send_type_follows_text_type() -> None:
    assert_type(Text().send(1), SendMessage)
    assert_type(Rich().send(1), SendRichMessage)
    assert isinstance(Text().send(1), SendMessage)
    assert isinstance(Rich().send(1), SendRichMessage)


def test_edit_type() -> None:
    assert_type(Text().edit(chat_id=1, message_id=2), EditMessageText)
    assert_type(Rich().edit(chat_id=1, message_id=2), EditMessageText)


def test_media_types_follow_media_type() -> None:
    assert_type(Photo().send(1), SendPhoto)
    assert_type(Clip().send(1), SendVideo)
    assert_type(Photo().edit_media(chat_id=1, message_id=2), EditMessageMedia)
    assert_type(Clip().edit_media(chat_id=1, message_id=2), EditMessageMedia)


async def _replacer_types(message: Any) -> None:
    text, rich = Replacer(Text()), Replacer(Rich())
    assert_type(text, Replacer[Text])
    assert_type(await text.replace(message), SendMessage)
    assert_type(await rich.replace(message), SendRichMessage)
    assert_type(await text.new(message), SendMessage)
    assert_type(await rich.new(message), SendRichMessage)
    assert_type(await text.edit_or_replace(message), SendMessage | EditMessageText)
    assert_type(await rich.edit_or_replace(message), SendRichMessage | EditMessageText)


async def _media_types(message: Any) -> None:
    photo = Replacer(Photo())
    assert_type(photo, Replacer[Photo])
    assert_type(await photo.replace(message), SendPhoto)
    assert_type(await photo.new(message), SendPhoto)
    assert_type(await photo.edit_or_replace(message), SendPhoto | EditMessageMedia)

    clip = Replacer(Clip())
    assert_type(await clip.replace(message), SendVideo)
    assert_type(await clip.edit_or_replace(message), SendVideo | EditMessageMedia)


async def _widget_types(message: Any) -> None:
    assert_type(Chart().send(1), SendWidget)
    widget = Replacer(Chart())
    assert_type(widget, Replacer[Chart])
    assert_type(await widget.replace(message), SendWidget)
    assert_type(await widget.edit_or_replace(message), SendWidget)
    assert_type(await widget.new(message), SendWidget)


def test_replacer_types_are_checked_statically() -> None:
    # The checks above only need mypy; running them would require a bot.
    assert callable(_replacer_types)
    assert callable(_media_types)
