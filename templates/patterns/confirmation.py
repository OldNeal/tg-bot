from aiogram.types import InlineKeyboardMarkup

from app.tg.buttons.base import BotIKB
from app.tg.callback.base import BaseCall


class FeatureConfirmCall(BaseCall, prefix='feature_confirm'):
    record_id: int
    confirmed: bool


class FeatureConfirmIKB(BotIKB):
    def confirm(self, record_id: int) -> InlineKeyboardMarkup:
        self.builder.button(
            text='Подтвердить',
            callback_data=FeatureConfirmCall(
                tg_id=self.tg_id, record_id=record_id, confirmed=True,
            ),
        )
        self.builder.button(
            text='Отмена',
            callback_data=FeatureConfirmCall(
                tg_id=self.tg_id, record_id=record_id, confirmed=False,
            ),
        )
        return self.builder.adjust(2).as_markup()
