from aiogram.types import InlineKeyboardMarkup

from app.tg.buttons.base import BotIKB
from app.tg.callback.base import MessageDeleteCall
from app.tg.callback.message import NotificationDisableCall, NotificationReadCall


class NotificationIKB(BotIKB):
    def notification(self, *, read: bool = False, disabled: bool = False) -> InlineKeyboardMarkup:
        if not read:
            self.builder.button(text='✅ Прочитано', callback_data=NotificationReadCall(tg_id=self.tg_id))
        self.builder.button(text='🗑 Удалить', callback_data=MessageDeleteCall(tg_id=self.tg_id))
        if not disabled:
            self.builder.button(
                text='🔕 Отключить уведомления',
                callback_data=NotificationDisableCall(tg_id=self.tg_id),
            )
        self.builder.adjust(2, 1)
        return self.builder.as_markup()
