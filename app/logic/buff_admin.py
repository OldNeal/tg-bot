from app.core.schemas import BuffGrantInput
from app.logic.base import BaseLogic
from app.logic.utils import class_decor


@class_decor
class BuffAdminLogic(BaseLogic):
    async def grant(self, data: BuffGrantInput):
        return await self.client.admin_buff_grant(data, headers=self.admin_headers())

    async def revoke(self, grant_id: int):
        return await self.client.admin_buff_revoke(grant_id, headers=self.admin_headers())

    async def grants(self, page: int):
        return await self.client.admin_buff_list(page=page, per_page=5, headers=self.admin_headers())

    async def catalog(self):
        return (await self.client.admin_buff_catalog(headers=self.admin_headers())).root

    async def player_buffs(self, user_id: int, page: int):
        return await self.client.buff_list(history=False, page=page, per_page=5, headers={'user_id': str(user_id)})
