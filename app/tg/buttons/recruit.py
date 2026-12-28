from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from app.tg.buttons.base import BotIKB
from app.tg.callback.recruit import RecruitCall
from app.tg.text.base import BaseText
from app.tg.user_search import USER_SEARCH_FIELDS


class RecruitIKB(BotIKB):
    def choices(self, scope, entries, page, max_page, context_ref, *, is_search):
        def call(action, ref='0', number=0):
            return RecruitCall(tg_id=self.tg_id, action=action, scope=scope, ref=ref, page=number)

        for entry in entries:
            if scope == 'n':
                name = BaseText.answer_user_name(entry)
                target = entry.user_id
                action = 'invite'
            else:
                name = entry.name
                target = entry.id
                action = 'apply'
            emoji = '' if entry.custom_emodzi_id else f'{entry.emodzi or ("👤" if scope == "n" else "🏛")} '
            self.builder.button(
                text=f'{emoji}{name[:30]} · {target}', icon_custom_emoji_id=entry.custom_emodzi_id,
                callback_data=call(action, f'{target}.{context_ref}', page),
            )
        self.builder.adjust(1)
        pages = []
        if page > 0:
            pages.append(InlineKeyboardButton(text='⬅️', callback_data=call('choices', context_ref, page - 1).pack()))
        if page + 1 < max_page:
            pages.append(InlineKeyboardButton(text='➡️', callback_data=call('choices', context_ref, page + 1).pack()))
        if pages:
            self.builder.row(*pages)
        self.builder.button(text='🔎 Поиск', callback_data=call('search_fields'))
        if is_search:
            self.builder.button(text='🔄 Сбросить поиск', callback_data=call('choices'))
        self.builder.button(text='↩️ К списку', callback_data=call('list'))
        return self.builder.as_markup()

    def search_fields(self, scope) -> InlineKeyboardMarkup:
        for field, label in USER_SEARCH_FIELDS.items():
            self.builder.button(text=label, callback_data=RecruitCall(
                tg_id=self.tg_id, action='search_field', scope=scope, ref=field,
            ))
        self.builder.button(text='↩️ К списку', callback_data=RecruitCall(
            tg_id=self.tg_id, action='choices', scope=scope,
        ))
        return self.builder.adjust(1).as_markup()
