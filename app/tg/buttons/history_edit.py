from app.tg.buttons.base import BotIKB
from app.tg.callback.beyonder import BeyonderHistoryEditCall


class HistoryEditIKB(BotIKB):
    def editor(self, confirm=False):
        if confirm:
            self.builder.button(
                text='✅ Добавить', callback_data=BeyonderHistoryEditCall(tg_id=self.tg_id, action='confirm'),
            )
        self.builder.button(
            text='❌ Отмена', callback_data=BeyonderHistoryEditCall(tg_id=self.tg_id, action='cancel'),
        )
        return self.builder.adjust(2).as_markup()
