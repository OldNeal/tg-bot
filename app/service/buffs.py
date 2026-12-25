from app.logic.buffs import BuffLogic
from app.service.base import BaseService, AnswerBody
from app.tg.buttons.buffs import BuffIKB
from app.tg.text.buffs import BuffText


class BuffService(BaseService):
    logic_class = BuffLogic
    text_class = BuffText
    ikb_class = BuffIKB

    async def page(self, history: bool = False, page: int = 0, part: int = 0):
        if history:
            page, part = 0, 0
        history = False
        data = await self.logic.list(history=history, page=max(page, 0))
        if data.page >= max(data.pages, 1):
            data = await self.logic.list(history=history, page=max(data.pages - 1, 0))
        parts = self.text.page(data, history)
        part = min(max(part, 0), len(parts) - 1)
        return await self.answer([AnswerBody(
            text=parts[part], data=data,
            reply_markup=self.IKB.page(history, data.page, data.pages, part, len(parts)),
        )])
