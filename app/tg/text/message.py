import json

from html import escape


class MessageText:
    BATCH_HEADER = '📬 Уведомления'

    @staticmethod
    def madness(action: str, payload: dict[str, str]) -> str:
        titles = {
            'warning': '⚠️ Безумие достигло 80% порога.',
            'threshold': '🌀 Вы достигли порога безумия.',
            'protection_end': '🛡 Защита от безумия закончилась.',
            'loss': '☠️ Вы потеряли контроль из-за безумия.',
        }
        text = f"{titles[action]}\nБезумие: {payload['points']} / {payload['threshold']}"
        if payload.get('stage'):
            text += f"\nСтадия: {escape(payload['stage'])}"
        try:
            effects = json.loads(payload.get('effects') or '[]')
        except (ValueError, TypeError):
            effects = []
        if isinstance(effects, list):
            text += ''.join(f'\n• {escape(effect)}' for effect in effects if isinstance(effect, str))
        if action == 'loss':
            text += f"\n{escape(payload['result'])}"
        return text

    @staticmethod
    def achievement(payload: dict[str, str]) -> str:
        emodzi = escape(payload['emodzi'])
        name = escape(payload['name'])
        rewards = escape(payload['rewards'])
        text = f'🏆 Получено достижение: {emodzi} {name}'
        return f'{text}\n\nНаграды:\n{rewards}' if rewards else text

    @classmethod
    def limit_exhausted(cls, payload: dict[str, str]) -> str:
        label = {
            'activity_points': 'очков активности за сообщения и голосовую активность',
            'questions': 'вопросов',
        }[payload['limit_kind']]
        return f'⏳ Лимиты закончились\n\nДневной лимит {label} исчерпан ({int(payload["limit"])}).'

    @classmethod
    def item_letter(cls, payload: dict[str, str]) -> str:
        sender = escape(payload.get('sender_name') or f"#{payload['sender_id']}")
        return f"✉️ Письмо от {sender}\n\n{escape(payload['text'])}"

    @classmethod
    def item_transfer(cls, payload: dict[str, str]):
        sender = escape(payload.get('sender_name') or f"#{int(payload['sender_id'])}")
        name = escape(payload.get('item_name') or f"#{int(payload['item_id'])}")
        emodzi = escape(payload.get('item_emodzi') or '📦')
        quantity = int(payload['quantity'])
        remaining = int(payload['remaining'])
        return (
            f'🎁 {sender} передал вам {quantity} шт. предмета {emodzi} {name}. '
            f'В инвентаре: {remaining}'
        )

    @classmethod
    def organ(cls, action: str, payload: dict[str, str]):
        organ = escape(payload['organ_name'])
        actor = escape(payload.get('actor_name') or f"#{payload['actor_id']}")
        if action == 'announcement':
            return f"📣 Оповещение организации «{organ}» от {actor}\n\n{escape(payload['text'])}"
        old = escape(payload.get('old_value') or 'не задан')
        new = escape(payload.get('new_value') or 'не задан')
        changes = {
            'rank': f'изменил ваш ранг: {old} → {new}',
            'titul': f'изменил ваш титул: {old} → {new}',
            'kick': 'исключил вас из организации',
            'give': 'передал вам владение организацией',
        }
        return f'🏛 Организация «{organ}»: {actor} {changes[action]}.'

    @classmethod
    def activity_points(cls, payload: dict[str, str]) -> str:
        points = int(payload['points'])
        reason = payload['reason']
        return f'⚡ Получены очки активности: {points} ({escape(reason)})'

    @classmethod
    def item(cls, action: str, payload: dict[str, str]) -> str:
        item_id = int(payload['item_id'])
        quantity = int(payload['quantity'])
        remaining = int(payload['remaining'])
        item_name = payload.get('item_name')
        item_emodzi = payload.get('item_emodzi')
        verb = 'Выдано' if action == 'give' else 'Изъято'
        name = escape(item_name) if item_name else f'#{item_id}'
        item_label = f'{escape(item_emodzi)} {name}' if item_emodzi else name
        return (
            f'📦 {verb} {quantity} шт. предмета {item_label}. '
            f'Осталось в инвентаре: {remaining}'
        )

    @classmethod
    def with_discord_warning(cls, text: str, payload: dict[str, str]) -> str:
        error = payload.get('discord_error')
        if not error:
            return text

        reasons = {
            'unlinked': 'аккаунт Discord не привязан',
            'forbidden': 'боту недоступны личные сообщения',
            'not_found': 'аккаунт Discord недоступен',
        }
        reason = reasons.get(error, 'ошибка доставки')
        warning = f'⚠️ Не удалось отправить уведомление в Discord: {reason}.'
        return warning if payload.get('telegram_queued') == '1' else f'{text}\n\n{warning}'
