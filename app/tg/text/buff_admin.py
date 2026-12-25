from html import escape

from app.core.schemas import BuffGrantInfo, BuffGrantPage
from app.tg.text.base import BaseText


class BuffAdminText(BaseText):
    scopes = {
        'personal': 'Игрок', 'organization': 'Организация', 'chat': 'Чат Telegram',
        'server': 'Сервер Discord', 'global': 'Все игроки',
    }
    statuses = {'active': 'Действует', 'revoked': 'Снят', 'expired': 'Истёк', 'exhausted': 'Израсходован'}

    @classmethod
    def grant(cls, entry: BuffGrantInfo):
        target = cls.scopes[entry.scope]
        if entry.target_id is not None:
            target += f' #{entry.target_id}'
        lines = [
            f'<b>#{entry.id} · {escape(entry.definition)}</b> · {cls.statuses[entry.status]}',
            f'{target} · {escape(entry.source)} · {entry.magnitude:g}',
        ]
        if entry.expires_at:
            lines.append(f'До {escape(entry.expires_at)}')
        if entry.remaining_uses is not None:
            lines.append(f'Осталось применений — {entry.remaining_uses}')
        return '\n'.join(lines)

    @classmethod
    def grants(cls, result: BuffGrantPage):
        if not result.pages:
            return 'Выдач пока нет.'
        if not result.items:
            return f'Всего страниц — {result.pages}.'
        header = f'<b>Выдачи эффектов · {result.page + 1} из {result.pages}</b>'
        return '\n\n'.join([header, *(cls.grant(item) for item in result.items)])

    @classmethod
    def card(cls, item):
        details = [escape(item.description)] if item.description else []
        if item.condition:
            details.append(f'🎯 Условие: {escape(item.condition)}')
        if item.default_bonus:
            details.append(f'📊 Эффект: {escape(item.default_bonus)}')
        if item.scopes:
            details.append('👥 Получатели: ' + ', '.join(cls.scopes[scope] for scope in item.scopes))
        details.append(f'🔖 Код: <code>{escape(item.definition)}</code>')
        return f'<b>{escape(item.name)}</b>\n\n<blockquote>' + '\n'.join(details) + '</blockquote>'
