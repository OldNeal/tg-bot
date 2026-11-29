from app.logic.base import BaseLogic
from app.logic.utils import class_decor
from app.core.schemas import BaseExceptionResponse


@class_decor
class PromoCodeLogic(BaseLogic):
    async def exists(self, code):
        data = await self.client.promocode_exists(self.schemas.QueryPromoCodeExists(
            user_id=await self.user_id, is_admin=self.is_admin, code=code,
        ))
        if isinstance(data, BaseExceptionResponse):
            return data
        return data.exists

    async def inventory(self, page=0):
        return await self.client.item_inventory(await self.body, page=page)

    async def inventory_item(self, item_id):
        return await self.client.item_inventory_info(await self.body, id=item_id)

    async def create(self, **values):
        return await self.client.promocode_create(self.schemas.QueryPromoCodeCreate(
            user_id=await self.user_id, is_admin=self.is_admin, **values,
        ))

    async def list(self, page=0):
        return await self.client.promocode_list(await self.body, page=page)

    async def activate(self, code):
        return await self.client.promocode_activate(self.schemas.QueryPromoCodeActivate(
            user_id=await self.user_id, code=code,
        ))
