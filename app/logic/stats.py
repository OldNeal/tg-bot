from app.validate.stats import LeaderboardKind
from app.logic.base import BaseLogic
from app.logic.utils import class_decor

@class_decor
class StatsLogic(BaseLogic):
    async def all(self):
        return await self.client.stats_all()

    async def leaderboard(self, kind: LeaderboardKind):
        return await self.client.stats_leaderboard(kind)

    async def search_path(self, value: str, page: int | None = None):
        return await self.client.search_path(value, page=page)
