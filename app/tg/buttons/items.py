from aiogram.types import DisabledButton, InlineKeyboardButton

from app.tg.buttons.base import BotIKB, MenuCall
from app.tg.callback.base import PageCall
from app.tg.callback.main import MainInfoCall
from app.tg.callback.items import (
    UnifiedUseCall,
    ItemInfoCall,
    ItemDraftBackCall,
    ItemInventoryPageCall,
    ItemInstancePageCall,
    ItemQuantityCall,
    ItemTransferCall,
    ItemTransferFieldCall,
    ItemTransferUserCall,
    ItemTransferUsersPageCall,
    ItemTransferPageCall,
    ItemTransferSelectCall,
    ItemsPageCall,
    ItemActionCall,
    ItemUseCall,
    ItemUseChoiceCall,
    ItemUsePageCall,
    ItemUseSelectCall,
    ItemUseSelectedActionCall,
    ItemUseStepCall,
)
from app.tg.text.base import BaseText
from app.tg.user_search import USER_SEARCH_FIELDS
from app.validate.core import AnswerInventory, AnswerItems, AnswerUsersBody, ItemInfo, Page
from app.validate.item_action import ItemActionMetadata, action_token, item_actions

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
        items = [item for item in data.items if (item.parameters.transferable and item.parameters.player_transfer_allowed)]
        return self._item_selection(items, data.page, ItemTransferSelectCall, ItemTransferPageCall)

    def use_selection(self, items: list[ItemInfo], page: Page | None):
        self._item_selection(items, page, ItemUseSelectCall, ItemUsePageCall)
        self.builder.row(InlineKeyboardButton(text="↩️ К действиям", callback_data=UnifiedUseCall(choice=-2, tg_id=self.tg_id).pack()))
        return self.builder.as_markup()

    def _item_selection(
        self, items: list[ItemInfo], page: Page | None,
        select_call: type[ItemTransferSelectCall | ItemUseSelectCall], page_call: type[PageCall],
    ):
        page_number = page.number if page else 0
        for item in items:
            self.builder.button(
                text=self._item_label(item),
                callback_data=select_call(item_id=item.item_id, page=page_number, tg_id=self.tg_id),
            )
        self.builder.adjust(1)
        self._pages(page, page_call)
        return self.builder.as_markup()

    def _use_actions(
        self, item_id: int, page: int, actions: dict[str, ItemActionMetadata],
        callback_type: type[ItemUseCall] = ItemUseCall,
    ):
        for tag, action in actions.items():
            label = f'{action.button_emoji or ""} {action.button_text.strip()}'.strip()
            self.builder.row(InlineKeyboardButton(
                text=label[:60],
                callback_data=callback_type(
                    item_id=item_id, page=page, action_token=action_token(tag), tg_id=self.tg_id,
                ).pack(),
            ))

    def use_instances(self, item_id, page, options, token, instance_page):
        pages = (len(options) + 9) // 10
        current = max(0, min(instance_page, pages - 1))
        entries = list(options.items())[current * 10:(current + 1) * 10]
        self._use_actions(item_id, page, dict(entries), ItemUseSelectedActionCall)
        for target, label in ((current - 1, '◀️'), (current + 1, '▶️')):
            if 0 <= target < pages:
                self.builder.button(text=label, callback_data=ItemInstancePageCall(
                    item_id=item_id, page=page, action_token=token, tg_id=self.tg_id, instance_page=target,
                ))
        self.builder.button(text='↩️ К выбору предмета', callback_data=ItemUsePageCall(page=page, tg_id=self.tg_id))
        return self.builder.as_markup()

    def use_actions(self, item_id: int, page: int, actions: dict[str, ItemActionMetadata]):
        self._use_actions(item_id, page, actions, ItemUseSelectedActionCall)
        self.builder.button(
            text='↩️ К выбору предмета',
            callback_data=ItemUsePageCall(page=page, tg_id=self.tg_id),
        )
        return self.builder.as_markup()

    def transfer_recipient_fields(self, item_id: int, page: int, *, skip: ItemUseStepCall | None = None):
        for field, label in USER_SEARCH_FIELDS.items():
            self.builder.button(
                text=label, callback_data=ItemTransferFieldCall(field=field, tg_id=self.tg_id),
            )
        self.builder.button(
            text='💬 По ответу или пересланному сообщению',
            callback_data=ItemTransferFieldCall(field='message', tg_id=self.tg_id),
        )
        self.builder.adjust(1, 2, 2, 1)
        if skip is not None:
            self._action_step_button('Пропустить', skip)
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
        self.builder.adjust(2)
        if item.tag == ACTIVITY_POINTS_TAG:
            self.builder.row(InlineKeyboardButton(
                text='⚡ Лимиты активности',
                callback_data=ItemActionCall(
                    item_id=item.item_id,
                    source=source,
                    page=page,
                    action='activity_limits',
                    tg_id=self.tg_id,
                ).pack(),
            ))
        if source == 'inventory':
            if item.parameters.usable and any(stack.quantity > 0 for stack in item.stacks or []):
                self._use_actions(item.item_id, page, item_actions(item.actions))
            if (item.parameters.transferable and item.parameters.player_transfer_allowed) and item.quantity and item.quantity > 0:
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

    def _action_step_button(self, label: str, callback: ItemUseStepCall):
        self.builder.row(InlineKeyboardButton(
            text=label[:60], callback_data=callback.pack(),
        ))

    def action_prompt(
        self, item_id: int, page: int, *, button: tuple[str, ItemUseStepCall] | None = None,
        choices: list[tuple[str, ItemUseChoiceCall]] | None = None,
    ):
        for label, callback in choices or []:
            self._action_step_button(label, callback)
        if button is not None:
            self._action_step_button(*button)
        return self.quantity_cancel(item_id, 'inventory', page)

    def action_confirmation(self, item_id: int, page: int, callback: ItemUseStepCall):
        self._action_step_button('✅ Подтвердить', callback)
        return self.quantity_cancel(item_id, 'inventory', page, label='↩️ Отмена')

    def draft_back(self):
        self.builder.button(text='↩️ К предмету', callback_data=ItemDraftBackCall(tg_id=self.tg_id))
        return self.builder.as_markup()

    def quantity_cancel(
        self, item_id: int, source: str, page: int, owned_quantity: int | None = None,
        *, label: str = '↩️ К предмету',
    ):
        return self.builder.row(InlineKeyboardButton(
            text=label,
            callback_data=ItemInfoCall(
                item_id=item_id,
                source=source,
                page=page,
                owned_quantity=owned_quantity,
                tg_id=self.tg_id,
            ).pack()
        )).as_markup()
