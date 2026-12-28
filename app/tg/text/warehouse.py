from html import escape

from app.tg.text.base import BaseText
from app.tg.settings import selected_setting_group, setting_value_text


class WarehouseText(BaseText):
    rights = {'view': 'Просмотр', 'deposit': 'Пополнение', 'withdraw': 'Выдача'}
    access = {None: 'По настройкам склада', True: 'Разрешено', False: 'Запрещено'}
    prompts = {
        'create': '✒️ Введите название склада',
        'rename': '✒️ Введите новое название склада',
        'description': '✒️ Введите описание склада',
        'quantity': '✒️ Введите количество предметов для переноса',
        'withdraw': '✒️ Введите ID предмета, который хотите забрать',
        'json_edit': '✒️ Введите настройки в формате JSON',
    }

    @classmethod
    def title(cls, warehouse):
        return f'📦 <b>{escape(warehouse.name)}</b> · №{warehouse.id}'

    @classmethod
    def card(cls, warehouse):
        heading = cls.html(f'📦 {warehouse.name}').escape().bold()
        description = escape(warehouse.description[:3000]) if warehouse.description else '❌'
        return heading + cls.html.joined([
            f'🏷 ID: {warehouse.id}',
            f'📃 Описание: {description}',
        ]).blockquote()

    @classmethod
    def items(cls, warehouse, data, inventory):
        title = '🎒 <b>Инвентарь</b>' if inventory else cls.title(warehouse)
        if data.page and data.page.max > 1:
            title += f' {cls.page_text(data.page.number, data.page.max)}'
        if not data.items:
            return f'{title}\n\n{"Инвентарь" if inventory else "Склад"} пуст'
        return f'{title}\n\n🔎 Выберите предмет'

    @classmethod
    def settings(cls, warehouse, values):
        lines = [cls.title(warehouse), '', '⚙️ <b>Настройки склада</b>']
        for key, label in cls.rights.items():
            value = values.get(key)
            lines.append(f'{label}: {"По настройкам организации" if value is None else f"До ранга {value}"}')
        return '\n'.join(lines)

    @classmethod
    def settings_editor(cls, groups, group_tag=None):
        group = selected_setting_group(groups, group_tag)
        heading = cls.html(f'⚙️ Настройки склада ({group.name})' if group else '⚙️ Настройки склада').bold()
        if not group:
            return heading
        lines = [f'{cls.html(p.emodzi or "⚙️").emoji(p.custom_emodzi_id)} '
                 f'{cls.html(p.name).escape()}: {cls.html(str(setting_value_text(p))).escape()}'
                 for p in group.parametrs if not p.is_hidden]
        return heading + cls.html.joined(lines).blockquote() if lines else heading

    @classmethod
    def member_access(cls, warehouse, user, values):
        lines = [cls.title(warehouse), '', f'👤 <b>{escape(user.name or str(user.user_id))}</b>']
        for key, label in cls.rights.items():
            lines.append(f'{label}: {cls.access[values[key]]}')
        return '\n'.join(lines)

    @classmethod
    def transfer(cls, draft, quantity):
        return (f'📦 <b>Перенос предметов</b>\n\n{escape(draft["item"])} × {quantity}\n'
                f'Откуда: {escape(draft["source"])}\nКуда: {escape(draft["target"])}')
