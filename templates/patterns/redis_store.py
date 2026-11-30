from app.redis.base import BaseHashs, BaseStore


class FeatureHashs(BaseHashs):
    @staticmethod
    def draft(tg_id: int) -> str:
        return f'telegram:feature:draft:{tg_id}'


class FeatureStore(BaseStore):
    hashs_cls = FeatureHashs
    hashs: type[FeatureHashs]

    async def save_draft(self, tg_id: int, text: str, ttl: int = 900) -> None:
        await self.client.set(self.hashs.draft(tg_id), text, ex=ttl)

    async def get_draft(self, tg_id: int) -> str | None:
        return await self.client.get(self.hashs.draft(tg_id))

    async def delete_draft(self, tg_id: int) -> None:
        await self.client.delete(self.hashs.draft(tg_id))
