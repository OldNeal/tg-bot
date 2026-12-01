from datetime import datetime
from aiogram.enums import ChatType, ChatMemberStatus
from aiogram.exceptions import TelegramAPIError
from config import bot
from aiogram.types import Chat, User

from app.core import client, schemas
from app.logging.base import botlog
from app.exception.base import CoreError, CoreTimeoutError, PermissionError
from app.logic.utils import class_decor, core_error_decor, BaseExceptionResponse
from app.logic.core_client import ChatContextClient
from app.redis.store import store

@class_decor
class BaseLogic:
    client = client
    schemas = schemas
    store = store

    def __init__(
        self, user: User, chat: Chat, purpose_tg_id: int | None = None, *, user_id: int, **kwargs,
    ):
        self.user = user
        self.chat = chat
        self.user_id = user_id
        self.purpose_tg_id = purpose_tg_id or user.id
        self.kwargs = kwargs
        self.headers = self.request_headers(self.request_id)
        self.client = ChatContextClient(
            type(self).client, chat, headers=self.headers | {'user_id': str(user_id)},
        )

    @classmethod
    def request_headers(cls, request_id: str | None) -> dict[str, str]:
        return {'platform': 'telegram', 'request_id': request_id} if request_id else {'platform': 'telegram'}

    def admin_headers(self, *, is_admin: bool | None = None) -> dict[str, str]:
        enabled = self.is_admin if is_admin is None else is_admin
        return {'is_admin': 'true' if enabled else 'false'}

    @classmethod
    @core_error_decor
    async def resolve_user_id(
        cls, tg_id: int, *, user: User | None = None, headers: dict[str, str] | None = None,
    ) -> int:
        user_id = await cls.store.user.get_user_id(tg_id)
        if user_id is not None:
            return user_id

        result = await cls.client.user_telegram(tg_id=tg_id, headers=headers)
        if isinstance(result, BaseExceptionResponse) and result.status_code == 432 and user is not None:
            result = await cls.client.user_new(
                cls.schemas.QueryUserUpdate(
                    telegram=cls.schemas.TelegramBody(tg_id=tg_id, username=user.username, fullname=user.full_name),
                ),
                headers=headers,
            )
        if isinstance(result, BaseExceptionResponse):
            raise CoreError(result.message, status_code=result.status_code)
        return result.user_id

    async def get_user_id(self, tg_id: int) -> int:
        if tg_id == self.user.id:
            return self.user_id
        return await self.resolve_user_id(tg_id, headers=self.headers)

    async def account_settings(self):
        return await self.client.user_settings_values()

    async def update_user(self):
        return await self.client.user_new(
            self.schemas.QueryUserUpdate(
                telegram=self.schemas.TelegramBody(
                    tg_id=self.user.id,
                    username=self.user.username,
                    fullname=self.user.full_name,
                ),
            ),
        )


    @property
    def is_admin(self):
        return self.kwargs.get('is_admin', False)

    @property
    def request_id(self):
        return self.kwargs.get('request_id')

    @property
    async def chat_id(self) -> int:
        return await self.get_chat_id(self.chat.id)

    async def get_chat_id(self, tg_id: int) -> int:
        chat_id = await self.store.chat.get_chat_id(tg_id)
        if chat_id is not None:
            return chat_id

        return (await self.fetch_chat(tg_id, chat=self.chat, headers=self.headers)).chat_id

    @classmethod
    async def fetch_chat(
        cls, tg_id: int, *, chat: Chat | None = None, headers: dict[str, str] | None = None,
    ) -> schemas.AnswerChatBody:
        result = await cls.client.chat_telegram(tg_id=tg_id, headers=headers)
        if isinstance(result, BaseExceptionResponse) and result.status_code == 404 and chat and chat.id == tg_id and chat.type != ChatType.PRIVATE:
            result = await cls.register_chat(chat, headers=headers)
        if isinstance(result, BaseExceptionResponse):
            raise CoreError(result.message, status_code=result.status_code)
        return result

    @classmethod
    async def chat_owner_id(cls, chat: Chat, *, headers: dict[str, str] | None = None) -> int | None:
        try:
            administrators = await bot.get_chat_administrators(chat.id)
        except TelegramAPIError as error:
            botlog.logger.warning(
                'Не удалось получить владельца чата', chat_id=chat.id, error=str(error),
            )
            return None
        owner = next((
            member.user for member in administrators
            if member.status == ChatMemberStatus.CREATOR
        ), None)
        if owner is None:
            return None
        return await cls.resolve_user_id(owner.id, user=owner, headers=headers)

    @classmethod
    async def register_chat(cls, chat: Chat, *, core_client=None, headers: dict[str, str] | None = None):
        if chat.type == ChatType.PRIVATE:
            raise PermissionError()
        owner_id = await cls.chat_owner_id(chat, headers=headers)
        owner_data = {'owner_id': owner_id} if owner_id is not None else {}
        return await (core_client if core_client is not None else cls.client).chat_update(
            cls.schemas.QueryChatUpdate(
                **owner_data,
                telegram=cls.schemas.TelegramChatBody(
                    tg_id=chat.id,
                    username=chat.username,
                    fullname=chat.title or chat.full_name,
                    type_=chat.type,
                )
            ),
            headers=headers,
        )

    async def info(self, purpose_tg_id: int | None = None, *, user_id: int | None = None):
        if user_id is None:
            user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.get_info(headers={'user_id': str(user_id)})
        
    @classmethod
    async def test_core_connect(cls, logged: bool = True, is_raise: bool = False):
        try:
            start = datetime.now()
            response = await cls.client.main()
            if response:
                end = datetime.now()
                result = f'{int((end - start).total_seconds()*1000)}'
                if logged:
                    botlog.logger.info('Core работает', ping=result, url=cls.client.client.config.base_url)
                return response
        except Exception as e:
            exc = CoreTimeoutError(url=cls.client.client.config.base_url)
            if is_raise:
                raise exc

    def redact_kwargs(self, **new_kwargs):
        self.kwargs |= new_kwargs
        return self

    def check_is_not_none(self, *objs):
        for obj in objs:
            if not obj is None:
                return obj
