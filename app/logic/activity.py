from app.logic.base import BaseLogic
from app.logic.utils import class_decor


@class_decor
class ActivityLogic(BaseLogic):
    async def activity(self, message_count: int = 1):
        return await self.client.activity_points(message_count)

    async def activity_reset(self, purpose_tg_id: int | None):
        user_id = self.user_id if purpose_tg_id is None else await self.get_user_id(purpose_tg_id)
        return await self.client.activity_points_limit_reset(user_id, headers=self.admin_headers())

    async def activity_reset_global(self):
        return await self.client.activity_points_limit_reset_global(headers=self.admin_headers())

    async def limits(self):
        return await self.client.activity_points_limit()
