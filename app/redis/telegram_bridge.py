import json

from app.redis.base import BaseHashs, BaseStore


MEDIA_TTL = 7 * 24 * 60 * 60


class TelegramBridgeHashs(BaseHashs):
    @staticmethod
    def prefix(source_id: int) -> str:
        return f'oldneal:telegram-discord:v1:{source_id}'

    @classmethod
    def file(cls, source_id: int, file_id: str) -> str:
        return f'{cls.prefix(source_id)}:file:{file_id}'

    @classmethod
    def events(cls, source_id: int) -> str:
        return f'{cls.prefix(source_id)}:events'


class TelegramBridgeStore(BaseStore):
    hashs_cls = TelegramBridgeHashs

    async def has_file(self, key: str) -> bool:
        return bool(await self.client.exists(key))

    async def enqueue(self, source_id: int, post: dict, payload: bytes | None) -> None:
        media = post['media']
        async with self.client.pipeline(transaction=True) as pipe:
            if payload is not None:
                pipe.set(media['key'], payload, ex=MEDIA_TTL)
            elif media:
                pipe.expire(media['key'], MEDIA_TTL)
            pipe.xadd(self.hashs.events(source_id), {'post': json.dumps(post, ensure_ascii=False)})
            await pipe.execute()
