from app.tg.buttons.base import BotIKB
from app.tg.callback.promocode import PromoCodeCall, PromoRewardCall
from app.tg.deep.base import PromoCodeDeep


class PromoCodeIKB(BotIKB):
    def deep_menu(self, message_id=None, chat_id=None):
        self.builder.button(text='🗨️ Перейти в лс', url=PromoCodeDeep(message_id=message_id, chat_id=chat_id).url())
        return self.builder.as_markup()

    def inventory(self, data, selected, reward_ref: str):
        page = data.page.number if data.page else 0
        for item in data.items:
            if not item.quantity:
                continue
            chosen = next((reward['quantity'] for reward in selected if reward['item_id'] == item.item_id), None)
            marker = f'✅ {chosen} × ' if chosen else ''
            self.builder.button(
                text=f'{marker}{item.emodzi or "📦"} {item.name[:30]} ({item.quantity} шт.)',
                callback_data=PromoRewardCall(tg_id=self.tg_id, reward_ref=reward_ref, action='pick', item_id=item.item_id),
            )
        if page > 0:
            self.builder.button(text='⬅️', callback_data=PromoCodeCall(tg_id=self.tg_id, action='inventory', page=page - 1))
        if data.page and page < data.page.max - 1:
            self.builder.button(text='➡️', callback_data=PromoCodeCall(tg_id=self.tg_id, action='inventory', page=page + 1))
        self.builder.button(text='✨ Эффекты', callback_data=PromoCodeCall(tg_id=self.tg_id, action='buffs'))
        self.builder.button(text='✅ Готово', callback_data=PromoCodeCall(tg_id=self.tg_id, action='done'))
        self.builder.button(text='❌ Отменить', callback_data=PromoCodeCall(tg_id=self.tg_id, action='cancel'))
        return self.builder.adjust(1).as_markup()

    def buffs(self, entries, selected, reward_ref, page):
        for index, entry in enumerate(entries[page * 8:(page + 1) * 8], start=page * 8):
            marker = '✅ ' if any(b['definition'] == entry.definition for b in selected) else ''
            self.builder.button(text=f'{marker}✨ {entry.name[:35]}', callback_data=PromoRewardCall(
                tg_id=self.tg_id, reward_ref=reward_ref, action='buff', item_id=index))
        if page:
            self.builder.button(text='⬅️', callback_data=PromoCodeCall(tg_id=self.tg_id, action='buffs', page=page - 1))
        if (page + 1) * 8 < len(entries):
            self.builder.button(text='➡️', callback_data=PromoCodeCall(tg_id=self.tg_id, action='buffs', page=page + 1))
        self.builder.button(text='🎒 Предметы', callback_data=PromoCodeCall(tg_id=self.tg_id, action='inventory'))
        self.builder.button(text='✅ Готово', callback_data=PromoCodeCall(tg_id=self.tg_id, action='done'))
        self.builder.button(text='❌ Отменить', callback_data=PromoCodeCall(tg_id=self.tg_id, action='cancel'))
        return self.builder.adjust(1).as_markup()

    def buff_input(self, reward_ref):
        self.builder.button(text='↩️ К эффектам', callback_data=PromoRewardCall(tg_id=self.tg_id, reward_ref=reward_ref, action='buff_back'))
        self.builder.button(text='🗑 Убрать эффект', callback_data=PromoRewardCall(tg_id=self.tg_id, reward_ref=reward_ref, action='buff_remove'))
        return self.builder.adjust(1).as_markup()

    def quantity(self, reward_ref: str):
        self.builder.button(text='↩️ К предметам', callback_data=PromoRewardCall(tg_id=self.tg_id, reward_ref=reward_ref, action='back'))
        self.builder.button(text='🗑 Убрать из промокода', callback_data=PromoRewardCall(tg_id=self.tg_id, reward_ref=reward_ref, action='remove'))
        return self.builder.adjust(1).as_markup()

    def controls(self, *, confirm=False, cancel=False, no_cooldown=False, menu=False, page=None, has_next=False):
        if no_cooldown:
            self.builder.button(
                text='⏳ Без интервала',
                callback_data=PromoCodeCall(tg_id=self.tg_id, action='no_cooldown'),
            )
        if confirm:
            self.builder.button(text='✅ Подтвердить', callback_data=PromoCodeCall(tg_id=self.tg_id, action='confirm'))
        if page is not None:
            if page > 0:
                self.builder.button(text='⬅️', callback_data=PromoCodeCall(tg_id=self.tg_id, action='list', page=page - 1))
            if has_next:
                self.builder.button(text='➡️', callback_data=PromoCodeCall(tg_id=self.tg_id, action='list', page=page + 1))
            self.builder.button(text='🎟 Активировать', callback_data=PromoCodeCall(tg_id=self.tg_id, action='activate'))
        if cancel or confirm:
            self.builder.button(text='❌ Отменить', callback_data=PromoCodeCall(tg_id=self.tg_id, action='cancel'))
        if menu:
            self.builder.button(text='↩️ В главное меню', callback_data=PromoCodeCall(tg_id=self.tg_id, action='menu'))
        markup = self.builder.adjust(2).as_markup()
        return markup if markup.inline_keyboard else None
