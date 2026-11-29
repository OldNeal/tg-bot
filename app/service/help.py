from aiogram.enums import ChatType

from app.service.base import BaseService, AnswerBody
from app.logic.main import MainLogic
from app.tg.text.help import HelpText
from app.tg.buttons.help import HelpIKB
from app.tg.fsm.utils import FSMUtils

class HelpService(BaseService):
    logic_class: type[MainLogic] = MainLogic
    logic: MainLogic
    text_class: type[HelpText] = HelpText
    text: type[HelpText]
    ikb_class: type[HelpIKB] = HelpIKB
    IKB: HelpIKB
    fsm: FSMUtils

    async def main(self):
        return await self.answer([
            AnswerBody(
                text=self.text.main(),
                reply_markup=self.IKB.main(),
            )
        ])

    async def cmds(self):
        private = self.chat.type == ChatType.PRIVATE
        return await self.answer([
            AnswerBody(
                text=self.text.cmds(private=private, admin=private and self.tg_id_in_admins),
                reply_markup=self.IKB.cmds(),
            )
        ])

    async def beyonder_sistem(self):
        data = await self.logic.beyonder_sistem_info()
        return await self.answer([
            AnswerBody(
                text=self.text.beyonder_sistem(data),
                data=data,
                reply_markup=self.IKB.beyonder_sistem(),
            )
        ])
