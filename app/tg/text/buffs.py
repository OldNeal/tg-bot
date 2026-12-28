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
    def organ_page(cls, data):
        text = '✨ <b>Активные эффекты организации</b>'
        if not data.items:
            return text + '\n\nУ организации пока нет активных эффектов.'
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
        groups = {}
        for source in item.sources:
            if source.scope == 'system':
                status = cls.statuses.get(source.status, source.status)
                details.append(f'⚙️ {safe(source.bonus)} · {safe(status)}')
                continue
            label = source.source_description or source.source
            parts = label.split(' · неделя с ', 1)
            if source.source.startswith('weekly-leaderboard:') and len(parts) == 2:
                # Display expiration to the minute, so grants made seconds apart share a heading.
                expiry = source.expires_at
                try:
                    expiry = datetime.fromisoformat(expiry.replace('Z', '+00:00')) if expiry else None
                    if expiry and expiry.tzinfo is None:
                        expiry = expiry.replace(tzinfo=timezone.utc)
                    expiry = expiry.astimezone(timezone.utc).replace(second=0, microsecond=0) if expiry else None
                except (ValueError, TypeError, AttributeError):
                    expiry = source.expires_at
                key = (source.scope, parts[1], source.status, expiry, source.remaining_uses)
                groups.setdefault(key, []).append((parts[0].removeprefix('Награда рейтинга: '), source.bonus))
                continue
            scope = cls.scopes.get(source.scope, source.scope)
            status = cls.statuses.get(source.status, source.status)
            extras = [status]
            if source.expires_at:
                try:
                    expires = datetime.fromisoformat(source.expires_at.replace('Z', '+00:00'))
                    if expires.tzinfo is None:
                        expires = expires.replace(tzinfo=timezone.utc)
                    remaining = max(0, int((expires - datetime.now(timezone.utc)).total_seconds()))
                    extras.append(f'осталось {cls.format_duration(remaining)}')
                except (ValueError, TypeError):
                    extras.append(f'до {source.expires_at}')
            elif source.remaining_uses is None:
                extras.append('бессрочно')
            if source.remaining_uses is not None:
                extras.append(f'применений: {source.remaining_uses}')
            details.append(f'📌 {safe(scope)}: {safe(label)} — {safe(source.bonus)} · {safe(" · ".join(extras))}')
        for (scope, week, status, expiry, uses), rewards in groups.items():
            meta = [cls.scopes.get(scope, scope), cls.statuses.get(status, status)]
            if isinstance(expiry, datetime):
                meta.append(f'до {expiry:%d.%m.%Y %H:%M} UTC, с точностью до минуты')
            elif expiry:
                meta.append(f'до {expiry}')
            elif uses is None:
                meta.append('бессрочно')
            if uses is not None:
                meta.append(f'применений: {uses}')
            details.append(f'🏆 Рейтинг за неделю с {safe(week)} · {safe(" · ".join(meta))}')
            details.extend(f'• {safe(reason)} — {safe(bonus)}' for reason, bonus in rewards)
        if details:
            lines.append(cls.html.joined(details).blockquote())
        return '\n\n'.join(lines)
