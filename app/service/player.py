from aiogram.enums import ChatType

from app.logic.player import PlayerLogic
from app.service.base import AnswerBody, BaseService
from app.tg.buttons.player import PlayerIKB
from app.tg.text.player import PlayerText


class PlayerService(BaseService):
    logic_class = PlayerLogic
    text_class = PlayerText
    ikb_class = PlayerIKB

    async def card(self):
        data = await self.logic.card()
        return await self.answer([AnswerBody(
            text=self.text.card(data), data=data,
            reply_markup=self.IKB.card(private=self.chat.type == ChatType.PRIVATE),
        )])
