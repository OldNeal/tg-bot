from aiogram.types import InlineKeyboardButton

from app.tg.buttons.base import BotIKB
from app.tg.callback.organ import OrganInfoCall
from app.tg.callback.warehouse import WarehouseCall


class WarehouseIKB(BotIKB):
    def __init__(self, tg_id: int, organ_id: int, warehouse_id: int = 0):
        super().__init__(tg_id)
        self.organ_id = organ_id
        self.warehouse_id = warehouse_id

    def button(self, text, action, value=0, page=0, *, warehouse_id=None, target=0):
        call = WarehouseCall(
            tg_id=self.tg_id, organ_id=self.organ_id, action=action, value=value, page=page,
            warehouse_id=self.warehouse_id if warehouse_id is None else warehouse_id, target=target,
        )
        self.builder.row(InlineKeyboardButton(text=text, callback_data=call.pack()))

    def pages(self, action, page, total, value=0):
        buttons = []
        for label, number in [('⬅️', page - 1), ('➡️', page + 1)]:
            if 0 <= number < total:
                call = WarehouseCall(tg_id=self.tg_id, organ_id=self.organ_id, warehouse_id=self.warehouse_id,
                                     action=action, page=number, value=value)
                buttons.append(InlineKeyboardButton(text=label, callback_data=call.pack()))
        if buttons:
            self.builder.row(*buttons)

    def back(self, action='open', value=0):
        self.button('↩️ Назад', action, value)

    def list(self, warehouses, page, total, can_create):
        for warehouse in warehouses:
            self.button(f'📦 {warehouse.name} · №{warehouse.id}', 'open', warehouse_id=warehouse.id)
        self.pages('list', page, total)
        if can_create:
            self.button('➕ Создать склад', 'create')
        call = OrganInfoCall(tg_id=self.tg_id, organ_id=self.organ_id)
        self.builder.row(InlineKeyboardButton(text='↩️ К организации', callback_data=call.pack()))

    def card(self, warehouse, can_edit):
        permissions = warehouse.permissions
        if permissions.view:
            self.button('📋 Содержимое', 'items')
        if permissions.deposit and not permissions.view:
            self.button('📥 Положить', 'inventory')
        if permissions.withdraw and not permissions.view:
            self.button('📤 Забрать', 'withdraw')
        if can_edit:
            self.button('⚙️ Настройки', 'settings')
            self.button('👥 Права участников', 'members')
        if permissions.manage:
            self.button('🗑️ Удалить склад', 'delete')
        self.button('↩️ К складам', 'list')

    def confirm(self, token, label, back='open'):
        self.button(label, 'confirm', token)
        self.button('❌ Отмена', back)
