import json
from uuid import UUID

from app.redis.base import BaseHashs, BaseStore


class AccountLinkHashs(BaseHashs):
    @staticmethod
    def code(tg_id: int, request_id: str) -> str:
        return f'link:telegram:code:{tg_id}:{UUID(request_id).hex}'

    @staticmethod
    def request(request_id: str) -> str:
        return f'account-link:request:{UUID(request_id)}'


class AccountLinkStore(BaseStore):
    hashs_cls = AccountLinkHashs
    hashs: type[AccountLinkHashs]
    CODE_TTL = 120

    async def get_code(self, tg_id: int, request_id: str) -> str | None:
        code = await self.client.get(self.hashs.code(tg_id, request_id))
        if code is None:
            legacy_key = f'link:telegram:code:{tg_id}:{UUID(request_id)}'
            code = await self.client.get(legacy_key)
        return code

    async def save_code(self, tg_id: int, request_id: str, code: str) -> None:
        await self.client.set(self.hashs.code(tg_id, request_id), code, ex=self.CODE_TTL)

    async def delete_code(self, tg_id: int, request_id: str) -> None:
        await self.client.delete(
            self.hashs.code(tg_id, request_id),
            f'link:telegram:code:{tg_id}:{UUID(request_id)}',
        )

    def lock_delivery(self, request_id: str):
        return self.client.lock(f'{self.hashs.request(request_id)}:lock', timeout=60, blocking_timeout=2)

    async def pending_delivery(self, delivery_key: str, request_id: str) -> dict | None:
        if not await self.client.exists(delivery_key):
            return None
        raw = await self.client.get(self.hashs.request(request_id))
        request = json.loads(raw) if raw else None
        if request and request['status'] in {'delivering', 'pending'}:
            return request
        await self.client.delete(delivery_key)
        return None

    async def acknowledge_delivery(
        self, delivery_key: str, request_id: str, request: dict, *, failed: bool,
    ) -> None:
        if failed:
            request.update(status='delivery_failed', code_digest='')
        else:
            request['status'] = 'pending'
        async with self.client.pipeline(transaction=True) as pipe:
            pipe.set(self.hashs.request(request_id), json.dumps(request), xx=True, keepttl=True)
            pipe.delete(delivery_key)
            await pipe.execute()
