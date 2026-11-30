from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.tg.buttons.base import BotIKB
from app.tg.callback.base import BackCall, PageCall


class FeaturePageCall(PageCall, prefix='feature_page'):
    pass


class FeatureBackCall(BackCall, prefix='feature_back'):
    pass


class FeatureListIKB(BotIKB):
    def navigation(self, page: int, page_count: int) -> InlineKeyboardMarkup:
        if page > 0:
            self.builder.button(
                text='⬅️',
                callback_data=FeaturePageCall(page=page - 1, tg_id=self.tg_id),
            )
        if page + 1 < page_count:
            self.builder.button(
                text='➡️',
                callback_data=FeaturePageCall(page=page + 1, tg_id=self.tg_id),
            )
        self.builder.adjust(2)
        self.builder.row(
            InlineKeyboardButton(
                text='Назад',
                callback_data=FeatureBackCall(where='menu', tg_id=self.tg_id).pack(),
            )
        )
        return self.builder.as_markup()
