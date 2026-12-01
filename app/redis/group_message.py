from uuid import uuid4

from app.redis.base import BaseHashs, BaseStore


class GroupMessageHashs(BaseHashs):
    @staticmethod
    def pending(bot_id: int) -> str:
        return f'telegram:group-message:delete:{bot_id}'


class GroupMessageStore(BaseStore):
    hashs_cls = GroupMessageHashs
    hashs: type[GroupMessageHashs]

    _REFRESH = """
if redis.call('EXISTS', KEYS[3]) == 1 then
    return 0
end
local ttl = redis.call('HGET', KEYS[2], ARGV[1]) or ARGV[3]
return redis.call('ZADD', KEYS[1], 'XX', 'GT', tonumber(ARGV[2]) + tonumber(ttl), ARGV[1])
"""
    _CLAIM_DUE = """
local due = redis.call('ZSCORE', KEYS[1], ARGV[1])
if not due or tonumber(due) > tonumber(ARGV[2]) then
    return 0
end
return redis.call('SET', KEYS[2], ARGV[3], 'NX', 'EX', 120)
"""
    _RELEASE_CLAIM = """
if redis.call('GET', KEYS[1]) == ARGV[1] then
    return redis.call('DEL', KEYS[1])
end
return 0
"""

    @staticmethod
    def member(chat_id: int, message_id: int, receiver_user_id: int | None) -> str:
        return f'{chat_id}:{message_id}:{receiver_user_id or 0}'

    async def schedule(
        self,
        bot_id: int,
        chat_id: int,
        message_id: int,
        delete_at: float,
        receiver_user_id: int | None = None,
        *,
        ttl: int,
    ) -> None:
        key = self.hashs.pending(bot_id)
        member = self.member(chat_id, message_id, receiver_user_id)
        async with self.client.pipeline(transaction=True) as pipe:
            pipe.zadd(key, {member: delete_at}, nx=True)
            pipe.hsetnx(f'{key}:ttl', member, ttl)
            await pipe.execute()

    async def refresh(
        self,
        bot_id: int,
        chat_id: int,
        message_id: int,
        now: float,
        default_ttl: int,
        receiver_user_id: int | None = None,
    ) -> None:
        key = self.hashs.pending(bot_id)
        member = self.member(chat_id, message_id, receiver_user_id)
        await self.client.eval(
            self._REFRESH, 3, key, f'{key}:ttl', f'{key}:deleting:{member}',
            member, now, default_ttl,
        )

    async def due(self, bot_id: int, now: float) -> list[str]:
        return await self.client.zrangebyscore(self.hashs.pending(bot_id), '-inf', now)

    async def claim_due(self, bot_id: int, member: str, now: float) -> str | None:
        key = self.hashs.pending(bot_id)
        token = uuid4().hex
        claimed = await self.client.eval(
            self._CLAIM_DUE, 2, key, f'{key}:deleting:{member}', member, now, token,
        )
        return token if claimed else None

    async def release_claim(self, bot_id: int, member: str, token: str) -> None:
        key = self.hashs.pending(bot_id)
        await self.client.eval(self._RELEASE_CLAIM, 1, f'{key}:deleting:{member}', token)

    async def remove(self, bot_id: int, member: str) -> None:
        key = self.hashs.pending(bot_id)
        async with self.client.pipeline(transaction=True) as pipe:
            pipe.zrem(key, member)
            pipe.hdel(f'{key}:ttl', member)
            pipe.delete(f'{key}:deleting:{member}')
            await pipe.execute()
