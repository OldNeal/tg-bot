from app.tg.text.base import BaseText
from app.core.schemas import AnswerChatBody
from app.tg.settings import is_setting_available, selected_setting_group, values_by_tag


class ChatText(BaseText):
    @classmethod
    def private_chat_unavailable(cls):
        return '💬 Карточка чата недоступна в личных сообщениях'

    @classmethod
    def delete_confirm(cls, data: AnswerChatBody):
        name = data.telegram.fullname if data.telegram else 'Чат'
        return (
            f'🗑 Удалить сохранённые данные чата «{cls.html(name).escape()}»?'
            + cls.html.joined([
                'Будут удалены сведения о чате и его настройки в боте.',
                'При следующем обращении бот может создать запись заново.',
            ]).blockquote()
        )

    @classmethod
    def deleted(cls):
        return '✅ Сохранённые данные чата удалены'

    @classmethod
    def card(cls, data: AnswerChatBody):
        telegram = data.telegram
        chat_types = {
            'private': 'Личный чат',
            'group': 'Группа',
            'supergroup': 'Супергруппа',
            'channel': 'Канал',
        }
        title = '💬 ' + cls.html(telegram.fullname if telegram else 'Чат').escape()
        lines = [f'🏷 Внутренний ID: {data.chat_id}']
        if telegram:
            lines.extend([
                f'💬 Тип: {cls.html(chat_types.get(telegram.type_, telegram.type_)).escape()}',
                f'🆔 Telegram ID: {cls.html(str(telegram.tg_id)).code()}',
            ])
            username = cls.html('@' + telegram.username).escape() if telegram.username else '❌'
            lines.append(f'🔗 Username: {username}')
        lines.append('⛔ Статус: заблокирован' if data.is_ban else '✅ Статус: активен')
        return title + cls.html.joined(lines).blockquote()

    @classmethod
    def chat_settings_editor(cls, groups, group_tag: str | None = None):
        lines = []
        values = values_by_tag(groups)
        selected = selected_setting_group(groups, group_tag)
        for group in [selected] if selected else []:
            for parameter in group.parametrs:
                if parameter.is_hidden or not is_setting_available(parameter, values):
                    continue
                value = parameter.value
                choices = getattr(parameter, 'choises', None)
                if isinstance(choices, dict):
                    value = choices.get(value, value)
                if isinstance(value, bool):
                    value = '✅ Да' if value else '❌ Нет'
                elif value is None:
                    value = '❌'

                emoji = parameter.emodzi or group.emodzi or '⚙️'
                custom_emoji_id = parameter.custom_emodzi_id or group.custom_emodzi_id
                icon = cls.html(emoji).emoji(custom_emoji_id)
                line = f'{icon} {cls.html(parameter.name).escape()}: {cls.html(str(value)).escape()}'
                lines.append(line)

        group_name = f' ({selected.name})' if selected else ''
        title = cls.html(f'⚙️ Настройки чата{group_name}').escape().bold()
        return title + cls.html.joined(lines).blockquote()
