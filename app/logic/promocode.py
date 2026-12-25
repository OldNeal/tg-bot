from app.logic.base import BaseLogic
from app.logic.utils import class_decor
from app.core.schemas import BaseExceptionResponse, HTTPValidationError


@class_decor
class PromoCodeLogic(BaseLogic):
    async def exists(self, code):
        data = await self.client.promocode_exists(self.schemas.QueryPromoCodeExists(
            code=code,
        ))
        if isinstance(data, BaseExceptionResponse):
            return data
        return data.exists

    async def buff_catalog(self):
        result = await self.client.admin_buff_catalog(headers=self.admin_headers())
        if isinstance(result, (BaseExceptionResponse, HTTPValidationError)):
            return result
        return result.root

    async def inventory(self, page=0):
        return await self.client.item_inventory(page=page)

    async def inventory_item(self, item_id):
        return await self.client.item_inventory_info(id=item_id)

    async def create(self, **values):
        return await self.client.promocode_create(self.schemas.QueryPromoCodeCreate(
            **values,
        ), headers=self.admin_headers())

    async def list(self, page=0):
        return await self.client.promocode_list(page=page)

    async def activate(self, code):
        return await self.client.promocode_activate(self.schemas.QueryPromoCodeActivate(
            code=code,
        ))
