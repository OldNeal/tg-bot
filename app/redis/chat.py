from app.redis.base import BaseHashs, BaseStore


class ChatHashs(BaseHashs):
    TG_HASH = 'telegram_chat_id'


class ChatStore(BaseStore):
    hashs_cls = ChatHashs
    hashs: type[ChatHashs]

    async def get_chat_id(self, tg_id: int) -> int | None:
        value = await self.client.hget(self.hashs.TG_HASH, tg_id)
        return int(value) if value is not None else None
