from typing import Literal

from app.exception.items import ItemUnknownActionError
from app.logic.base import BaseLogic
from app.logic.utils import class_decor
from app.validate.core import BaseExceptionResponse


@class_decor
class ItemLogic(BaseLogic):
    async def item_info(self, item_id: int, source: Literal['inventory', 'items'] = 'items'):
        if source == 'inventory':
            return await self.client.item_inventory_info(id=item_id)
        return await self.client.item_info(item_id)

    async def inventory(self, page: int | None = None):
        return await self.client.item_inventory(page=page)

    async def items(self, page: int | None = None):
        return await self.client.item_list(page=page)

    async def transfer(
        self, item_id: int, quantity: int, recipient_tg_id: int | None = None,
        *, purpose_user_id: int | None = None,
    ):
        if purpose_user_id is None:
            purpose_user_id = await self.get_user_id(recipient_tg_id)
        return await self.client.item_transfer(
            self.schemas.QueryItemTransfer(
                purpose_user_id=purpose_user_id,
                item_id=item_id,
                quantity=quantity,
            ),
        )

    async def change_item(
        self,
        action: str,
        item_id: int,
        quantity: int,
        purpose_tg_id: int | None = None,
        *,
        purpose_user_id: int | None = None,
    ):
        if purpose_user_id is None:
            purpose_user_id = await self.get_user_id(purpose_tg_id or self.purpose_tg_id)
        data = self.schemas.QueryItemChange(
            purpose_user_id=purpose_user_id,
            item_id=item_id,
            quantity=quantity,
        )
        if action == 'give':
            return await self.client.item_give(data, headers=self.admin_headers())
        if action == 'take':
            return await self.client.item_take(data, headers=self.admin_headers())
        raise ItemUnknownActionError()
