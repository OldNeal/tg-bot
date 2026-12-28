from aiogram.types import InlineKeyboardButton

from app.tg.buttons.base import BotIKB
from app.tg.callback.buffs import BuffCardCall, BuffPageCall, OrganBuffPageCall, OrganBuffCardCall, buff_token
from app.tg.callback.organ import OrganCardContextCall, OrganInfoCall
from app.tg.callback.main import MainInfoCall, MainInfoByIdCall


class BuffIKB(BotIKB):
    def page(self, data, user_id=0):
        for item in data.items:
            self.builder.row(InlineKeyboardButton(
                text=item.name,
                callback_data=BuffCardCall(tg_id=self.tg_id, page=data.page, token=buff_token(item.definition), user_id=user_id).pack(),
            ))
        navigation = []
        for label, target in [('⬅️', data.page - 1), ('➡️', data.page + 1)]:
            if 0 <= target < data.pages:
                navigation.append(InlineKeyboardButton(
                    text=label, callback_data=BuffPageCall(tg_id=self.tg_id, page=target, user_id=user_id).pack(),
                ))
        if navigation:
            self.builder.row(*navigation)
        back = MainInfoByIdCall(user_id=user_id, tg_id=self.tg_id) if user_id else MainInfoCall(purpose_tg_id=self.tg_id, tg_id=self.tg_id)
        self.builder.row(InlineKeyboardButton(text='↩️ К карточке', callback_data=back.pack()))
        return self.builder.as_markup()

    def card(self, page, user_id=0):
        self.builder.row(InlineKeyboardButton(
            text='↩️ К эффектам', callback_data=BuffPageCall(tg_id=self.tg_id, page=page, user_id=user_id).pack(),
        ))
        return self.builder.as_markup()

    def organ_page(self, data, organ_id, context_ref, card_ref=''):
        for item in data.items:
            self.builder.row(InlineKeyboardButton(
                text=item.name,
                callback_data=OrganBuffCardCall(tg_id=self.tg_id, context_ref=context_ref, page=data.page, token=buff_token(item.definition)).pack(),
            ))
        navigation = []
        for label, target in [('⬅️', data.page - 1), ('➡️', data.page + 1)]:
            if 0 <= target < data.pages:
                navigation.append(InlineKeyboardButton(
                    text=label, callback_data=OrganBuffPageCall(tg_id=self.tg_id, context_ref=context_ref, page=target).pack(),
                ))
        if navigation:
            self.builder.row(*navigation)
        back = OrganCardContextCall(organ_id=organ_id, context_ref=card_ref, tg_id=self.tg_id) if card_ref else OrganInfoCall(organ_id=organ_id, tg_id=self.tg_id)
        self.builder.row(InlineKeyboardButton(text='↩️ К организации', callback_data=back.pack()))
        return self.builder.as_markup()

    def organ_card(self, page, context_ref):
        self.builder.row(InlineKeyboardButton(
            text='↩️ К эффектам', callback_data=OrganBuffPageCall(tg_id=self.tg_id, context_ref=context_ref, page=page).pack(),
        ))
        return self.builder.as_markup()
