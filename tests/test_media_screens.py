from typing import Any

import pytest
from aiogram.methods import (
    EditMessageMedia,
    SendAnimation,
    SendAudio,
    SendDocument,
    SendLivePhoto,
    SendPhoto,
    SendVideo,
)
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaAnimation,
    InputMediaAudio,
    InputMediaDocument,
    InputMediaLivePhoto,
    InputMediaPhoto,
    InputMediaVideo,
    KeyboardButton,
    ReplyKeyboardMarkup,
    ReplyParameters,
)

from aiogram_screens import EditableMediaMessageScreen, MediaMessageScreen

KEYBOARD = InlineKeyboardMarkup(
    inline_keyboard=[[InlineKeyboardButton(text="ok", callback_data="ok")]]
)


class Photo(EditableMediaMessageScreen[InputMediaPhoto]):
    def create_media(self) -> InputMediaPhoto:
        return InputMediaPhoto(
            media="photo-id",
            caption="caption",
            parse_mode="HTML",
            show_caption_above_media=True,
            has_spoiler=True,
        )

    def create_reply_markup(self) -> InlineKeyboardMarkup:
        return KEYBOARD


class Video(MediaMessageScreen[InputMediaVideo]):
    def create_media(self) -> InputMediaVideo:
        return InputMediaVideo(
            media="video-id",
            cover="cover-id",
            start_timestamp=5,
            caption="caption",
            parse_mode="HTML",
            show_caption_above_media=True,
            width=640,
            height=480,
            duration=12,
            supports_streaming=True,
            has_spoiler=True,
        )


class Animation(MediaMessageScreen[InputMediaAnimation]):
    def create_media(self) -> InputMediaAnimation:
        return InputMediaAnimation(
            media="animation-id",
            caption="caption",
            parse_mode="HTML",
            show_caption_above_media=True,
            width=320,
            height=240,
            duration=3,
            has_spoiler=True,
        )


class Audio(MediaMessageScreen[InputMediaAudio]):
    def create_media(self) -> InputMediaAudio:
        return InputMediaAudio(
            media="audio-id",
            caption="caption",
            parse_mode="HTML",
            duration=42,
            performer="artist",
            title="song",
        )


class Document(MediaMessageScreen[InputMediaDocument]):
    def create_media(self) -> InputMediaDocument:
        return InputMediaDocument(
            media="document-id",
            caption="caption",
            parse_mode="HTML",
            disable_content_type_detection=True,
        )


class LivePhoto(MediaMessageScreen[InputMediaLivePhoto]):
    def create_media(self) -> InputMediaLivePhoto:
        return InputMediaLivePhoto(
            media="live-id",
            photo="photo-id",
            caption="caption",
            parse_mode="HTML",
            show_caption_above_media=True,
            has_spoiler=True,
        )


# --- MediaMessageScreen.send ---


def test_send_photo() -> None:
    method = Photo().send(1)
    assert isinstance(method, SendPhoto)
    assert method.chat_id == 1
    assert method.photo == "photo-id"
    assert method.caption == "caption"
    assert method.parse_mode == "HTML"
    assert method.show_caption_above_media is True
    assert method.has_spoiler is True
    assert method.reply_markup == KEYBOARD


def test_send_video() -> None:
    method = Video().send(1)
    assert isinstance(method, SendVideo)
    assert method.video == "video-id"
    assert method.cover == "cover-id"
    assert method.start_timestamp == 5
    assert method.caption == "caption"
    assert (method.width, method.height, method.duration) == (640, 480, 12)
    assert method.supports_streaming is True
    assert method.has_spoiler is True


def test_send_animation() -> None:
    method = Animation().send(1)
    assert isinstance(method, SendAnimation)
    assert method.animation == "animation-id"
    assert (method.width, method.height, method.duration) == (320, 240, 3)
    assert method.has_spoiler is True


def test_send_audio() -> None:
    method = Audio().send(1)
    assert isinstance(method, SendAudio)
    assert method.audio == "audio-id"
    assert (method.duration, method.performer, method.title) == (42, "artist", "song")


def test_send_document() -> None:
    method = Document().send(1)
    assert isinstance(method, SendDocument)
    assert method.document == "document-id"
    assert method.disable_content_type_detection is True


def test_send_live_photo() -> None:
    method = LivePhoto().send(1)
    assert isinstance(method, SendLivePhoto)
    assert (method.live_photo, method.photo) == ("live-id", "photo-id")
    assert method.has_spoiler is True


def test_send_media_common_options() -> None:
    method = Photo().send(
        1,
        business_connection_id="biz",
        message_thread_id=7,
        direct_messages_topic_id=3,
        disable_notification=True,
        protect_content=False,
        allow_paid_broadcast=True,
        message_effect_id="effect",
        reply_parameters=ReplyParameters(message_id=9),
    )
    assert isinstance(method, SendPhoto)
    assert method.business_connection_id == "biz"
    assert method.message_thread_id == 7
    assert method.direct_messages_topic_id == 3
    assert method.disable_notification is True
    assert method.protect_content is False
    assert method.allow_paid_broadcast is True
    assert method.message_effect_id == "effect"
    assert method.reply_parameters is not None
    assert method.reply_parameters.message_id == 9


def test_media_values_are_computed_once() -> None:
    calls: list[str] = []

    class Counted(MediaMessageScreen[InputMediaPhoto]):
        def create_media(self) -> InputMediaPhoto:
            calls.append("media")
            return InputMediaPhoto(media="id")

    screen = Counted()
    screen.send(1)
    screen.send(2)
    assert calls == ["media"]


def test_unsupported_media() -> None:
    class Unsupported(MediaMessageScreen[InputMediaPhoto]):
        def create_media(self) -> InputMediaPhoto:
            return object()  # type: ignore[return-value]

    with pytest.raises(TypeError, match="unsupported media object"):
        Unsupported().send(1)


def test_minimal_media_screen() -> None:
    class Minimal(MediaMessageScreen[InputMediaPhoto]):
        def create_media(self) -> InputMediaPhoto:
            return InputMediaPhoto(media="id")

    method = Minimal().send(1)
    assert isinstance(method, SendPhoto)
    assert method.caption is None
    assert method.reply_markup is None


def test_plain_screen_may_use_reply_keyboard() -> None:
    # Only editable screens are limited to inline keyboards.
    class WithReplyKeyboard(MediaMessageScreen[InputMediaPhoto]):
        def create_media(self) -> InputMediaPhoto:
            return InputMediaPhoto(media="photo-id")

        def create_reply_markup(self) -> ReplyKeyboardMarkup:
            return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="ok")]])

    method = WithReplyKeyboard().send(1)
    assert isinstance(method, SendPhoto)
    assert isinstance(method.reply_markup, ReplyKeyboardMarkup)


# --- EditableMediaMessageScreen.edit_media ---


def test_edit_media_by_message(make_message: Any) -> None:
    message = make_message(business_connection_id="biz")
    method = Photo().edit_media(message=message)
    assert isinstance(method, EditMessageMedia)
    assert (method.chat_id, method.message_id) == (100, 42)
    assert method.business_connection_id == "biz"
    assert isinstance(method.media, InputMediaPhoto)
    assert method.media.media == "photo-id"
    assert method.reply_markup == KEYBOARD


def test_edit_media_by_ids() -> None:
    method = Photo().edit_media(chat_id=1, message_id=2, business_connection_id="b")
    assert (method.chat_id, method.message_id) == (1, 2)
    assert method.business_connection_id == "b"
    assert method.inline_message_id is None


def test_edit_media_by_inline_message_id() -> None:
    method = Photo().edit_media(inline_message_id="inline")
    assert method.inline_message_id == "inline"
    assert method.chat_id is None
    assert method.message_id is None


def test_edit_media_without_target() -> None:
    with pytest.raises(ValueError, match="must be passed"):
        Photo().edit_media()  # type: ignore[call-overload]


def test_edit_media_is_inherited_by_generic_screen() -> None:
    class GenericPhoto(EditableMediaMessageScreen[InputMediaPhoto]):
        def create_media(self) -> InputMediaPhoto:
            return InputMediaPhoto(media="id")

    method = GenericPhoto().edit_media(chat_id=1, message_id=2)
    assert isinstance(method, EditMessageMedia)
