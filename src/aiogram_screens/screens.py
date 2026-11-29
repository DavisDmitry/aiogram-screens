from __future__ import annotations

import abc
from typing import (
    Any,
    ClassVar,
    Generic,
    NamedTuple,
    Self,
    TypeVar,
    cast,
    final,
    overload,
)

from aiogram.client.default import Default
from aiogram.methods import (
    AnswerCallbackQuery,
    EditMessageMedia,
    EditMessageText,
    SendAnimation,
    SendAudio,
    SendDocument,
    SendLivePhoto,
    SendMessage,
    SendPhoto,
    SendRichMessage,
    SendVideo,
    SendWidget,
)
from aiogram.types import (
    CallbackQuery,
    ChatIdUnion,
    EphemeralMessageParameters,
    InlineKeyboardMarkup,
    InputMediaAnimation,
    InputMediaAudio,
    InputMediaDocument,
    InputMediaLivePhoto,
    InputMediaPhoto,
    InputMediaVideo,
    InputRichMessage,
    LinkPreviewOptions,
    Message,
    ReplyKeyboardMarkup,
    ReplyParameters,
    SuggestedPostParameters,
)

from aiogram_screens._meta import FrozenScreenError, ScreenMeta
from aiogram_screens.widget import Widget

# The text type a screen produces: str for regular messages, InputRichMessage
# for rich ones. It decides which method send() builds.
TextT = TypeVar("TextT", bound=str | InputRichMessage)

_V = TypeVar("_V")


# Kept outside ScreenMeta so dataclass_transform doesn't treat it as a field:
# fields are only collected from dataclass-like classes.
class _ScreenStorage(Generic[_V]):
    __slots__ = ("__screen_values__",)
    __screen_values__: _V


class BaseScreen(Generic[_V], _ScreenStorage[_V], metaclass=ScreenMeta):
    __screen_fields__: ClassVar[tuple[str, ...]]
    __screen_no_init__: ClassVar[frozenset[str]]
    __screen_defaults__: ClassVar[dict[str, Any]]

    # Construction lives in __new__ rather than __init__: mypy synthesizes
    # __init__ for every dataclass_transform subclass, which would clash
    # with a final __init__ here.
    @final
    def __new__(cls, **kwargs: Any) -> Self:
        no_init = cls.__screen_no_init__
        init_fields = tuple(f for f in cls.__screen_fields__ if f not in no_init)
        unexpected = tuple(k for k in kwargs if k not in init_fields)
        if unexpected:
            raise TypeError(
                f"{cls.__name__}() got unexpected keyword arguments: "
                + ", ".join(map(repr, unexpected))
            )
        defaults = cls.__screen_defaults__
        missing = tuple(f for f in init_fields if f not in kwargs and f not in defaults)
        if missing:
            raise TypeError(
                f"{cls.__name__}() missing required keyword arguments: "
                + ", ".join(map(repr, missing))
            )

        self = super().__new__(cls)
        for k, v in {**defaults, **kwargs}.items():
            object.__setattr__(self, k, v)
        # Screens are frozen: __post_init__ must use object.__setattr__
        # to assign attributes, just like in frozen dataclasses.
        self.__post_init__()
        unset = tuple(f for f in no_init if not hasattr(self, f))
        if unset:
            raise TypeError(
                f"{cls.__name__}.__post_init__() must set init=False fields: "
                + ", ".join(map(repr, sorted(unset)))
            )
        object.__setattr__(self, "__screen_values__", self._create_values())
        return self

    def __setattr__(self, name: str, value: Any) -> None:
        raise FrozenScreenError(f"cannot assign to field {name!r}")

    def __delattr__(self, name: str) -> None:
        raise FrozenScreenError(f"cannot delete field {name!r}")

    def __post_init__(self) -> None:
        return

    @abc.abstractmethod
    def _create_values(self) -> _V:
        pass


class _TextScreenValues(Generic[TextT], NamedTuple):
    text: TextT
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | None


class TextMessageScreen(Generic[TextT], BaseScreen[_TextScreenValues[TextT]]):
    @abc.abstractmethod
    def create_text(self) -> TextT:
        pass

    def create_reply_markup(self) -> InlineKeyboardMarkup | ReplyKeyboardMarkup | None:
        return None

    def _create_values(self) -> _TextScreenValues[TextT]:
        return _TextScreenValues(self.create_text(), self.create_reply_markup())

    @overload
    def send(
        self: TextMessageScreen[str],
        chat_id: ChatIdUnion,
        *,
        business_connection_id: str | None = ...,
        message_thread_id: int | None = ...,
        direct_messages_topic_id: int | None = ...,
        parse_mode: str | Default | None = ...,
        link_preview_options: LinkPreviewOptions | Default | None = ...,
        disable_notification: bool | None = ...,
        protect_content: bool | Default | None = ...,
        allow_paid_broadcast: bool | None = ...,
        message_effect_id: str | None = ...,
        reply_parameters: ReplyParameters | None = ...,
        suggested_post_parameters: SuggestedPostParameters | None = ...,
        ephemeral_message_parameters: EphemeralMessageParameters | None = ...,
    ) -> SendMessage: ...
    @overload
    def send(
        self: TextMessageScreen[InputRichMessage],
        chat_id: ChatIdUnion,
        *,
        business_connection_id: str | None = ...,
        message_thread_id: int | None = ...,
        direct_messages_topic_id: int | None = ...,
        disable_notification: bool | None = ...,
        protect_content: bool | Default | None = ...,
        allow_paid_broadcast: bool | None = ...,
        message_effect_id: str | None = ...,
        reply_parameters: ReplyParameters | None = ...,
        suggested_post_parameters: SuggestedPostParameters | None = ...,
        ephemeral_message_parameters: EphemeralMessageParameters | None = ...,
    ) -> SendRichMessage: ...
    def send(
        self,
        chat_id: ChatIdUnion,
        *,
        business_connection_id: str | None = None,
        message_thread_id: int | None = None,
        direct_messages_topic_id: int | None = None,
        parse_mode: str | Default | None = Default("parse_mode"),
        link_preview_options: LinkPreviewOptions | Default | None = Default(
            "link_preview"
        ),
        disable_notification: bool | None = None,
        protect_content: bool | Default | None = Default("protect_content"),
        allow_paid_broadcast: bool | None = None,
        message_effect_id: str | None = None,
        reply_parameters: ReplyParameters | None = None,
        suggested_post_parameters: SuggestedPostParameters | None = None,
        ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    ) -> SendMessage | SendRichMessage:
        text, reply_markup = self.__screen_values__
        if isinstance(text, InputRichMessage):
            return SendRichMessage(
                chat_id=chat_id,
                rich_message=text,
                business_connection_id=business_connection_id,
                message_thread_id=message_thread_id,
                direct_messages_topic_id=direct_messages_topic_id,
                disable_notification=disable_notification,
                protect_content=protect_content,
                allow_paid_broadcast=allow_paid_broadcast,
                message_effect_id=message_effect_id,
                suggested_post_parameters=suggested_post_parameters,
                reply_parameters=reply_parameters,
                reply_markup=reply_markup,
                ephemeral_message_parameters=ephemeral_message_parameters,
            )
        return SendMessage(
            chat_id=chat_id,
            text=text,
            business_connection_id=business_connection_id,
            message_thread_id=message_thread_id,
            direct_messages_topic_id=direct_messages_topic_id,
            parse_mode=parse_mode,
            link_preview_options=link_preview_options,
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            message_effect_id=message_effect_id,
            suggested_post_parameters=suggested_post_parameters,
            reply_parameters=reply_parameters,
            reply_markup=reply_markup,
            ephemeral_message_parameters=ephemeral_message_parameters,
        )


class EditableTextMessageScreen(Generic[TextT], TextMessageScreen[TextT]):
    def create_reply_markup(self) -> InlineKeyboardMarkup | None:
        return None

    @overload
    def edit(
        self: EditableTextMessageScreen[str],
        *,
        message: Message,
        parse_mode: str | Default | None = ...,
        link_preview_options: LinkPreviewOptions | Default | None = ...,
    ) -> EditMessageText: ...
    @overload
    def edit(
        self: EditableTextMessageScreen[str],
        *,
        chat_id: ChatIdUnion,
        message_id: int,
        business_connection_id: str | None = ...,
        parse_mode: str | Default | None = ...,
        link_preview_options: LinkPreviewOptions | Default | None = ...,
    ) -> EditMessageText: ...
    @overload
    def edit(
        self: EditableTextMessageScreen[str],
        *,
        inline_message_id: str,
        parse_mode: str | Default | None = ...,
        link_preview_options: LinkPreviewOptions | Default | None = ...,
    ) -> EditMessageText: ...
    @overload
    def edit(
        self: EditableTextMessageScreen[InputRichMessage],
        *,
        message: Message,
    ) -> EditMessageText: ...
    @overload
    def edit(
        self: EditableTextMessageScreen[InputRichMessage],
        *,
        chat_id: ChatIdUnion,
        message_id: int,
        business_connection_id: str | None = ...,
    ) -> EditMessageText: ...
    @overload
    def edit(
        self: EditableTextMessageScreen[InputRichMessage],
        *,
        inline_message_id: str,
    ) -> EditMessageText: ...
    def edit(
        self,
        message: Message | None = None,
        chat_id: ChatIdUnion | None = None,
        message_id: int | None = None,
        inline_message_id: str | None = None,
        business_connection_id: str | None = None,
        parse_mode: str | Default | None = Default("parse_mode"),
        link_preview_options: LinkPreviewOptions | Default | None = Default(
            "link_preview"
        ),
    ) -> EditMessageText:
        if (chat_id is None or message_id is None) and not inline_message_id:
            if message is None:
                raise ValueError(
                    "message or chat_id and message_id "
                    "or inline_message_id must be passed"
                )

            chat_id = message.chat.id
            message_id = message.message_id
            business_connection_id = message.business_connection_id

        content, reply_markup = self.__screen_values__
        if isinstance(content, str):
            text = content
            rich_message = None
        else:
            text = None
            rich_message = content

        return EditMessageText(
            text=text,
            business_connection_id=business_connection_id,
            chat_id=chat_id,
            message_id=message_id,
            inline_message_id=inline_message_id,
            parse_mode=parse_mode,
            link_preview_options=link_preview_options,
            reply_markup=cast(InlineKeyboardMarkup | None, reply_markup),
            rich_message=rich_message,
        )


# Media a screen can send. These are exactly the types EditMessageMedia
# accepts, so an editable media screen can always edit its own message.
MediaT = TypeVar(
    "MediaT",
    InputMediaAnimation,
    InputMediaAudio,
    InputMediaDocument,
    InputMediaLivePhoto,
    InputMediaPhoto,
    InputMediaVideo,
)


class _MediaScreenValues(Generic[MediaT], NamedTuple):
    media: MediaT
    reply_markup: InlineKeyboardMarkup | ReplyKeyboardMarkup | None


class MediaMessageScreen(Generic[MediaT], BaseScreen[_MediaScreenValues[MediaT]]):
    @abc.abstractmethod
    def create_media(self) -> MediaT:
        pass

    def create_reply_markup(self) -> InlineKeyboardMarkup | ReplyKeyboardMarkup | None:
        return None

    def _create_values(self) -> _MediaScreenValues[MediaT]:
        return _MediaScreenValues(self.create_media(), self.create_reply_markup())

    @overload
    def send(
        self: MediaMessageScreen[InputMediaPhoto],
        chat_id: ChatIdUnion,
        *,
        business_connection_id: str | None = ...,
        message_thread_id: int | None = ...,
        direct_messages_topic_id: int | None = ...,
        disable_notification: bool | None = ...,
        protect_content: bool | Default | None = ...,
        allow_paid_broadcast: bool | None = ...,
        message_effect_id: str | None = ...,
        reply_parameters: ReplyParameters | None = ...,
        suggested_post_parameters: SuggestedPostParameters | None = ...,
        ephemeral_message_parameters: EphemeralMessageParameters | None = ...,
    ) -> SendPhoto: ...
    @overload
    def send(
        self: MediaMessageScreen[InputMediaVideo],
        chat_id: ChatIdUnion,
        *,
        business_connection_id: str | None = ...,
        message_thread_id: int | None = ...,
        direct_messages_topic_id: int | None = ...,
        disable_notification: bool | None = ...,
        protect_content: bool | Default | None = ...,
        allow_paid_broadcast: bool | None = ...,
        message_effect_id: str | None = ...,
        reply_parameters: ReplyParameters | None = ...,
        suggested_post_parameters: SuggestedPostParameters | None = ...,
        ephemeral_message_parameters: EphemeralMessageParameters | None = ...,
    ) -> SendVideo: ...
    @overload
    def send(
        self: MediaMessageScreen[InputMediaAnimation],
        chat_id: ChatIdUnion,
        *,
        business_connection_id: str | None = ...,
        message_thread_id: int | None = ...,
        direct_messages_topic_id: int | None = ...,
        disable_notification: bool | None = ...,
        protect_content: bool | Default | None = ...,
        allow_paid_broadcast: bool | None = ...,
        message_effect_id: str | None = ...,
        reply_parameters: ReplyParameters | None = ...,
        suggested_post_parameters: SuggestedPostParameters | None = ...,
        ephemeral_message_parameters: EphemeralMessageParameters | None = ...,
    ) -> SendAnimation: ...
    @overload
    def send(
        self: MediaMessageScreen[InputMediaAudio],
        chat_id: ChatIdUnion,
        *,
        business_connection_id: str | None = ...,
        message_thread_id: int | None = ...,
        direct_messages_topic_id: int | None = ...,
        disable_notification: bool | None = ...,
        protect_content: bool | Default | None = ...,
        allow_paid_broadcast: bool | None = ...,
        message_effect_id: str | None = ...,
        reply_parameters: ReplyParameters | None = ...,
        suggested_post_parameters: SuggestedPostParameters | None = ...,
        ephemeral_message_parameters: EphemeralMessageParameters | None = ...,
    ) -> SendAudio: ...
    @overload
    def send(
        self: MediaMessageScreen[InputMediaDocument],
        chat_id: ChatIdUnion,
        *,
        business_connection_id: str | None = ...,
        message_thread_id: int | None = ...,
        direct_messages_topic_id: int | None = ...,
        disable_notification: bool | None = ...,
        protect_content: bool | Default | None = ...,
        allow_paid_broadcast: bool | None = ...,
        message_effect_id: str | None = ...,
        reply_parameters: ReplyParameters | None = ...,
        suggested_post_parameters: SuggestedPostParameters | None = ...,
        ephemeral_message_parameters: EphemeralMessageParameters | None = ...,
    ) -> SendDocument: ...
    @overload
    def send(
        self: MediaMessageScreen[InputMediaLivePhoto],
        chat_id: ChatIdUnion,
        *,
        business_connection_id: str | None = ...,
        message_thread_id: int | None = ...,
        direct_messages_topic_id: int | None = ...,
        disable_notification: bool | None = ...,
        protect_content: bool | Default | None = ...,
        allow_paid_broadcast: bool | None = ...,
        message_effect_id: str | None = ...,
        reply_parameters: ReplyParameters | None = ...,
        suggested_post_parameters: SuggestedPostParameters | None = ...,
        ephemeral_message_parameters: EphemeralMessageParameters | None = ...,
    ) -> SendLivePhoto: ...
    def send(
        self,
        chat_id: ChatIdUnion,
        *,
        business_connection_id: str | None = None,
        message_thread_id: int | None = None,
        direct_messages_topic_id: int | None = None,
        disable_notification: bool | None = None,
        protect_content: bool | Default | None = Default("protect_content"),
        allow_paid_broadcast: bool | None = None,
        message_effect_id: str | None = None,
        reply_parameters: ReplyParameters | None = None,
        suggested_post_parameters: SuggestedPostParameters | None = None,
        ephemeral_message_parameters: EphemeralMessageParameters | None = None,
    ) -> (
        SendPhoto | SendVideo | SendAnimation | SendAudio | SendDocument | SendLivePhoto
    ):
        media, reply_markup = self.__screen_values__
        common: dict[str, Any] = {
            "chat_id": chat_id,
            "business_connection_id": business_connection_id,
            "message_thread_id": message_thread_id,
            "direct_messages_topic_id": direct_messages_topic_id,
            "disable_notification": disable_notification,
            "protect_content": protect_content,
            "allow_paid_broadcast": allow_paid_broadcast,
            "message_effect_id": message_effect_id,
            "reply_parameters": reply_parameters,
            "suggested_post_parameters": suggested_post_parameters,
            "ephemeral_message_parameters": ephemeral_message_parameters,
            "reply_markup": reply_markup,
        }
        if isinstance(media, InputMediaPhoto):
            return SendPhoto(
                photo=media.media,
                caption=media.caption,
                parse_mode=media.parse_mode,
                caption_entities=media.caption_entities,
                show_caption_above_media=media.show_caption_above_media,
                has_spoiler=media.has_spoiler,
                **common,
            )
        if isinstance(media, InputMediaVideo):
            return SendVideo(
                video=media.media,
                thumbnail=media.thumbnail,
                cover=media.cover,
                start_timestamp=media.start_timestamp,
                caption=media.caption,
                parse_mode=media.parse_mode,
                caption_entities=media.caption_entities,
                show_caption_above_media=media.show_caption_above_media,
                width=media.width,
                height=media.height,
                duration=media.duration,
                supports_streaming=media.supports_streaming,
                has_spoiler=media.has_spoiler,
                **common,
            )
        if isinstance(media, InputMediaAnimation):
            return SendAnimation(
                animation=media.media,
                thumbnail=media.thumbnail,
                caption=media.caption,
                parse_mode=media.parse_mode,
                caption_entities=media.caption_entities,
                show_caption_above_media=media.show_caption_above_media,
                width=media.width,
                height=media.height,
                duration=media.duration,
                has_spoiler=media.has_spoiler,
                **common,
            )
        if isinstance(media, InputMediaAudio):
            return SendAudio(
                audio=media.media,
                thumbnail=media.thumbnail,
                caption=media.caption,
                parse_mode=media.parse_mode,
                caption_entities=media.caption_entities,
                duration=media.duration,
                performer=media.performer,
                title=media.title,
                **common,
            )
        if isinstance(media, InputMediaDocument):
            return SendDocument(
                document=media.media,
                thumbnail=media.thumbnail,
                caption=media.caption,
                parse_mode=media.parse_mode,
                caption_entities=media.caption_entities,
                disable_content_type_detection=media.disable_content_type_detection,
                **common,
            )
        if isinstance(media, InputMediaLivePhoto):
            return SendLivePhoto(
                live_photo=media.media,
                photo=media.photo,
                caption=media.caption,
                parse_mode=media.parse_mode,
                caption_entities=media.caption_entities,
                show_caption_above_media=media.show_caption_above_media,
                has_spoiler=media.has_spoiler,
                **common,
            )
        raise TypeError(
            f"{type(self).__name__}.create_media() returned unsupported media "
            f"{type(media).__name__}"
        )


class EditableMediaMessageScreen(Generic[MediaT], MediaMessageScreen[MediaT]):
    def create_reply_markup(self) -> InlineKeyboardMarkup | None:
        return None

    @overload
    def edit_media(self, *, message: Message) -> EditMessageMedia: ...
    @overload
    def edit_media(
        self,
        *,
        chat_id: ChatIdUnion,
        message_id: int,
        business_connection_id: str | None = ...,
    ) -> EditMessageMedia: ...
    @overload
    def edit_media(self, *, inline_message_id: str) -> EditMessageMedia: ...
    def edit_media(
        self,
        message: Message | None = None,
        chat_id: ChatIdUnion | None = None,
        message_id: int | None = None,
        inline_message_id: str | None = None,
        business_connection_id: str | None = None,
    ) -> EditMessageMedia:
        if (chat_id is None or message_id is None) and not inline_message_id:
            if message is None:
                raise ValueError(
                    "message or chat_id and message_id "
                    "or inline_message_id must be passed"
                )

            chat_id = message.chat.id
            message_id = message.message_id
            business_connection_id = message.business_connection_id

        media, reply_markup = self.__screen_values__
        return EditMessageMedia(
            media=media,
            business_connection_id=business_connection_id,
            chat_id=chat_id,
            message_id=message_id,
            inline_message_id=inline_message_id,
            reply_markup=cast(InlineKeyboardMarkup | None, reply_markup),
        )


class _WidgetScreenValues(NamedTuple):
    widget: Widget
    chat_data: str | None
    caption: str | None
    reply_markup: InlineKeyboardMarkup | None


class WidgetScreen(BaseScreen[_WidgetScreenValues]):
    @abc.abstractmethod
    def create_widget(self) -> Widget:
        pass

    def create_chat_data(self) -> str | None:
        return None

    def create_caption(self) -> str | None:
        return None

    def create_reply_markup(self) -> InlineKeyboardMarkup | None:
        return None

    def _create_values(self) -> _WidgetScreenValues:
        return _WidgetScreenValues(
            self.create_widget(),
            self.create_chat_data(),
            self.create_caption(),
            reply_markup=self.create_reply_markup(),
        )

    def send(
        self,
        chat_id: ChatIdUnion,
        *,
        message_thread_id: int | None = None,
        parse_mode: str | Default | None = Default("parse_mode"),
        show_caption_above_media: bool | Default | None = Default(
            "show_caption_above_media"
        ),
        disable_notification: bool | None = None,
        protect_content: bool | Default | None = Default("protect_content"),
        allow_paid_broadcast: bool | None = None,
        message_effect_id: str | None = None,
        reply_parameters: ReplyParameters | None = None,
    ) -> SendWidget:
        widget, chat_data, caption, reply_markup = self.__screen_values__
        return SendWidget(
            chat_id=chat_id,
            html=widget.html,
            message_thread_id=message_thread_id,
            width=widget.width,
            height=widget.height,
            chat_data=chat_data,
            caption=caption,
            parse_mode=parse_mode,
            show_caption_above_media=show_caption_above_media,
            allow_queries=widget.allow_queries,
            disable_notification=disable_notification,
            protect_content=protect_content,
            allow_paid_broadcast=allow_paid_broadcast,
            message_effect_id=message_effect_id,
            reply_parameters=reply_parameters,
            reply_markup=reply_markup,
        )


class CallbackQueryAnswerScreen(BaseScreen[_TextScreenValues[str]]):
    @abc.abstractmethod
    def create_text(self) -> str:
        pass

    def _create_values(self) -> _TextScreenValues[str]:
        return _TextScreenValues(self.create_text(), None)

    def answer(
        self,
        query_or_id: CallbackQuery | str,
        show_alert: bool | None = None,
        cache_time: int | None = None,
    ) -> AnswerCallbackQuery:
        text = self.__screen_values__.text

        if isinstance(query_or_id, CallbackQuery):
            return query_or_id.answer(
                text=text, show_alert=show_alert, cache_time=cache_time
            )

        return AnswerCallbackQuery(
            callback_query_id=query_or_id,
            text=text,
            show_alert=show_alert,
            cache_time=cache_time,
        )
