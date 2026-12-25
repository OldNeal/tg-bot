from aiogram.types import InlineKeyboardButton

from app.tg.buttons.base import BotIKB, MenuCall
from app.tg.callback.buffs import BuffPageCall
from app.tg.callback.main import MainInfoCall


class BuffIKB(BotIKB):
    def page(self, history: bool, page: int, pages: int, part: int, parts: int):
        details = []
        if part > 0:
            details.append(InlineKeyboardButton(text="⬅️ Детали", callback_data=BuffPageCall(tg_id=self.tg_id, history=history, page=page, part=part - 1).pack()))
        if part + 1 < parts:
            details.append(InlineKeyboardButton(text="Детали ➡️", callback_data=BuffPageCall(tg_id=self.tg_id, history=history, page=page, part=part + 1).pack()))
        if details:
            self.builder.row(*details)
        navigation = []
        if page > 0:
            navigation.append(InlineKeyboardButton(text='⬅️', callback_data=BuffPageCall(tg_id=self.tg_id, history=history, page=page - 1).pack()))
        if page + 1 < pages:
            navigation.append(InlineKeyboardButton(text='➡️', callback_data=BuffPageCall(tg_id=self.tg_id, history=history, page=page + 1).pack()))
        if navigation:
            self.builder.row(*navigation)
        self.builder.row(InlineKeyboardButton(text='↩️ К карточке', callback_data=MainInfoCall(purpose_tg_id=self.tg_id, tg_id=self.tg_id).pack()))
        return self.builder.as_markup()
