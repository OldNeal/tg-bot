from datetime import datetime, timezone
from html import escape

from app.tg.text.base import BaseText


def safe(value):
    value = str(value)
    return escape(value[:200] + ('…' if len(value) > 200 else ''))


class BuffText(BaseText):
    scopes = {'personal': 'Личный', 'organization': 'Организация', 'chat': 'Чат', 'global': 'Общий', 'system': 'Системный'}
    statuses = {
        'active': 'действует', 'expired': 'истёк', 'revoked': 'снят', 'exhausted': 'исчерпан',
        'dormant': 'в резерве', 'conditional': 'условие не выполнено',
    }

    @classmethod
    def page(cls, data):
        text = '✨ <b>Активные эффекты</b>'
        if not data.items:
            return text + '\n\nУ вас пока нет активных эффектов.'
        text += '\n\nВыберите эффект, чтобы узнать подробности.'
        if data.pages > 1:
            text += f'\nСтраница {data.page + 1} из {data.pages}'
        return text

    @classmethod
    def card(cls, item):
        lines = [f'<b>{safe(item.name)}</b>']
        if item.description:
            lines.append(safe(item.description))
        details = []
        if item.condition:
            details.append(f'🎯 Условие: {safe(item.condition)}')
        if item.sources and item.sources[0].scope != 'system':
            details.append(f'📊 Общий эффект: {safe(item.bonus)}')
        for source in item.sources:
            scope = cls.scopes.get(source.scope, source.scope)
            status = cls.statuses.get(source.status, source.status)
            if source.scope == 'system':
                details.append(f'⚙️ {safe(source.bonus)} · {safe(status)}')
                continue
            details.append(f'📌 {safe(scope)}: {safe(source.source)}')
            details.append(f'✨ Эффект: {safe(source.bonus)} · {safe(status)}')
            if source.expires_at:
                try:
                    expires = datetime.fromisoformat(source.expires_at.replace('Z', '+00:00'))
                    if expires.tzinfo is None:
                        expires = expires.replace(tzinfo=timezone.utc)
                    remaining = max(0, int((expires - datetime.now(timezone.utc)).total_seconds()))
                    details.append(f'⏳ Осталось: {cls.format_duration(remaining)}')
                except (ValueError, TypeError):
                    details.append(f'⏳ Действует до: {safe(source.expires_at)}')
            if source.remaining_uses is not None:
                details.append(f'🔢 Осталось применений: {source.remaining_uses}')
            if source.expires_at is None and source.remaining_uses is None:
                details.append('♾ Бессрочно')
        if details:
            lines.append(cls.html.joined(details).blockquote())
        return '\n\n'.join(lines)
