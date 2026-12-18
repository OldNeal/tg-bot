from app.tg.buttons.base import BotIKB
from app.tg.callback.base import MenuCall
from app.tg.callback.player import PlayerCardCall


class PlayerIKB(BotIKB):
    def card(self, *, private: bool):
        self.builder.button(text='🔄 Обновить', callback_data=PlayerCardCall(tg_id=self.tg_id))
        self.builder.button(text='↩️ В главное меню', callback_data=MenuCall(where='main', tg_id=self.tg_id))
        return self.builder.adjust(1).as_markup()
