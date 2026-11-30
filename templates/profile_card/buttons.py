from aiogram.types import InlineKeyboardMarkup

from app.tg.buttons.base import BotIKB
from templates.profile_card.callback import ProfileCaptionCall


class ProfileCardIKB(BotIKB):
    def card(self) -> InlineKeyboardMarkup:
        self.builder.button(
            text='Добавить подпись',
            callback_data=ProfileCaptionCall(tg_id=self.tg_id),
        )
        return self.builder.as_markup()
