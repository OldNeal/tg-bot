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
    def page(cls, data, history: bool):
        lines = ['📜 <b>История эффектов</b>' if history else '✨ <b>Активные эффекты</b>']
        if not data.items:
            lines.append('\nУ вас пока нет активных эффектов.')
        for item in data.items:
            marker = '✨' if item.kind == 'buff' else '💢'
            lines.append(f'\n{marker} <b>{safe(item.name)}</b>')
            if item.description:
                lines.append(safe(item.description))
            if item.condition:
                lines.append(f'🎯 Условие: {safe(item.condition)}')
            if not history and item.sources and item.sources[0].scope != 'system':
                lines.append(f'📊 Общий эффект: {safe(item.bonus)}')
            for source in item.sources:
                scope = cls.scopes.get(source.scope, source.scope)
                status = cls.statuses.get(source.status, source.status)
                if source.scope == 'system':
                    lines.append(f'  ⚙️ {safe(source.bonus)} · {safe(status)}')
                    continue
                lines.append(f'  📌 {safe(scope)}: {safe(source.source)}')
                lines.append(f'    ✨ Эффект: {safe(source.bonus)} · {safe(status)}')
                if source.expires_at:
                    if history:
                        lines.append(f'    ⏳ Срок до {safe(source.expires_at)}')
                        continue
                    try:
                        expires = datetime.fromisoformat(source.expires_at.replace('Z', '+00:00'))
                        if expires.tzinfo is None:
                            expires = expires.replace(tzinfo=timezone.utc)
                        remaining = max(0, int((expires - datetime.now(timezone.utc)).total_seconds()))
                        lines.append(f'    ⏳ Осталось: {cls.format_duration(remaining)}')
                    except (ValueError, TypeError):
                        lines.append(f'    ⏳ Действует до: {safe(source.expires_at)}')
                if source.remaining_uses is not None:
                    lines.append(f'    🔢 Осталось применений: {source.remaining_uses}')
                if source.expires_at is None and source.remaining_uses is None:
                    lines.append('    ♾ Бессрочно')
        lines.append(f'\nСтраница {data.page + 1} из {max(data.pages, 1)}')
        chunks = []
        current = ''
        for line in lines:
            if current and len(current) + len(line) + 1 > 3000:
                chunks.append(current)
                current = ''
            current += ('\n' if current else '') + line
        if current:
            chunks.append(current)
        return chunks
