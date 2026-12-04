from aiogram.types import DisabledButton, InlineKeyboardButton

from app.tg.buttons.base import BotIKB, MenuCall
from app.tg.callback.base import PageCall
from app.tg.callback.main import MainInfoCall
from app.tg.callback.items import (
    ItemInfoCall,
    ItemInventoryPageCall,
    ItemQuantityCall,
    ItemTransferCall,
    ItemTransferFieldCall,
    ItemTransferUserCall,
    ItemTransferUsersPageCall,
    ItemTransferPageCall,
    ItemTransferSelectCall,
    ItemsPageCall,
    ItemActionCall
)
from app.tg.text.base import BaseText
from app.tg.user_search import USER_SEARCH_FIELDS
from app.validate.core import AnswerInventory, AnswerItems, AnswerUsersBody, ItemInfo, Page

ACTIVITY_POINTS_TAG = 'activity_point'

class ItemIKB(BotIKB):
    @staticmethod
    def _item_label(item: ItemInfo):
        quantity = f' ({item.quantity} шт.)' if item.quantity and item.quantity > 1 else ''
        return f'{item.emodzi or "📦"} {item.name[:30]}{quantity}'

    def _item(self, item: ItemInfo, source: str, page: int):
        self.builder.button(
            text=self._item_label(item),
            callback_data=ItemInfoCall(
                item_id=item.item_id,
                source=source,
                page=page,
                owned_quantity=item.quantity if source == 'inventory' else None,
                tg_id=self.tg_id,
            ),
        )

    def _pages(self, page: Page | None, callback_type: type[PageCall]):
        if page is None or page.max <= 1:
            return

        buttons = []
        if page.number > 0:
            buttons.append(InlineKeyboardButton(
                text='⬅️',
                callback_data=callback_type(page=page.number - 1, tg_id=self.tg_id).pack(),
            ))
        else:
            buttons.append(InlineKeyboardButton(text='⬅️', disabled=DisabledButton()))

        if page.number < page.max - 1:
            buttons.append(InlineKeyboardButton(
                text='➡️',
                callback_data=callback_type(page=page.number + 1, tg_id=self.tg_id).pack(),
            ))
        else:
            buttons.append(InlineKeyboardButton(text='➡️', disabled=DisabledButton()))

        self.builder.row(*buttons)

    def inventory(self, data: AnswerInventory):
        for item in data.items:
            self._item(item, 'inventory', data.page.number if data.page else 0)
        if data.items:
            self.builder.adjust(1)
        self._pages(data.page, ItemInventoryPageCall)
        self.builder.row(InlineKeyboardButton(
            text='↩️ К карточке',
            callback_data=MainInfoCall(purpose_tg_id=self.tg_id, tg_id=self.tg_id).pack(),
        ))
        return self.builder.as_markup()

    def transfer_selection(self, data: AnswerInventory):
        page = data.page.number if data.page else 0
        for item in data.items:
            self.builder.button(
                text=self._item_label(item),
                callback_data=ItemTransferSelectCall(item_id=item.item_id, page=page, tg_id=self.tg_id),
            )
        self.builder.adjust(1)
        self._pages(data.page, ItemTransferPageCall)
        return self.builder.as_markup()

    def transfer_recipient_fields(self, item_id: int, page: int):
        for field, label in USER_SEARCH_FIELDS.items():
            self.builder.button(
                text=label, callback_data=ItemTransferFieldCall(field=field, tg_id=self.tg_id),
            )
        self.builder.button(
            text='💬 По ответу или пересланному сообщению',
            callback_data=ItemTransferFieldCall(field='message', tg_id=self.tg_id),
        )
        self.builder.adjust(1, 2, 2, 1)
        return self.quantity_cancel(item_id, 'inventory', page)

    def transfer_recipient_back(self, item_id: int, page: int):
        self.builder.row(InlineKeyboardButton(
            text='↩️ К выбору способа',
            callback_data=ItemTransferFieldCall(field='choose', tg_id=self.tg_id).pack(),
        ))
        return self.quantity_cancel(item_id, 'inventory', page)

    def transfer_users(self, data: AnswerUsersBody, item_id: int, page: int):
        for user in data.users:
            self.builder.button(
                text=f'{user.emodzi or "👤"} {BaseText.answer_user_name(user)[:24]}',
                icon_custom_emoji_id=user.custom_emodzi_id,
                callback_data=ItemTransferUserCall(user_id=user.user_id, tg_id=self.tg_id),
            )
        self.builder.adjust(1)
        self._pages(data.page, ItemTransferUsersPageCall)
        return self.transfer_recipient_back(item_id, page)

    def items(self, data: AnswerItems):
        for item in data.items:
            self._item(item, 'items', data.page.number if data.page else 0)
        if data.items:
            self.builder.adjust(1)
        self._pages(data.page, ItemsPageCall)
        self.builder.row(InlineKeyboardButton(
            text='↩️ В главное меню',
            callback_data=MenuCall(where='main', tg_id=self.tg_id).pack()
            ))
        return self.builder.as_markup()

    def item_info(
        self,
        item: ItemInfo,
        source: str,
        page: int,
        is_admin: bool,
        owned_quantity: int | None = None,
    ):
        if is_admin:
            self.builder.button(
                text='➕',
                callback_data=ItemQuantityCall(
                    item_id=item.item_id,
                    source=source,
                    page=page,
                    owned_quantity=owned_quantity,
                    action='give',
                    tg_id=self.tg_id,
                ),
            )
            self.builder.button(
                text='➖',
                callback_data=ItemQuantityCall(
                    item_id=item.item_id,
                    source=source,
                    page=page,
                    owned_quantity=owned_quantity,
                    action='take',
                    tg_id=self.tg_id,
                ),
            )
        if item.tag == ACTIVITY_POINTS_TAG:

            self.builder.button(
                text='⚡ Лимиты активности',
                callback_data=ItemActionCall(
                    item_id=item.item_id,
                    source=source,
                    page=page,
                    owned_quantity=owned_quantity,
                    action='activity_limits',
                    tg_id=self.tg_id,
                ),
            )

        self.builder.adjust(2, 1)
        if source == 'inventory':
            if item.quantity and item.quantity > 0:
                self.builder.row(InlineKeyboardButton(
                    text='🎁 Передать',
                    callback_data=ItemTransferCall(item_id=item.item_id, page=page, tg_id=self.tg_id).pack(),
                ))
            back_call = ItemInventoryPageCall(page=page, tg_id=self.tg_id).pack()
            back_text = '↩️ В инвентарь'
        else:
            back_call = ItemsPageCall(page=page, tg_id=self.tg_id).pack()
            back_text = '↩️ К каталогу'
        self.builder.row(InlineKeyboardButton(text=back_text, callback_data=back_call))
        return self.builder.as_markup()

    def quantity_cancel(self, item_id: int, source: str, page: int, owned_quantity: int | None = None):
        return self.builder.row(InlineKeyboardButton(
            text='↩️ К предмету',
            callback_data=ItemInfoCall(
                item_id=item_id,
                source=source,
                page=page,
                owned_quantity=owned_quantity,
                tg_id=self.tg_id,
            ).pack()
        )).as_markup()
