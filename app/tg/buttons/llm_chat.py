from app.tg.buttons.base import BotIKB, MenuCall
from app.tg.callback.items import ItemInventoryCall
from app.tg.callback.llm_chat import LLMChatLimitCall


class LLMChatIKB(BotIKB):
    def controls(self):
        self.builder.button(text='📊 Мой лимит', callback_data=LLMChatLimitCall(tg_id=self.tg_id))
        self.builder.button(text='🛒 Купить билет', callback_data=MenuCall(where='shop', tg_id=self.tg_id))
        self.builder.button(text='🎒 Использовать билет', callback_data=ItemInventoryCall(tg_id=self.tg_id))
        return self.builder.adjust(1, 2).as_markup()
