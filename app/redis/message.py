from collections.abc import AsyncIterator

from app.redis.base import BaseHashs, BaseStore


class MessageHashs(BaseHashs):
    TELEGRAM = 'message:telegram:*'
    BATCH_LOCK = 'message:telegram:batch:{tg_id}:lock'
    GET_ACTIVITY_POINT = 'message:telegram:notify:get-activity-point'
    LIMIT_EXHAUSTED = 'message:telegram:notify:limit-exhausted'
    ACCOUNT_LINK = 'message:telegram:notify:account-link'
    ACHIEVEMENT = 'message:telegram:notify:achievement'
    ITEM = 'message:telegram:notify:item:{action}'
    ORGAN = 'message:telegram:notify:organ:{action}'
    MADNESS = 'message:telegram:notify:madness:{action}'

    @classmethod
    def is_activity_points(cls, key: str) -> bool:
        return key == cls.GET_ACTIVITY_POINT or key.startswith(f'{cls.GET_ACTIVITY_POINT}:')

    @classmethod
    def organ(cls, action: str):
        if action not in {'rank', 'titul', 'kick', 'give', 'announcement'}:
            raise ValueError('Unknown organization notification action')
        return cls.ORGAN.format(action=action)

    @classmethod
    def item(cls, action: str):
        if action not in {'give', 'take', 'transfer', 'letter'}:
            raise ValueError('Unknown item notification action')
        return cls.ITEM.format(action=action)


class MessageStore(BaseStore):
    hashs_cls = MessageHashs
    hashs: type[MessageHashs]

    # Core can replace a notification while Telegram is sending the old one.
    _DELETE_IF_UNCHANGED = """
if redis.call('TYPE', KEYS[1]).ok ~= 'hash' then
    return 0
end
if redis.call('HLEN', KEYS[1]) * 2 ~= #ARGV then
    return 0
end
for i = 1, #ARGV, 2 do
    if redis.call('HGET', KEYS[1], ARGV[i]) ~= ARGV[i + 1] then
        return 0
    end
end
return redis.call('DEL', KEYS[1])
"""

    async def pending(self) -> AsyncIterator[tuple[str, dict[str, str]]]:
        async for key in self.client.scan_iter(match=self.hashs.TELEGRAM, _type='hash'):
            payload = await self.client.hgetall(key)
            if payload:
                yield key, payload

    def lock_batch(self, tg_id: str):
        return self.client.lock(self.hashs.BATCH_LOCK.format(tg_id=tg_id), timeout=120)

    async def current_batch(self, entries: dict[str, dict[str, str]]):
        pending = []
        for key, payload in entries.items():
            if await self.client.hgetall(key) == payload:
                pending.append((key, payload))
        return sorted(pending, key=lambda entry: (int(entry[1]['queued_at']), entry[0]))

    async def delete_if_unchanged(self, key: str, payload: dict[str, str]):
        fields = [value for pair in payload.items() for value in pair]
        return await self.client.eval(self._DELETE_IF_UNCHANGED, 1, key, *fields)
