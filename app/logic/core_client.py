from functools import wraps
from inspect import iscoroutinefunction

from aiogram.enums import ChatType
from aiogram.types import Chat

from app.core import schemas


class ChatContextClient:
    def __init__(self, client, chat: Chat | None, *, headers: dict[str, str]):
        self._client = client
        self._chat = chat
        self._chat_data: schemas.AnswerChatBody | None = None
        self._context_loaded = False
        self._headers = headers.copy()

    @property
    def chat_data(self) -> schemas.AnswerChatBody | None:
        return self._chat_data

    async def _load_chat(self) -> None:
        result = await self._client.chat_telegram(tg_id=self._chat.id, headers=self._headers)
        self._remember_chat(result)
        self._context_loaded = True

    def _remember_chat(self, result) -> None:
        chat = result if isinstance(result, schemas.AnswerChatBody) else getattr(result, 'chat', None)
        if chat is not None and chat.telegram is not None and chat.telegram.tg_id == self._chat.id:
            self._chat_data = chat
            self._context_loaded = True

    def __getattr__(self, name: str):
        method = getattr(self._client, name)
        if not iscoroutinefunction(method):
            return method

        @wraps(method)
        async def request(*args, headers=None, **kwargs):
            contextual = self._chat is not None and self._chat.type != ChatType.PRIVATE
            if contextual and not self._context_loaded and name != 'chat_telegram':
                await self._load_chat()

            request_headers = self._headers | (headers or {})
            if contextual and self._chat_data is not None:
                chat_id = str(self._chat_data.chat_id)
                if request_headers.get('chat_id', chat_id) == chat_id:
                    request_headers.setdefault('chat_settings', self._chat_data.settings.model_dump_json())
                    # The chat lookup can target another Telegram chat.
                    if name != 'chat_telegram':
                        request_headers.setdefault('chat_id', chat_id)

            result = await method(*args, headers=request_headers, **kwargs)
            if contextual:
                if name == 'chat_delete' and isinstance(result, schemas.AnswerChatBody):
                    if result.chat_id == getattr(self._chat_data, 'chat_id', None):
                        self._chat_data = None
                else:
                    self._remember_chat(result)
            return result

        return request
