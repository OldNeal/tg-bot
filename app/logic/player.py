from app.logic.base import BaseLogic
from app.logic.utils import class_decor


@class_decor
class PlayerLogic(BaseLogic):
    async def card(self):
        return await self.client.player_card()
