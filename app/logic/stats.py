from app.validate.stats import LeaderboardKind
from app.logic.base import BaseLogic
from app.logic.utils import class_decor

@class_decor
class StatsLogic(BaseLogic):
    async def quest_ranking(self, weeks_ago: int):
        return await self.client.organ_quest_ranking(weeks_ago=weeks_ago, page=0, per_page=10)

    async def all(self):
        return await self.client.stats_all()

    async def leaderboard(self, kind: LeaderboardKind):
        return await self.client.stats_leaderboard(kind)

    async def search_path(self, value: str, page: int | None = None):
        return await self.client.search_path(value, page=page)

    async def sequence_beyonders(self, sequence: int, page: int = 0):
        return await self.client.stats_sequence_beyonders(sequence=sequence, page=page, per_page=5)
