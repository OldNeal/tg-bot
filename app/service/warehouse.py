from html import escape
from secrets import randbelow
import json5

from app.core.schemas import WarehouseTransfer
from app.exception.base import CoreError
from app.tg.buttons.warehouse import WarehouseIKB
from app.tg.buttons.items import ItemIKB
from app.tg.callback.warehouse import WarehouseCall
from app.tg.fsm.state import OrganFeaturesState
from app.tg.text.warehouse import WarehouseText as Text
from app.tg.text.items import ItemText
from app.validate.tg import AnswerBody
from app.tg.settings import selected_setting_group, visible_setting_groups


class WarehouseMixin:
    async def warehouse_screen(self, keyboard, text):
        return await self.answer([AnswerBody(text=text, reply_markup=keyboard.builder.as_markup())])

    async def warehouse(self, call: WarehouseCall):
        if call.action == 'confirm':
            return await self.warehouse_confirm(call.value)
        await self.clear_input()
        permissions = await self.logic.button_permissions()
        if not permissions.is_member or permissions.organ_id != call.organ_id:
            raise CoreError('Организация изменилась. Откройте карточку заново.')
        keyboard = WarehouseIKB(self.tg_id, call.organ_id, call.warehouse_id)
        warehouses = list(await self.logic.warehouses())
        if call.action == 'list':
            total = max(1, (len(warehouses) + 7) // 8)
            page = min(call.page, total - 1)
            keyboard.list(warehouses[page * 8:page * 8 + 8], page, total, permissions.is_manage_warehouse)
            title = '📦 <b>Склады</b> ' + Text.page_text(page, total)
            text = 'Выберите склад' if warehouses else 'Складов пока нет'
            return await self.warehouse_screen(keyboard, f'{title.rstrip()}\n\n{text}')
        if call.action == 'create' and permissions.is_manage_warehouse:
            return await self.warehouse_prompt(keyboard, 'create')
        warehouse = next((w for w in warehouses if w.id == call.warehouse_id), None)
        if not warehouse:
            raise CoreError('Склад недоступен. Откройте список складов заново.')
        if call.action == 'open':
            keyboard.card(warehouse, permissions.is_manage_warehouse_access)
            return await self.warehouse_screen(keyboard, Text.card(warehouse))
        if call.action in ('items', 'inventory', 'item', 'deposit', 'take', 'move', 'withdraw'):
            return await self.warehouse_items(call, keyboard, warehouse, warehouses)
        if warehouse.permissions.manage:
            if call.action == 'rename':
                return await self.warehouse_prompt(keyboard, 'rename')
            if call.action == 'delete':
                return await self.warehouse_review(keyboard, 'delete', f'🗑️ Удалить склад «{escape(warehouse.name)}»?')
        if permissions.is_manage_warehouse_access:
            return await self.warehouse_options(call, keyboard, warehouse)
        raise CoreError('У вас нет прав на это действие.')

    async def warehouse_items(self, call, keyboard, warehouse, warehouses):
        action, item_id = call.action, call.value
        rights = warehouse.permissions
        if action == 'withdraw' and rights.withdraw and not rights.view:
            return await self.warehouse_prompt(keyboard, 'withdraw', source=warehouse.name, target='Инвентарь')
        if action in ('inventory', 'deposit') and not rights.deposit:
            raise CoreError('У вас нет права пополнять склад.')
        if action in ('items', 'item', 'take', 'move') and not rights.view:
            raise CoreError('У вас нет права просматривать склад.')
        if action in ('items', 'inventory'):
            inventory = action == 'inventory'
            data = await self.logic.warehouse_items(0 if inventory else warehouse.id, call.page)
            for item in data.items:
                label = ItemIKB._item_label(item)
                keyboard.button(label, 'deposit' if inventory else 'item', item.item_id, call.page)
            if data.page:
                keyboard.pages(action, data.page.number, data.page.max)
            if not inventory and rights.deposit:
                keyboard.button('📥 Положить', 'inventory')
            keyboard.back()
            return await self.warehouse_screen(keyboard, Text.items(warehouse, data, inventory))
        if action == 'deposit':
            item = await self.logic.inventory_item(item_id)
            if not item.parameters.transferable or not item.parameters.warehouse_deposit_allowed:
                raise CoreError('Этот предмет нельзя положить на склад.')
            return await self.warehouse_prompt(keyboard, 'quantity', item=item.name, item_id=item_id,
                                               maximum=item.quantity, source='Инвентарь', target=warehouse.name,
                                               target_id=warehouse.id)
        if action not in ('item', 'take', 'move'):
            raise CoreError('Действие недоступно.')
        data = await self.logic.warehouse_items(warehouse.id, call.page)
        item = next((i for i in data.items if i.item_id == item_id), None)
        if not item:
            raise CoreError('Предмета больше нет на этой странице.')
        destinations = [w for w in warehouses if w.id != warehouse.id and w.permissions.deposit]
        if action == 'item':
            if rights.withdraw:
                keyboard.button('📤 Забрать в инвентарь', 'take', item_id, call.page)
                if item.parameters.transferable and item.parameters.warehouse_deposit_allowed:
                    for target in destinations:
                        keyboard.button(f'📦 На склад «{target.name}»', 'move', item_id, call.page,
                                        target=target.id)
            keyboard.button('↩️ Назад', 'items', page=call.page)
            return await self.warehouse_screen(keyboard, ItemText.item_info(item))
        if not rights.withdraw:
            raise CoreError('У вас нет права забирать предметы.')
        target = next((w for w in destinations if w.id == call.target), None)
        if action == 'move' and not target:
            raise CoreError('Склад назначения недоступен.')
        return await self.warehouse_prompt(keyboard, 'quantity', item=item.name, item_id=item_id,
                                           maximum=item.quantity, source=warehouse.name, source_id=warehouse.id,
                                           target=target.name if target else 'Инвентарь',
                                           target_id=target.id if target else None)

    async def warehouse_options(self, call, keyboard, warehouse):
        action, user_id = call.action, call.value
        if action == 'members':
            data = await self.logic.info_members(organ_id=call.organ_id, page=call.page)
            for entry in data.members:
                user = entry.purpose or entry.user
                if user.user_id != self.user_id:
                    keyboard.button(f'👤 {user.name or user.user_id}', 'access', user.user_id)
            if data.page:
                keyboard.pages(action, data.page.number, data.page.max)
            keyboard.back()
            return await self.warehouse_screen(keyboard, '👥 <b>Права участников</b>\n\nВыберите участника.')
        if action == 'description':
            return await self.warehouse_prompt(keyboard, action)
        if action == 'json':
            values = (await self.logic.warehouse_settings(warehouse.id)).values
            keyboard.button('✏️ Изменить через JSON', 'json_edit')
            keyboard.button('⚙️ Редактировать кнопками', 'settings')
            keyboard.button('🔩 Сбросить все настройки', 'reset')
            keyboard.back()
            return await self.warehouse_screen(keyboard, self.text.settings_values(values))
        if action == 'json_edit':
            return await self.warehouse_prompt(keyboard, 'json_edit')
        if action == 'reset':
            return await self.warehouse_review(keyboard, action, '⚙️ Сбросить настройки склада?')
        if action == 'clear':
            await self.logic.warehouse_edit(warehouse.id, {'description': None})
            action = 'settings'
        if action.startswith('rank_'):
            key = action[5:]
            if key not in Text.rights:
                raise CoreError('Неизвестная настройка.')
            if user_id == 0:
                for rank in range(10):
                    keyboard.button(f'До ранга {rank}', action, rank + 1)
                keyboard.button('По настройкам организации', action, 11)
                keyboard.back('settings')
                return await self.warehouse_screen(keyboard, f'⚙️ <b>{Text.rights[key]}</b>\n\nВыберите ранг.')
            await self.logic.warehouse_edit(warehouse.id, {key: None if user_id == 11 else user_id - 1})
            action = 'settings'
        if action in ('settings', 'group'):
            groups = (await self.logic.warehouse_settings_detail(warehouse.id)).settings.groups
            if not visible_setting_groups(groups):
                keyboard.back()
                return await self.warehouse_screen(
                    keyboard,
                    '⚠️ Core не вернул настройки склада. Обновите и перезапустите core, затем откройте настройки снова.',
                )
            group_tag = {1: 'permission', 2: 'appearance'}.get(user_id) if action == 'group' else None
            group = selected_setting_group(groups, group_tag)
            parameters = [p for p in group.parametrs if not p.is_hidden and p.is_redact] if group else []
            for parameter in parameters:
                action = {'name': 'rename', 'description': 'description'}.get(parameter.tag, 'rank_' + parameter.tag)
                keyboard.button(f'{parameter.emodzi or "⚙️"} {parameter.name}'[:60], action)
            keyboard.builder.adjust(2)
            keyboard.setting_groups(
                groups, group.tag if group else None,
                lambda tag: WarehouseCall(
                    tg_id=self.tg_id, organ_id=call.organ_id, warehouse_id=warehouse.id,
                    action='group', value={'permission': 1, 'appearance': 2}.get(tag, 0),
                ),
            )
            if any(p.tag == 'description' and p.value is not None for p in parameters):
                keyboard.button('🔩 Сбросить описание', 'clear')
            keyboard.button('🔩 Сбросить все настройки', 'reset')
            keyboard.button('🧾 Редактировать через JSON', 'json')
            keyboard.back()
            return await self.warehouse_screen(keyboard, Text.settings_editor(groups, group.tag if group else None))
        if action == 'access' or action in Text.rights:
            member = await self.logic.member(user_id=user_id)
            user = member.purpose or member.user
            values = (await self.logic.warehouse_access(warehouse.id, user_id)).model_dump()
            if action in Text.rights:
                values[action] = {None: True, True: False, False: None}[values[action]]
                await self.logic.warehouse_access_edit(warehouse.id, user_id, values)
            for key, label in Text.rights.items():
                keyboard.button(f'⚙️ {label}', key, user_id)
            keyboard.back('members')
            text = Text.member_access(warehouse, user, values)
            return await self.warehouse_screen(keyboard, text + '\n\nНажмите на право, чтобы изменить его.')
        raise CoreError('Действие недоступно.')

    async def warehouse_prompt(self, keyboard, operation, **draft):
        keyboard.back('list' if operation == 'create' else 'open')
        text = Text.prompts[operation]
        if draft.get('maximum'):
            text += f'\nДоступно: {draft["maximum"]}'
        [prompt] = await self.warehouse_screen(keyboard, text)
        await self.feature_fsm.update_data(action='warehouse', organ_id=keyboard.organ_id,
                                          warehouse_id=keyboard.warehouse_id, operation=operation, draft=draft)
        await self.feature_fsm.save_message(prompt.chat.id, prompt.message_id)
        await self.feature_fsm.set_state(OrganFeaturesState.input)
        return [prompt]

    async def warehouse_review(self, keyboard, operation, text, **draft):
        token = randbelow(2_147_483_647)
        keyboard.confirm(token, '✅ Подтвердить')
        messages = await self.warehouse_screen(keyboard, text)
        await self.feature_fsm.update_data(action='warehouse', organ_id=keyboard.organ_id,
                                          warehouse_id=keyboard.warehouse_id, operation=operation,
                                          draft=draft, token=token)
        await self.feature_fsm.set_state(OrganFeaturesState.confirm)
        return messages

    async def warehouse_input(self, raw):
        await self.check_input_organization()
        state = self.feature_fsm
        operation = await state.get_value('operation')
        organ_id = await state.get_value('organ_id')
        warehouse_id = await state.get_value('warehouse_id')
        keyboard = WarehouseIKB(self.tg_id, organ_id, warehouse_id)
        draft = await state.get_value('draft')
        previous = await state.get_message()
        text = raw.strip()
        if operation in ('withdraw', 'quantity'):
            maximum = draft.get('maximum') or 2_147_483_647
            if not text.isdecimal() or len(text) > 10 or not 1 <= int(text) <= maximum:
                keyboard.back()
                return await self.warehouse_screen(keyboard, f'Введите число от 1 до {maximum}.')
            if operation == 'withdraw':
                messages = await self.warehouse_prompt(keyboard, 'quantity', **draft, source_id=warehouse_id,
                                                       item_id=int(text), item=f'Предмет №{text}')
            else:
                messages = await self.warehouse_review(keyboard, 'transfer', Text.transfer(draft, int(text)),
                                                       **draft, quantity=int(text))
        else:
            if operation == 'json_edit':
                try:
                    values = json5.loads(text)
                    if not isinstance(values, dict):
                        raise ValueError
                except (ValueError, TypeError):
                    keyboard.back('json')
                    return await self.warehouse_screen(keyboard, '⚠️ Введите настройки в формате JSON.')
                await self.logic.warehouse_edit(warehouse_id, values)
            elif not text or (operation != 'description' and len(text) > 50):
                keyboard.back('list' if operation == 'create' else 'open')
                return await self.warehouse_screen(keyboard, Text.prompts[operation])
            elif operation == 'create':
                warehouse_id = (await self.logic.warehouse_create(text)).id
            elif operation == 'rename':
                await self.logic.warehouse_rename(warehouse_id, text)
            elif operation == 'description':
                await self.logic.warehouse_edit(warehouse_id, {'description': text})
            await self.clear_input()
            messages = await self.warehouse(WarehouseCall(tg_id=self.tg_id, organ_id=organ_id,
                warehouse_id=warehouse_id, action='json' if operation == 'json_edit'
                else 'settings' if operation == 'description' else 'open'))
        await self.delete_feature_prompt(previous, messages[0])
        return messages

    async def warehouse_confirm(self, token):
        state = self.feature_fsm
        if (await state.get_state() != OrganFeaturesState.confirm.state
                or await state.get_value('action') != 'warehouse' or await state.get_value('token') != token):
            raise CoreError('Подтверждение устарело. Откройте склад заново.')
        await self.check_input_organization()
        organ_id = await state.get_value('organ_id')
        warehouse_id = await state.get_value('warehouse_id')
        operation = await state.get_value('operation')
        draft = await state.get_value('draft')
        if operation == 'delete':
            await self.logic.warehouse_delete(warehouse_id)
        elif operation == 'reset':
            await self.logic.warehouse_reset(warehouse_id)
        else:
            await self.logic.warehouse_transfer(WarehouseTransfer(
                item_id=draft['item_id'], quantity=draft['quantity'],
                source_warehouse_id=draft.get('source_id'), target_warehouse_id=draft.get('target_id'),
            ))
        await self.clear_input()
        keyboard = WarehouseIKB(self.tg_id, organ_id, warehouse_id)
        if operation == 'delete':
            keyboard.button('↩️ К складам', 'list')
            text = '✅ Склад удалён.'
        else:
            keyboard.back()
            text = '✅ Настройки сброшены.' if operation == 'reset' else '✅ Предметы перенесены.'
        return await self.warehouse_screen(keyboard, text)
