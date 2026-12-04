from json import loads

from app.core.schemas import AccountLinkResponse
from app.tg.text.base import BaseText


class AccountLinkText(BaseText):
    PRIVATE_CHAT = '🔗 Для привязки Discord откройте личный чат с ботом и отправьте /link.'
    ASK_DISCORD_ID = '🔗 Отправьте Discord ID, который нужно привязать к аккаунту.'
    INVALID_DISCORD_ID = '❌ Введите положительный Discord ID числом, либо начните заново командой /link.'
    ASK_CODE = '🔑 Введите восемь цифр из сообщения в Discord.'
    INVALID_CODE = '❌ Введите код из восьми цифр.'
    EXPIRED_CODE = '⌛ Время подтверждения истекло. Откройте /link и введите код ещё раз.'
    STATUSES = {
        'delivering': '⌛ Отправляем код.',
        'pending': '⌛ Ожидается согласие получателя.',
        'discord_confirmed': '✅ Заявка подтверждена в Discord.',
        'telegram_confirmed': '✅ Заявка подтверждена в Telegram.',
        'completed': '✅ Привязка завершена.',
        'cancelled': '❌ Заявка отменена.',
        'declined': '❌ Заявка отклонена.',
        'locked': '❌ Попытки ввода кода закончились.',
        'delivery_failed': '❌ Бот не смог доставить код в личные сообщения.',
    }

    @classmethod
    def status(cls, link: AccountLinkResponse) -> str:
        return cls.html.separator(n=2).join([
            cls.html('🔗 Привязка аккаунта').bold(),
            cls.STATUSES.get(link.status, 'ℹ️ Статус заявки недоступен.'),
            cls.html(f'⚠️ {cls.warning(link)}').escape(),
        ])

    @staticmethod
    def deletion_warning(initiator_platform: str, initiator_user_id: int, recipient_user_id: int) -> str:
        initiator, recipient = ('Telegram', 'Discord') if initiator_platform == 'telegram' else ('Discord', 'Telegram')
        return (
            f'После обоих подтверждений аккаунт OldNeal №{recipient_user_id} ({recipient}) '
            'будет удалён вместе с игровыми данными и потеряет прежние привязки. '
            f'{recipient} будет перенесён в аккаунт OldNeal №{initiator_user_id} ({initiator}).'
        )

    @classmethod
    def warning(cls, request: AccountLinkResponse) -> str:
        if request.initiator_user_id is None or request.recipient_user_id is None:
            return request.warning or 'Прежний аккаунт будет удалён вместе с игровыми данными.'
        return cls.deletion_warning(request.initiator_platform, request.initiator_user_id, request.recipient_user_id)

    @classmethod
    def invitation(cls, payload: dict[str, str]) -> str:
        if 'data' not in payload:
            return cls.html(payload['text']).escape()
        data = loads(payload['data'])
        profile = f'https://discord.com/users/{data["initiator_platform_id"]}'
        warning = cls.deletion_warning(
            data['initiator_platform'], data['initiator_user_id'], data['recipient_user_id'],
        )
        request_id = cls.html(str(data['request_id'])).escape().code()
        code = cls.html(str(data['code'])).escape().code()
        return cls.html.separator(n=2).join([
            cls.html('🔗 Привязка аккаунта').bold(),
            f'Профиль инициатора {cls.html(profile).escape()}',
            cls.html(f'⚠️ {warning}').escape(),
            cls.html.separator().join([f'Заявка {request_id}', f'Одноразовый код {code}']),
            'Подтвердите заявку в Telegram, затем введите код в Discord. '
            'Передавайте код, только если сами начали привязку.',
        ])
