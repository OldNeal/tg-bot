import asyncio, functools
from datetime import datetime
from time import time
from typing import TypeVar
from aiogram import Bot
from aiogram.enums import ChatType
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, InputRichMessage, ReplyParameters, User, Chat
from aiogram.filters import CommandStart, Command, CommandObject
from clientele.api.exceptions import APIException
from httpx2 import HTTPError
from pydantic import ValidationError
from redis.exceptions import RedisError

from config import settings, bot
from app.core.schemas import AnswerChatBody, ChatSettingValidate
from app.exception.base import CoreError, CoreTimeoutError
from app.tg.buttons.base import BotIKB
from app.tg.fsm.utils import FSMUtils
from app.tg.text.base import BaseText
from app.validate.tg import Answer, AnswerBody
from app.logic.base import BaseLogic
from app.logging.base import botlog
from app.redis.store import store

NOT_NEW_STATE = object()
DATA_PAGE = TypeVar('DATA_PAGE')

class BaseService:
    asyncio = asyncio
    datetime = datetime
    botlog = botlog
    store = store

    logic_class: type[BaseLogic] = BaseLogic
    logic: BaseLogic
    fsm_class: type[FSMUtils] = FSMUtils
    fsm: FSMUtils
    ikb_class: type[BotIKB] = BotIKB
    IKB: BotIKB
    text_class: type[BaseText] | None = None
    text: type[BaseText] | None

    def __init__(self,
                 user: User,
                 chat: Chat,
                 message: Message,
                 state: FSMContext | None = None,
                 callback: CallbackQuery | None = None,
                 command: CommandObject | None = None,
                 add_logic_kwargs: dict = {}, 
                 *,
                 user_id: int,
                 **kwargs):
        self.settings = settings
        self.bot = bot
        self.callback = callback
        self.message = message or self.callback.message
        self.kwargs = kwargs
        self.command = command
        self.state = state

        self.user = user
        self.chat = chat
        self.tg_id = self.user.id
        self.user_id = user_id
        self.add_logic_kwargs = add_logic_kwargs

        self.fsm = self.fsm_class(self.state)
        self.IKB = self.ikb_class(self.tg_id)
        self.text = self.text_class
        self.logic = self.logic_class(
            user=self.user,
            chat=self.chat,
            user_id=self.user_id,
            **self.logic_kwargs
        )

        self.is_bot_message = bool(self.callback)
        self.enter_args: bool = self.command.args != None if command else False
        self.to_edit_message: bool = self.kwargs.get('to_edit_message', bool(self.callback))

    @property
    def logic_kwargs(self):
        return {'is_admin':self.is_admin, 'request_id':self.kwargs.get('request_id'), 'purpose_tg_id':self.purpose_tg_id} | self.add_logic_kwargs

    @property
    def purpose(self):
        if self.message.reply_to_message and self.message.is_topic_message and self.kwargs.get('is_reply'):
            return self.message.reply_to_message.from_user
        elif self.message.reply_to_message and not self.message.is_topic_message:
            return self.message.reply_to_message.from_user
        else:
            return self.user

    @property
    def purpose_tg_id(self):
        return self.purpose.id if self.purpose else None

    @property
    def is_admin(self):
        return self.kwargs.get('is_admin', False) and self.tg_id_in_admins

    @property
    def to_json(self):
        return self.kwargs.get('to_json', False)

    @property
    def tg_id_in_admins(self):
        return self.tg_id in self.settings.admins

    @classmethod
    async def group_message_ttl(cls, chat: Chat, chat_settings: ChatSettingValidate | None = None) -> int | None:
        if chat_settings is not None:
            return cls.message_ttl(chat_settings)
        try:
            chat_settings = (await BaseLogic.fetch_chat_for_broadcast(chat)).settings
        except (CoreError, CoreTimeoutError, HTTPError, APIException, ValidationError) as error:
            cls.botlog.logger.warning(
                'Не удалось прочитать настройки автоудаления чата',
                chat_id=chat.id,
                error=str(error),
            )
            return None

        return cls.message_ttl(chat_settings)

    @staticmethod
    def message_ttl(chat_settings: ChatSettingValidate) -> int | None:
        minutes = chat_settings.message_ttl_minutes
        if not chat_settings.auto_delete_messages or minutes == 0:
            return None
        return settings.telegram_group_message_ttl if minutes is None else minutes * 60

    @classmethod
    async def text_broadcast(
        cls, answer_body_list: list[Answer], delay: int = 20, *, bot: Bot = bot,
        chat_settings: dict[int, ChatSettingValidate] | None = None,
    ):
        results: list[Message] = []
        chat_ttls: dict[int, int | None] = {
            tg_id: cls.message_ttl(value) for tg_id, value in (chat_settings or {}).items()
        }
        for index, body in enumerate(answer_body_list, start=1):
            reply_id = body.reply_message_id
            if body.is_reply_answer and reply_id is None:
                reply_id = body.message_id
            content = {'rich_message': InputRichMessage(html=body.text)} if body.is_rich_text else {'text': body.text}
            if body.edit_message and reply_id is None and not body.is_send_to_private:
                msg = await bot.edit_message_text(
                    chat_id=body.send_tg_id,
                    message_id=body.message_id,
                    reply_markup=body.reply_markup,
                    **content,
                )
            else:
                send = bot.send_rich_message if body.is_rich_text else bot.send_message
                ephemeral = body.ephemeral_message_parameters
                msg = await send(
                    chat_id=body.send_tg_id,
                    message_thread_id=None if body.is_send_to_private else body.message_thread_id,
                    reply_parameters=(
                        ReplyParameters(message_id=reply_id)
                        if reply_id is not None and not body.is_send_to_private else None
                    ),
                    reply_markup=body.reply_markup,
                    ephemeral_message_parameters=ephemeral,
                    **content,
                )
                if body.auto_delete and msg.chat.type in (ChatType.GROUP, ChatType.SUPERGROUP):
                    message_id = msg.ephemeral_message_id if ephemeral else msg.message_id
                    if message_id and msg.chat.id not in chat_ttls:
                        chat_ttls[msg.chat.id] = await cls.group_message_ttl(msg.chat)
                    chat_ttl = chat_ttls.get(msg.chat.id)
                    if message_id and chat_ttl is not None:
                        ttl = chat_ttl if body.delete_after is None else body.delete_after
                        try:
                            await cls.store.group_message.schedule(
                                bot.id,
                                msg.chat.id,
                                message_id,
                                time() + ttl,
                                ephemeral.receiver_user_id if ephemeral else None,
                                ttl=ttl,
                            )
                        except RedisError:
                            cls.botlog.logger.exception(
                                'Не удалось запланировать удаление сообщения',
                                chat_id=msg.chat.id,
                                message_id=message_id,
                            )
            results.append(msg)
            if index % delay == 0:
                await asyncio.sleep(2)
        return results

    def to_pages(self, datas: list[DATA_PAGE], value_in_page: int = 5) -> list[tuple[DATA_PAGE, ...]]:
        return [tuple(datas[i:i+value_in_page]) for i in range(0, len(datas), value_in_page)] if datas else []

    async def use_rich_message(self, data=None) -> bool:
        user = getattr(data, 'user', None)
        account_settings = getattr(user, 'setting', None)
        if account_settings is not None:
            self._use_rich_message = account_settings.use_rich_message
        if not hasattr(self, '_use_rich_message'):
            data = await self.logic.account_settings()
            self._use_rich_message = data.user.setting.use_rich_message
        return self._use_rich_message

    def response_chat_settings(self, answer_body_list: list[AnswerBody]) -> dict[int, ChatSettingValidate]:
        chat_settings = {}
        context_chat = getattr(self.logic.client, 'chat_data', None)
        if isinstance(context_chat, AnswerChatBody) and context_chat.telegram is not None:
            chat_settings[context_chat.telegram.tg_id] = context_chat.settings
        for body in answer_body_list:
            chat = body.data if isinstance(body.data, AnswerChatBody) else getattr(body.data, 'chat', None)
            if isinstance(chat, AnswerChatBody) and chat.telegram is not None:
                chat_settings[chat.telegram.tg_id] = chat.settings
        return chat_settings

    async def answer(self, answer_body_list: list[AnswerBody]):
        for body in answer_body_list:
            user = getattr(body.data, 'user', None)
            if getattr(user, 'setting', None) is not None:
                await self.use_rich_message(body.data)
        use_rich = await self.use_rich_message() if any(body.is_rich_text for body in answer_body_list) else False
        return await self.text_broadcast([
            Answer(
                chat_tg_id=self.chat.id,
                user_tg_id=self.tg_id,
                message_id=self.message.message_id,
                edit_message=self.to_edit_message if body.edit_message is None else body.edit_message,
                message_thread_id=self.message.message_thread_id,
                callback_id=self.callback.id if self.callback else None,

                text=body.text,
                reply_markup=body.reply_markup,
                is_rich_text=body.is_rich_text and use_rich,
                is_reply_answer=body.is_reply_answer,
                reply_message_id=body.reply_message_id,
                is_ephemeral=body.is_ephemeral,
                delete_after=body.delete_after,
                auto_delete=body.auto_delete,
                is_replace_callback_query_message=body.is_replace_callback_query_message,
                is_send_to_private=body.is_send_to_private
                ) for body in answer_body_list
                ], bot=self.bot, chat_settings=self.response_chat_settings(answer_body_list))

    async def delete_callback_message(self):
        return await self.callback.message.delete()
 
    def redact_kwargs(self, **new_kwargs):
        self.kwargs |= new_kwargs
        return self

    def check_is_not_none(self, *objs):
        for obj in objs:
            if not obj is None:
                return obj

    async def go_private_chat(self):
        return await self.answer([
            AnswerBody(
                text=self.text.private_chat_func(),
                reply_markup=self.IKB.deep_menu(self.message.message_id, self.message.chat.id),
            )
        ])
