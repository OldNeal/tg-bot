from app.logic.base import BaseLogic
from app.logic.utils import class_decor


@class_decor
class BuffLogic(BaseLogic):
    async def list(self, history: bool = False, page: int = 0, user_id: int = 0):
        return await self.client.buff_list(history=history, page=page, per_page=5, headers={'user_id': str(user_id)} if user_id else None)

    async def detail(self, definition: str, user_id: int = 0):
        return await self.client.buff_detail(definition=definition, history=False, headers={'user_id': str(user_id)} if user_id else None)
