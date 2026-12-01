from datetime import datetime
from aiogram.enums import ChatType, ChatMemberStatus
from aiogram.exceptions import TelegramAPIError
from config import bot
from aiogram.types import Chat, User
from clientele.http.httpx_backend import HttpxHTTPBackend

from app.core import client, schemas, config
from app.logging.base import botlog
from app.exception.base import CoreError, CoreTimeoutError, PermissionError
from app.logic.utils import class_decor, BaseExceptionResponse
from app.redis.store import store

@class_decor
class BaseLogic:
    client = client
    schemas = schemas
    store = store

    def __init__(self, user: User, chat: Chat, purpose_tg_id: int | None = None, **kwargs):
        self.user = user
        self.chat = chat
        self.tg_id = user.id
        self.username = user.username
        self.fullname = user.full_name
        self.purpose_tg_id = purpose_tg_id or user.id
        self.kwargs = kwargs
        self.client.client.config.headers =  self.client.client.config.headers | {
            'request_id':self.request_id, 
            'platform':'telegram'
            }
        self.client.client.config.timeout = 10

    @property
    async def user_id(self):
        return await self.get_user_id(self.tg_id)

    @property
    async def body(self):
        return self.schemas.QueryBody(
            user_id=await self.user_id, 
            is_admin=self.is_admin
            )

    async def get_user_id(self, tg_id: int):
        user_id = await self.store.user.get_user_id(tg_id)
        if user_id is not None:
            return user_id

        user = await self.client.user_telegram(tg_id=tg_id)
        if isinstance(user, BaseExceptionResponse) and user.status_code == 432 and tg_id == self.tg_id:
            user = await self.client.user_new(
                self.schemas.QueryUserUpdate(
                    user_id=0,
                    request_id=self.request_id,
                    telegram=self.schemas.TelegramBody(
                        tg_id=self.tg_id,
                        username=self.username,
                        fullname=self.fullname,
                    ),
                )
            )
        if isinstance(user, BaseExceptionResponse):
            raise CoreError(user.message, status_code=user.status_code)
        return user.user_id

    async def account_settings(self):
        return await self.client.user_settings_values(await self.body)

    async def update_user(self):
        return await self.client.user_new(
            self.schemas.QueryUserUpdate(
                user_id=await self.user_id,
                request_id=self.request_id,
                telegram=self.schemas.TelegramBody(
                    tg_id=self.tg_id,
                    username=self.username,
                    fullname=self.fullname,
                ),
            )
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

        return (await self.fetch_chat(tg_id, chat=self.chat)).chat_id

    @classmethod
    async def fetch_chat(cls, tg_id: int, *, chat: Chat | None = None) -> schemas.AnswerChatBody:
        result = await cls.client.chat_telegram(tg_id=tg_id)
        if isinstance(result, BaseExceptionResponse) and result.status_code == 404 and chat and chat.id == tg_id and chat.type != ChatType.PRIVATE:
            result = await cls.register_chat(chat)
        if isinstance(result, BaseExceptionResponse):
            raise CoreError(result.message, status_code=result.status_code)
        return result

    @classmethod
    async def chat_owner_id(cls, chat: Chat) -> int | None:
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
        user_id = await cls.store.user.get_user_id(owner.id)
        if user_id is not None:
            return user_id
        user = await cls.client.user_telegram(tg_id=owner.id)
        if isinstance(user, BaseExceptionResponse) and user.status_code == 432:
            user = await cls.client.user_new(cls.schemas.QueryUserUpdate(
                user_id=0,
                request_id=cls.client.client.config.headers.get('request_id'),
                telegram=cls.schemas.TelegramBody(
                    tg_id=owner.id, username=owner.username, fullname=owner.full_name,
                ),
            ))
        if isinstance(user, BaseExceptionResponse):
            raise CoreError(user.message, status_code=user.status_code)
        return user.user_id

    @classmethod
    async def register_chat(cls, chat: Chat):
        if chat.type == ChatType.PRIVATE:
            raise PermissionError()
        owner_id = await cls.chat_owner_id(chat)
        owner_data = {'owner_id': owner_id} if owner_id is not None else {}
        return await cls.client.chat_update(
            cls.schemas.QueryChatUpdate(
                **owner_data,
                telegram=cls.schemas.TelegramChatBody(
                    tg_id=chat.id,
                    username=chat.username,
                    fullname=chat.title or chat.full_name,
                    type_=chat.type,
                )
            )
        )

    async def info(self, purpose_tg_id: int | None = None):
        user_id = await self.get_user_id(purpose_tg_id if purpose_tg_id is not None else self.purpose_tg_id)
        return await self.client.get_info(user_id)
        
    @classmethod
    async def test_core_connect(cls, logged: bool = True, is_raise: bool = False):
        try:
            start = datetime.now()
            cls.client.client.config.headers = {
                'platform':'telegram'
                }
            cls.client.client.config.timeout = 10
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
