from typing import Literal

from pydantic import JsonValue

from app.exception.items import ItemUnknownActionError
from app.logic.base import BaseLogic
from app.logic.utils import class_decor, _check_core_response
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

    async def use(
        self, item_id: int, stack_id: int, arguments: dict[str, JsonValue],
        purpose_user_id: int | None, *, action: str, quantity: int = 1, request_id: str | None = None,
    ):
        result = _check_core_response(await self.client.execute_action(self.schemas.QueryAction(
            code=action, item=self.schemas.QueryItemUse(
                item_id=item_id, stack_id=stack_id, purpose_user_id=purpose_user_id,
                arguments=arguments, action=action, quantity=quantity,
            ),
        ), request_id=request_id))
        return result.result

    async def list_actions(self):
        return _check_core_response(await self.client.list_actions()).root

    async def execute_action(self, code: str, points: int | None, request_id: str):
        return await self.client.execute_action(
            self.schemas.QueryAction(code=code, points=points), request_id=request_id,
        )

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
